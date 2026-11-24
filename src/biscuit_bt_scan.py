
import asyncio
import csv
import sys
from pathlib import Path
from bleak import BleakScanner, BleakClient
from bleak.exc import BleakError

#Biscuit BLE service and characteristics
BISCUIT_UUID = "4fafc201-1fb5-459e-8fcc-c5c9c331914b"
COMMAND_UUID = "beb5483e-36e1-4688-b7f5-ea07361b26a8"
RESPONSE_UUID = "beb5483e-36e1-4688-b7f5-ea07361b26a9"


async def main():
    print("Searching for Biscuit...")

    devices = await BleakScanner.discover(
        timeout=10.0,
        return_adv=True
    )

    biscuit = None

    for device, advertisement in devices.values():
        service_uuids = [
            uuid.lower() for uuid in advertisement.service_uuids
        ]

        if BISCUIT_UUID in service_uuids:
            biscuit = device
            break

    if biscuit is None:
        print("Biscuit not found.")
        return 1

    buffer = bytearray()
    observation_count = 0
    invalid_count = 0
    unique_addresses = set()
    bluetooth_devices = {}

    #Process incoming Bluetooth messages
    def handle_response(sender, data):
        nonlocal observation_count, invalid_count

        buffer.extend(data)

        while b"\n" in buffer:
            end = buffer.index(b"\n")

            line = bytes(buffer[:end]).decode(
                "utf-8", errors="replace"
            ).strip()

            del buffer[:end + 1]

            if line.startswith("DATA:BT:"):
                record = line[len("DATA:BT:"):]
                fields = record.split(",")

                if len(fields) < 4:
                    invalid_count += 1
                    continue

                name, address, signal, device_type = fields[:4]

                try:
                    signal = int(signal)
                except ValueError:
                    invalid_count += 1
                    continue

                if not address.strip() or not device_type.strip():
                    invalid_count += 1
                    continue

                observation_count += 1
                unique_addresses.add(address.strip().lower())

                #Standardize the observed device information
                address = address.strip().lower()
                device_type = device_type.strip().upper()
                name = name.strip()

                #Keep BLE and Classic records separate
                key = (address, device_type)

                if key not in bluetooth_devices:
                    #First observation of this address/type
                    bluetooth_devices[key] = {
                        "name": name,
                        "address": address,
                        "type": device_type,
                        "last_signal": signal,
                        "strongest_signal": signal,
                        "observations": 1
                    }
                else:
                    #We've observed this address/type before
                    device = bluetooth_devices[key]

                    device["observations"] += 1
                    device["last_signal"] = signal

                    device["strongest_signal"] = max(
                        device["strongest_signal"],
                        signal
                    )

                    #Preserve a known name if a later record is unnamed
                    if name:
                        device["name"] = name

                #Display a few example observations
                if observation_count <= 10:
                    print(
                        f"BT: {name or '(Unnamed)'} | "
                        f"{device_type} | "
                        f"{signal} dBm"
                    )

            elif line.startswith(("RSP:", "STATUS:", "ERROR:")):
                print(line)

    try:
        print("Connecting to Biscuit...")

        async with BleakClient(biscuit, timeout=20.0) as client:
            print("Connected:", client.is_connected)

            await client.start_notify(
                RESPONSE_UUID,
                handle_response
            )

            try:
                print("Starting Bluetooth scan...")

                await client.write_gatt_char(
                    COMMAND_UUID,
                    b"CMD:btwardrive:\n",
                    response=True
                )

                await asyncio.sleep(20)

            finally:
                if client.is_connected:
                    print("Stopping Bluetooth scan...")

                    await client.write_gatt_char(
                        COMMAND_UUID,
                        b"CMD:stopscan:\n",
                        response=True
                    )

                    await asyncio.sleep(2)
                    await client.stop_notify(RESPONSE_UUID)

    except (BleakError, asyncio.TimeoutError) as error:
        print(f"Bluetooth connection error: {error}")
        return 1

    print("\n=== Bluetooth Scan Summary ===")
    print(f"Total observations: {observation_count}")
    print(f"Unique observed addresses: {len(unique_addresses)}")
    print(f"Invalid records: {invalid_count}")

    #Save the Bluetooth inventory
    if bluetooth_devices:
        project_folder = Path(__file__).resolve().parent.parent

        output_folder = project_folder / "data" / "private"
        output_folder.mkdir(parents=True, exist_ok=True)

        output_file = output_folder / "live_bluetooth_scan.csv"

        columns = [
            "name",
            "address",
            "type",
            "last_signal",
            "strongest_signal",
            "observations"
        ]

        with open(output_file, "w", newline="",
                encoding="utf-8") as file:

            writer = csv.DictWriter(file, fieldnames=columns)
            writer.writeheader()
            writer.writerows(bluetooth_devices.values())

        print(f"\nSaved {len(bluetooth_devices)} Bluetooth records.")
        print(f"File location: {output_file}")

    else:
        print("\nNo Bluetooth records available to export.")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))

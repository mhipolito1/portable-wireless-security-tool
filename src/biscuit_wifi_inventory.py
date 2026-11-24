
import sys
import asyncio
import csv
from pathlib import Path

from bleak import BleakScanner, BleakClient
from bleak.exc import BleakError

# Biscuit Bluetooth identifiers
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
        if BISCUIT_UUID in [
            uuid.lower() for uuid in advertisement.service_uuids
        ]:
            biscuit = device
            break

    if biscuit is None:
        print("Biscuit device not found.")
        return 1

    #Store scan information
    buffer = bytearray()
    observation_count = 0
    invalid_count = 0
    access_points = {}

    #Process incoming Bluetooth notifications
    def handle_response(sender, data):
        nonlocal observation_count, invalid_count

        buffer.extend(data)

        while b"\n" in buffer:
            end = buffer.index(b"\n")

            line = bytes(buffer[:end]).decode(
                "utf-8", errors="replace"
            ).strip()

            del buffer[:end + 1]

            if line.startswith("DATA:AP:"):
                observation_count += 1

                #Remove the DATA:AP: prefix
                record = line[len("DATA:AP:"):]
                fields = record.split(",")

                if len(fields) != 5:
                    invalid_count += 1
                    continue

                ssid, bssid, channel, signal, security = fields

                bssid = bssid.strip().lower()
                security = security.strip()

                #Check for valid numeric data
                try:
                    channel = int(channel)
                    signal = int(signal)
                except ValueError:
                    invalid_count += 1
                    continue

                #Validate the remaining fields
                valid_channels = (
                    set(range(1, 15))
                    | set(range(36, 65, 4))
                    | set(range(100, 145, 4))
                    | set(range(149, 178, 4))
                )

                if (
                    not bssid
                    or channel not in valid_channels
                    or not (-128 <= signal <= 127)
                    or not (
                        security.startswith("[")
                        and security.endswith("]")
                        and len(security) > 2
                    )
                ):
                    invalid_count += 1
                    continue

                #Check if this access point was seen before
                previous = access_points.get(bssid)

                if previous:
                    seen = previous["observations"]
                else:
                    seen = 0

                #Save or update this access point
                access_points[bssid] = {
                    "ssid": ssid,
                    "bssid": bssid,
                    "security": security,
                    "signal": signal,
                    "channel": channel,
                    "observations": seen + 1
                }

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
                print("Starting Wi-Fi inventory scan...")

                await client.write_gatt_char(
                    COMMAND_UUID,
                    b"CMD:wardriveall:\n",
                    response=True
                )

                await asyncio.sleep(15)

            finally:
                if client.is_connected:
                    print("Stopping scan...")

                    try:
                        await client.write_gatt_char(
                            COMMAND_UUID,
                            b"CMD:stopscan:\n",
                            response=True
                        )

                        await asyncio.sleep(2)

                    finally:
                        await client.stop_notify(RESPONSE_UUID)

    except (BleakError, asyncio.TimeoutError) as error:
        print(f"Bluetooth error: {error}")
        return 1

    #Display the results
    print("\n=== Wi-Fi Inventory Summary ===")
    print(f"Total observations: {observation_count}")
    print(f"Unique BSSIDs: {len(access_points)}")
    print(f"Invalid records: {invalid_count}")

    if not access_points:
        print("No valid Wi-Fi records to export.")
        return 1

    #Save results to a private CSV file
    project_folder = Path(__file__).resolve().parent.parent
    output_folder = project_folder / "data" / "private"
    output_folder.mkdir(parents=True, exist_ok=True)

    output_file = output_folder / "live_wifi_scan.csv"

    columns = [
        "ssid", "bssid", "security",
        "signal", "channel", "observations"
    ]

    with open(output_file, "w", newline="",
              encoding="utf-8") as file:

        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(access_points.values())

    print(f"\nSaved {len(access_points)} unique access points.")
    print(f"File location: {output_file}")


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))

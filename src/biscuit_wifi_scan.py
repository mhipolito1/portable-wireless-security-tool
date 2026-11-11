
import asyncio
from bleak import BleakScanner, BleakClient
from bleak.exc import BleakError

#Biscuit Bluetooth identifiers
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

    #Find our Biscuit device
    for device, advertisement in devices.values():
        service_uuids = [
            uuid.lower()
            for uuid in advertisement.service_uuids
        ]

        if BISCUIT_UUID in service_uuids:
            biscuit = device
            break

    if biscuit is None:
        print("Biscuit device not found.")
        return

    print("Biscuit found. Connecting...")

    #Store incoming Bluetooth data
    buffer = bytearray()
    ap_count = 0

    #Process messages received from Biscuit
    def handle_response(sender, data):
        nonlocal ap_count

        buffer.extend(data)

        #Each complete message ends with a newline
        while b"\n" in buffer:
            end = buffer.index(b"\n")

            line = bytes(buffer[:end]).decode(
                "utf-8", errors="replace"
            ).strip()

            del buffer[:end + 1]

            #Display Wi-Fi access point records
            if line.startswith("DATA:AP:"):
                ap_count += 1
                print(line)

            #Display command responses and status
            elif line.startswith(("RSP:", "STATUS:", "ERROR:")):
                print(line)

    try:
        async with BleakClient(biscuit, timeout=20.0) as client:
            print("Connected:", client.is_connected)

            #Listen for incoming messages
            await client.start_notify(
                RESPONSE_UUID,
                handle_response
            )

            try:
                print("\nStarting wireless scan...")

                #Request wireless scanning
                await client.write_gatt_char(
                    COMMAND_UUID,
                    b"CMD:wardriveall:\n",
                    response=True
                )

                #Allow the scan to run for 15 seconds
                await asyncio.sleep(15)

            finally:
                if client.is_connected:
                    print("\nStopping scan...")

                    await client.write_gatt_char(
                        COMMAND_UUID,
                        b"CMD:stopscan:\n",
                        response=True
                    )

                    #Allow final messages to arrive
                    await asyncio.sleep(2)

                    await client.stop_notify(RESPONSE_UUID)

    except (BleakError, asyncio.TimeoutError) as error:
        print(f"Bluetooth error: {error}")

    print(f"\nWi-Fi observations received: {ap_count}")
    print("Program finished.")


if __name__ == "__main__":
    asyncio.run(main())

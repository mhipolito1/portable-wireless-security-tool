
import asyncio
from bleak import BleakScanner, BleakClient
from bleak.exc import BleakError

#Bluetooth identifiers from Biscuit's documentation
BISCUIT_UUID = "4fafc201-1fb5-459e-8fcc-c5c9c331914b"
MODEL_UUID = "00002a24-0000-1000-8000-00805f9b34fb"
FIRMWARE_UUID = "00002a26-0000-1000-8000-00805f9b34fb"
STATUS_UUID = "beb5483e-36e1-4688-b7f5-ea07361b26aa"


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
        print("Biscuit not found.")
        return

    print("Biscuit discovered. Connecting...")

    try:
        async with BleakClient(biscuit, timeout=20.0) as client:
            print("Connected:", client.is_connected)

            #Read information from the device
            for label, uuid in [
                ("Model", MODEL_UUID),
                ("Firmware", FIRMWARE_UUID),
                ("Status", STATUS_UUID)
            ]:
                try:
                    value = await client.read_gatt_char(uuid)
                    print(f"{label}: {value.decode('utf-8')}")
                except BleakError as error:
                    print(f"Could not read {label}: {error}")

        print("Bluetooth connection closed.")

    except (BleakError, asyncio.TimeoutError) as error:
        print(f"Connection failed: {error}")


if __name__ == "__main__":
    asyncio.run(main())

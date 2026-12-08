
import asyncio

from app.services.nwdp_client import (
    create_nwdp_client,
    fetch_latest_nwdp_reading,
)


RESOURCE_ID = "6857c02f-c77e-4576-b349-3e45aacc1c21"
STATION_NAME = "Adhamangalampudur"


async def main():
    async with create_nwdp_client() as client:
        reading = await fetch_latest_nwdp_reading(
            client=client,
            resource_id=RESOURCE_ID,
            station_name=STATION_NAME,
        )

        if reading is None:
            print("No reading found.")
            return

        print("\nNWDP CLIENT TEST SUCCESSFUL")
        print("Station:", reading.get("Station"))
        print("District:", reading.get("District"))
        print("Timestamp:", reading.get("Data Acquisition Time"))
        print(
            "Groundwater Level:",
            reading.get("Groundwater Level Telemetry 6 Hourly (meter)")
        )
        print("Record ID:", reading.get("_id"))


if __name__ == "__main__":
    asyncio.run(main())

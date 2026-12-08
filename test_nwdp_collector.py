
import asyncio

from app.services.nwdp_collector import collect_state_readings
from app.services.nwdp_worker_pool import nwdp_worker_semaphore


async def main():

    print("\nStarting Arunachal Pradesh NWDP collection...\n")

    result = await collect_state_readings(
        state_name="arunachal_pradesh",
        worker_limit=nwdp_worker_semaphore,
    )

    print("\n========== COLLECTION SUMMARY ==========")

    print("State:", result["state"])
    print("Total stations:", result["total_stations"])
    print("Processed stations:", result["processed_stations"])
    print("Successful readings:", result["successful_readings"])
    print("Stations without readings:", result["stations_without_readings"])
    print("Failed stations:", len(result["failed_stations"]))

    print("\n========== STATION DETAILS ==========")

    for station in result["data"]:

        reading = station["reading"]

        print("\nStation:", station["station_name"])
        print("Station ID:", station["station_id"])

        if reading:
            print("Timestamp:", reading.get("Data Acquisition Time"))
            print(
                "Groundwater Level:",
                reading.get(
                    "Groundwater Level Telemetry 6 Hourly (meter)"
                )
            )
        else:
            print("Reading: Not available")

        if station["errors"]:
            print("Resource errors:", station["errors"])

    if result["failed_stations"]:
        print("\n========== FAILED STATIONS ==========")

        for station in result["failed_stations"]:
            print(station)

    print("\n======================================")
    print("COLLECTION TEST COMPLETED")


if __name__ == "__main__":
    asyncio.run(main())

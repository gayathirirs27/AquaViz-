
import asyncio

from app.services.nwdp_state_refresher import NWDPStateRefresher


async def main():

    refresher = NWDPStateRefresher()

    result = await refresher.refresh_state(
        "Arunachal Pradesh"
    )

    print("\n========== STATE REFRESH SUMMARY ==========")

    print("State:", result["state"])
    print("Status:", result["status"])
    print("Total stations:", result["total_stations"])
    print("Processed stations:", result["processed_stations"])
    print("Successful readings:", result["successful_readings"])
    print("Stations without readings:", result["stations_without_readings"])
    print("Failed stations:", len(result["failed_stations"]))
    print("Resource errors:", result.get("resource_error_count", 0))

    print("\n============================================")


if __name__ == "__main__":
    asyncio.run(main())

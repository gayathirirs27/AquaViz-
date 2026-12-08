
import asyncio

from app.services.nwdp_state_refresher import NWDPStateRefresher
from app.services.nwdp_cache import nwdp_cache


async def main():

    refresher = NWDPStateRefresher()

    print("\nStarting Arunachal Pradesh refresh...")

    result = await refresher.refresh_state(
        "Arunachal Pradesh"
    )

    print("\nREFRESH STATUS:", result["status"])

    # Retrieve the data from the cache.
    cached_data = await nwdp_cache.get_state(
        "Arunachal Pradesh"
    )

    print("\n========== CACHE VERIFICATION ==========")

    if cached_data:

        print("State:", cached_data["state"])
        print("Cached stations:", len(cached_data["data"]))
        print(
            "Successful readings:",
            cached_data["successful_readings"],
        )
        print(
            "Cache updated at:",
            cached_data["cache_updated_at"],
        )

    else:
        print("No data found in cache.")

    print("\n=========================================")


if __name__ == "__main__":
    asyncio.run(main())

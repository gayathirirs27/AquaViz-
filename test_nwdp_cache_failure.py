
import asyncio
import copy
from unittest.mock import AsyncMock, patch

from app.services.nwdp_state_refresher import NWDPStateRefresher
from app.services.nwdp_cache import nwdp_cache


STATE_NAME = "Arunachal Pradesh"


async def main():

    refresher = NWDPStateRefresher()

    # -------------------------------------------------
    # TEST 1: Initial successful refresh
    # -------------------------------------------------

    print("\n========== TEST 1: INITIAL REFRESH ==========")

    initial_result = await refresher.refresh_state(STATE_NAME)

    assert initial_result["status"] == "SUCCESS"

    initial_cache = await nwdp_cache.get_state(STATE_NAME)

    assert initial_cache is not None

    previous_readings = {
        station["id"]: copy.deepcopy(station["reading"])
        for station in initial_cache["data"]
    }

    print("Initial readings cached:", len(previous_readings))

    # -------------------------------------------------
    # TEST 2: Simulate one station failing
    # -------------------------------------------------

    print("\n========== TEST 2: PARTIAL REFRESH ==========")

    simulated_data = copy.deepcopy(initial_cache)

    failed_station_id = simulated_data["data"][-1]["station_id"]

    updated_station_count = 0

    for station in simulated_data["data"]:

        if station["id"] == failed_station_id:

            # Simulate an unavailable reading.
            station["reading"] = None

        else:

            # Mark successful test readings.
            station["reading"]["_test_marker"] = "UPDATED"
            updated_station_count += 1

    simulated_data["status"] = "PARTIAL_SUCCESS"

    partial_cache = await nwdp_cache.update_state(
        state_name=STATE_NAME,
        new_data=simulated_data,
    )

    print("Stations updated:", updated_station_count)
    print("Simulated failed station:", failed_station_id)

    retained_station = next(
        station
        for station in partial_cache["data"]
        if station["id"] == failed_station_id
    )

    assert retained_station["reading"] == previous_readings[
        failed_station_id
    ]

    for station in partial_cache["data"]:

        if station["id"] != failed_station_id:
            assert station["reading"].get("_test_marker") == "UPDATED"

    print("Previous reading retained for failed station: YES")
    print("Other station readings updated: YES")

    # -------------------------------------------------
    # TEST 3: Simulate complete state refresh failure
    # -------------------------------------------------

    print("\n========== TEST 3: COMPLETE REFRESH FAILURE ==========")

    cache_before_failure = copy.deepcopy(
        await nwdp_cache.get_state(STATE_NAME)
    )

    with patch(
        "app.services.nwdp_state_refresher.collect_state_readings",
        new_callable=AsyncMock,
        side_effect=RuntimeError("Simulated NWDP API failure"),
    ):

        failed_result = await refresher.refresh_state(STATE_NAME)

    assert failed_result["status"] == "FAILED"

    cache_after_failure = await nwdp_cache.get_state(STATE_NAME)

    assert cache_after_failure == cache_before_failure

    print("Refresh status:", failed_result["status"])
    print("Previous cache preserved: YES")

    # -------------------------------------------------
    # FINAL RESULT
    # -------------------------------------------------

    print("\n========== FINAL TEST RESULTS ==========")
    print("Initial refresh: PASSED")
    print("Single station failure preservation: PASSED")
    print("Complete state failure preservation: PASSED")
    print("\nALL CACHE FAILURE TESTS PASSED!")


if __name__ == "__main__":
    asyncio.run(main())

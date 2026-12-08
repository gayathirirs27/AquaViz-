
import json
import requests
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

# ==================================================
# CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

METADATA_FILE = (
    BASE_DIR
    / "resolved_nwdp_station_metadata"
    / "tamil_nadu.json"
)

API_URL = "https://nwdp.nwic.gov.in/api/3/action/datastore_search"

TEST_COUNT = 1906

# Controlled concurrency: only 3 requests at a time
MAX_WORKERS = 8

# ==================================================
# LOAD METADATA
# ==================================================

with open(METADATA_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

stations = data.get("stations", [])

# Select 10 stations that have resource IDs
test_stations = [
    station for station in stations
    if station.get("station_name")
    and station.get("resource_ids")
][:TEST_COUNT]

if not test_stations:
    raise SystemExit("No eligible stations found.")

print(f"\nSelected stations: {len(test_stations)}")
print("State:", data.get("state"))

# ==================================================
# FETCH LATEST READING FOR ONE STATION
# ==================================================

def fetch_latest(station):

    station_id = station["station_id"]
    station_name = station["station_name"]

    results = []

    for resource_id in station["resource_ids"]:

        params = {
            "resource_id": resource_id,
            "filters": json.dumps({
                "Station": station_name
            }),
            "sort": "_id desc",
            "limit": 1
        }

        try:
            response = requests.get(
                API_URL,
                params=params,
                timeout=30
            )

            response.raise_for_status()

            payload = response.json()

            if not payload.get("success"):
                continue

            records = payload.get(
                "result", {}
            ).get("records", [])

            if not records:
                continue

            record = records[0]

            # Verify station identity
            if (
                record.get("Station", "").strip().casefold()
                != station_name.strip().casefold()
            ):
                continue

            results.append(record)

        except requests.RequestException as error:
            print(
                f"\nRequest failed for {station_name}: {error}"
            )

        except (ValueError, TypeError) as error:
            print(
                f"\nInvalid response for {station_name}: {error}"
            )

        # Small delay between requests
        time.sleep(0.2)

    if not results:
        return {
            "station_id": station_id,
            "station_name": station_name,
            "status": "NO_READING"
        }

    # Choose the newest timestamp among resource results.
    # Do not assume _id values are comparable across resources.
    from datetime import datetime

    def parse_timestamp(record):
        value = record.get("Data Acquisition Time")

        try:
            return datetime.strptime(
                value, "%d-%m-%Y %H:%M"
            )
        except (ValueError, TypeError):
            return datetime.min

    latest = max(results, key=parse_timestamp)

    # Compare metadata with API response
    metadata = station.get("metadata", {})

    return {
        "station_id": station_id,
        "station_name": station_name,
        "metadata_district": metadata.get("District"),
        "api_district": latest.get("District"),
        "metadata_agency": metadata.get("Agency"),
        "api_agency": latest.get("Agency"),
        "timestamp": latest.get("Data Acquisition Time"),
        "groundwater_level": latest.get(
            "Groundwater Level Telemetry 6 Hourly (meter)"
        ),
        "record_id": latest.get("_id"),
        "resource_count_tested": len(station["resource_ids"]),
        "status": "SUCCESS"
    }


# ==================================================
# RUN TESTS WITH LIMITED CONCURRENCY
# ==================================================

print("\nStarting 10-station validation...\n")

results = []

with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:

    futures = {
        executor.submit(fetch_latest, station): station
        for station in test_stations
    }

    for future in as_completed(futures):

        result = future.result()
        results.append(result)

        print(
            f"{result['station_name']}: "
            f"{result['status']}"
        )


# ==================================================
# DISPLAY RESULTS
# ==================================================

results.sort(key=lambda item: item["station_name"])

success_count = 0
no_reading_count = 0
district_mismatch_count = 0
agency_mismatch_count = 0

print("\n========== VALIDATION RESULTS ==========\n")

for result in results:

    print("----------------------------------------")
    print("Station:", result["station_name"])
    print("Station ID:", result["station_id"])
    print("Status:", result["status"])

    if result["status"] != "SUCCESS":
        no_reading_count += 1
        continue

    success_count += 1

    print("Metadata District:", result["metadata_district"])
    print("API District:", result["api_district"])

    print("Metadata Agency:", result["metadata_agency"])
    print("API Agency:", result["api_agency"])

    print("Timestamp:", result["timestamp"])
    print("Groundwater Level:", result["groundwater_level"])
    print("Record ID:", result["record_id"])

    if (
        result["metadata_district"]
        and result["api_district"]
        and result["metadata_district"].strip().casefold()
        != result["api_district"].strip().casefold()
    ):
        district_mismatch_count += 1
        print("WARNING: District mismatch")

    if (
        result["metadata_agency"]
        and result["api_agency"]
        and result["metadata_agency"].strip().casefold()
        != result["api_agency"].strip().casefold()
    ):
        agency_mismatch_count += 1
        print("WARNING: Agency mismatch")


# ==================================================
# SUMMARY
# ==================================================

print("\n========== FINAL SUMMARY ==========")

print("Total stations tested:", len(test_stations))
print("Successful readings:", success_count)
print("No readings:", no_reading_count)
print("District mismatches:", district_mismatch_count)
print("Agency mismatches:", agency_mismatch_count)

print("\nTest completed.")

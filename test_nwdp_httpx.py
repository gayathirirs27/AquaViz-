
import asyncio
import json
import httpx

API_URL = "https://nwdp.nwic.gov.in/api/3/action/datastore_search"

RESOURCE_ID = "6857c02f-c77e-4576-b349-3e45aacc1c21"
STATION_NAME = "Adhamangalampudur"


async def test_nwdp_connection():

    params = {
        "resource_id": RESOURCE_ID,
        "filters": json.dumps({
            "Station": STATION_NAME
        }),
        "sort": "_id desc",
        "limit": 1
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:

            response = await client.get(
                API_URL,
                params=params
            )

            print("HTTP Status:", response.status_code)

            response.raise_for_status()

            payload = response.json()

            if not payload.get("success"):
                print("NWDP API returned success=False")
                return

            records = payload.get("result", {}).get("records", [])

            if not records:
                print("No records returned.")
                return

            record = records[0]

            print("\nHTTPX CONNECTION SUCCESSFUL!")
            print("Station:", record.get("Station"))
            print("District:", record.get("District"))
            print("Timestamp:", record.get("Data Acquisition Time"))
            print(
                "Groundwater Level:",
                record.get("Groundwater Level Telemetry 6 Hourly (meter)")
            )
            print("Record ID:", record.get("_id"))

    except httpx.HTTPError as error:
        print("HTTPX REQUEST FAILED:", error)

    except (ValueError, TypeError) as error:
        print("INVALID API RESPONSE:", error)


if __name__ == "__main__":
    asyncio.run(test_nwdp_connection())

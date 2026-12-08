
import asyncio
from datetime import datetime
from typing import Any


class NWDPCache:

    def __init__(self):
        # Only station reading records are stored here.
        # Each record contains exactly 8 fields.
        self._state_cache: dict[str, dict[str, dict[str, Any]]] = {}

        # Refresh information is maintained separately.
        self._state_status: dict[str, dict[str, Any]] = {}

        self._lock = asyncio.Lock()

    def format_reading(self, station: dict) -> dict:
        """
        Convert collector output into the exact 8-field
        frontend reading format.
        """

        metadata = station.get("metadata") or {}
        reading = station.get("reading") or {}

        return {
            "id": station.get("station_id"),
            "station": station.get("station_name"),
            "state": station.get("state"),
            "district": metadata.get("district"),
            "lat": metadata.get("latitude"),
            "long": metadata.get("longitude"),
            "gwl": reading.get(
                "Groundwater Level Telemetry 6 Hourly (meter)"
            ),
            "timestamp": reading.get("Data Acquisition Time"),
        }

    async def get_state(self, state_name: str):
        async with self._lock:
            state_data = self._state_cache.get(state_name, {})
            return list(state_data.values())

    async def get_all_states(self):
        async with self._lock:
            return {
                state: list(stations.values())
                for state, stations in self._state_cache.items()
            }

    async def update_state(self, state_name: str, new_data: dict):
        async with self._lock:

            # Preserve previously successful readings.
            previous_stations = self._state_cache.get(state_name, {})
            merged_stations = previous_stations.copy()

            successful_count = 0

            for station in new_data.get("data", []):

                raw_reading = station.get("reading")

                # Do not overwrite an older successful reading
                # when the latest collection failed for this station.
                if raw_reading is None:
                    continue

                formatted = self.format_reading(station)
                station_id = formatted["id"]

                if not station_id:
                    continue

                merged_stations[station_id] = formatted
                successful_count += 1

            # Store only the eight-field station records.
            self._state_cache[state_name] = merged_stations

            # Keep operational information outside the reading cache.
            self._state_status[state_name] = {
                "status": new_data.get("status"),
                "total_stations": new_data.get("total_stations", 0),
                "successful_readings_this_refresh": successful_count,
                "cached_station_count": len(merged_stations),
                "cache_updated_at": datetime.now().isoformat(),
            }

            return list(merged_stations.values())

    async def get_cache_status(self):
        async with self._lock:
            return self._state_status.copy()


nwdp_cache = NWDPCache()


import ssl

import httpx
import truststore

from app.config import INDIA_WRIS_BASE_URL


def create_india_wris_client() -> httpx.AsyncClient:
    """Create an HTTP client with the existing SSL configuration."""
    ssl_context = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)

    return httpx.AsyncClient(
        timeout=60.0,
        verify=ssl_context,
    )


async def fetch_india_wris(
    endpoint_path: str,
    params: dict,
    client: httpx.AsyncClient | None = None,
) -> dict:
    url = f"{INDIA_WRIS_BASE_URL}/{endpoint_path.lstrip('/')}"

    if client is None:
        async with create_india_wris_client() as new_client:
            return await _send_request(new_client, url, params)

    return await _send_request(client, url, params)


async def _send_request(
    client: httpx.AsyncClient,
    url: str,
    params: dict,
) -> dict:
    response = await client.post(
        url,
        params=params,
        headers={"Accept": "application/json"},
        content=b"",
    )
    response.raise_for_status()
    result = response.json()

    if not isinstance(result, dict):
        raise ValueError("Expected a JSON object from India-WRIS.")

    return result

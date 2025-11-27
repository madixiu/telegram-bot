from httpx import AsyncClient, Timeout, Limits

timeout = Timeout(10.0)  # seconds
limits = Limits(max_connections=20, max_keepalive_connections=10)

# Create a global async client to reuse connection pool
async_client = AsyncClient(timeout=timeout, limits=limits)
# Note: Ensure you close this on app shutdown: await async_client.aclose()
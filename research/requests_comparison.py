import time
import asyncio
import concurrent.futures

from api.owm import OWMClient
from api.owm.async_client import OWMAsyncClient


REQUESTS_COUNT = 10
CITY = "Moscow"


def bencnmark(func, *args, **kwargs) -> float:
    start_time = time.time()
    func(*args, **kwargs)
    end_time = time.time()
    return end_time - start_time


def sync_requests(
    city: str,
    api_key: str,
    requests_count: int = REQUESTS_COUNT
) -> float:
    client = OWMClient()
    for _ in range(requests_count):
        client.get_weather(city, api_key)


def async_requests(
    city: str,
    api_key: str,
    requests_count: int = REQUESTS_COUNT
) -> float:
    async_client = OWMAsyncClient()

    async def make_requests(async_client: OWMAsyncClient):
        tasks = [
            async_client.get_weather(city, api_key)
            for _ in range(requests_count)
        ]
        await asyncio.gather(*tasks)

    asyncio.run(make_requests(async_client))


def multithreaded_requests(
    city: str,
    api_key: str,
    requests_count: int = REQUESTS_COUNT
) -> float:
    client = OWMClient()

    def make_request():
        client.get_weather(city, api_key)

    with concurrent.futures.ThreadPoolExecutor() as executor:
        futures = [
            executor.submit(make_request)
            for _ in range(requests_count)
        ]
        concurrent.futures.wait(futures)


def compare_requests_speed(
    api_key: str,
    city: str = CITY,
    requests_count: int = REQUESTS_COUNT
) -> None:
    print("\n" + "=" * 70)
    print("API Requests Speed Comparison")
    print("=" * 70)
    print(f"City: {city}")
    print(f"Requests: {requests_count}")
    print()
    
    results = {}
    
    print("Running Sync Requests...", end=" ", flush=True)
    try:
        sync_time = bencnmark(sync_requests, city, api_key, requests_count) * 1000
        results['Synchronous'] = sync_time
        print(f"✓ ({sync_time:.2f}ms)")
    except Exception as e:
        print(f"✗ ({type(e).__name__})")
    
    print("Running Async Requests...", end=" ", flush=True)
    try:
        async_time = bencnmark(async_requests, city, api_key, requests_count) * 1000
        results['Asynchronous'] = async_time
        print(f"✓ ({async_time:.2f}ms)")
    except Exception as e:
        print(f"✗ ({type(e).__name__})")
    
    print("Running Multithreaded Requests...", end=" ", flush=True)
    try:
        multithread_time = bencnmark(multithreaded_requests, city, api_key, requests_count) * 1000
        results['Multithreaded'] = multithread_time
        print(f"✓ ({multithread_time:.2f}ms)")
    except Exception as e:
        print(f"✗ ({type(e).__name__})")
    
    if not results:
        print("\n All requests failed. Check API key and network connection.")
        return
    
    print()
    print("Results (Execution Time in Milliseconds)")
    print("-" * 70)
    print(f"{'Approach':<20} {'Time (ms)':<15} {'Relative Speed':<15}")
    print("-" * 70)
    
    min_time = min(results.values())
    for approach, time_ms in sorted(results.items(), key=lambda x: x[1]):
        speedup = time_ms / min_time if min_time > 0 else 1.0
        marker = "🏆" if time_ms == min_time else "  "
        print(f"{approach:<20} {time_ms:<15.2f} {speedup:<15.2f}x {marker}")
    
    print("-" * 70)
    print()
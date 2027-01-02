"""Measure a small concurrent learning workload in an isolated local process."""
import asyncio
import statistics
from time import perf_counter
from scripts.offline import isolated_app

import httpx


async def main():
    with isolated_app() as app:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://local",
                                     timeout=60) as client:
            async def run_one():
                started = perf_counter()
                material = await client.post("/api/sample")
                material.raise_for_status()
                response = await client.post("/api/learn", json={
                    "material_id": material.json()["material_id"],
                    "question": "How does retrieval work?", "goal": "practice",
                })
                response.raise_for_status()
                return (perf_counter() - started) * 1000

            timings = await asyncio.gather(*(run_one() for _ in range(4)))
            ordered = sorted(timings)
            print(f"Completed {len(timings)} concurrent practice workflows")
            print(f"Median {statistics.median(timings):.0f} ms, max {max(ordered):.0f} ms")
            print("Process metrics:", (await client.get("/api/performance")).json())


if __name__ == "__main__":
    asyncio.run(main())

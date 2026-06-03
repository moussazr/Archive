import asyncio
import aiohttp
import socket
from enrollment_cracker.utils import StaticResolver

async def test_resolve():
    resolver = StaticResolver()
    print("Testing baridimob.poste.dz...")
    res = await resolver.resolve("baridimob.poste.dz", 443)
    print(f"Result: {res}")
    
    print("\nTesting raw.githubusercontent.com...")
    res = await resolver.resolve("raw.githubusercontent.com", 443)
    print(f"Result: {res}")
    
    print("\nTesting non-mapped domain (google.com)...")
    res = await resolver.resolve("google.com", 80)
    print(f"Result: {res}")

if __name__ == "__main__":
    asyncio.run(test_resolve())

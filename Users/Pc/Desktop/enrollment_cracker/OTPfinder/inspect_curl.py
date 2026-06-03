from curl_cffi.requests import AsyncSession
import inspect

print("AsyncSession.request args:")
print(inspect.signature(AsyncSession.request))

print("\nAsyncSession.post args:")
print(inspect.signature(AsyncSession.post))

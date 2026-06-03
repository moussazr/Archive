import curl_cffi.requests
import inspect

print("requests.request args:")
print(inspect.signature(curl_cffi.requests.request))

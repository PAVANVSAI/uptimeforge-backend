import httpx
import time
def check_api(url: str ,timeout: float ):
    start=time.perf_counter()
    try:
        response=httpx.get(url,timeout=timeout,follow_redirects=False)
        end=time.perf_counter()
        elapsed_ms=(end-start)*1000
        return {
            "success": True,
            "status_code": response.status_code,
            "response_time_ms": elapsed_ms,
            "error_message": None,
        }
    except httpx.TimeoutException:
        end = time.perf_counter()
        elapsed_ms = round((end - start)* 1000,2)
        return {
            "success": False,
            "status_code": None,
            "response_time_ms": elapsed_ms,
            "error_message": "Request timed out",
        }
    except httpx.RequestError as exc:
        end=time.perf_counter()
        elapsed_ms =round((end - start)*1000,2)
        return {
            "success": False,
            "status_code": None,
            "response_time_ms": elapsed_ms,
            "error_message": str(exc),
        }
def classify_status (
        status_code :int | None,
        response_time_ms: float,
        slow_threshold_ms: float,
        request_success: bool,
) -> str :
    if not request_success or status_code is None:
        return "DOWN"
    if status_code >= 400:
        return "DOWN"
    if response_time_ms>slow_threshold_ms:
        return "DEGRADED"
    return "UP"
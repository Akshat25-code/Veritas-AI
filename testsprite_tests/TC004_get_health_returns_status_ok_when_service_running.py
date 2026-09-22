import sys
import requests

BASE_URL = "http://localhost:8000/"
TIMEOUT = 30  # seconds

def test_get_health_returns_status_ok_when_service_running():
    url = BASE_URL.rstrip("/") + "/health"
    headers = {"Accept": "application/json"}
    try:
        resp = requests.get(url, headers=headers, timeout=TIMEOUT)
    except requests.exceptions.RequestException as e:
        raise AssertionError(f"Failed to connect to {url}: {e}")

    # Assert status code
    assert resp.status_code == 200, f"Expected status code 200, got {resp.status_code}. Response text: {resp.text}"

    # Assert JSON content-type if present
    content_type = resp.headers.get("Content-Type", "")
    if content_type:
        assert "application/json" in content_type.lower(), f"Expected 'application/json' in Content-Type, got '{content_type}'"

    # Parse and validate JSON body
    try:
        body = resp.json()
    except ValueError as e:
        raise AssertionError(f"Response is not valid JSON: {e}. Raw response: {resp.text}")

    assert isinstance(body, dict), f"Expected JSON object, got {type(body).__name__}"
    expected = {"status": "ok"}
    assert body == expected, f"Expected JSON body {expected}, got {body}"

    print("TC004 passed: GET /health returned 200 with {'status':'ok'}")

if __name__ == "__main__":
    try:
        test_get_health_returns_status_ok_when_service_running()
    except AssertionError as e:
        print(f"TC004 failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"TC004 encountered an unexpected error: {e}")
        sys.exit(2)
    sys.exit(0)
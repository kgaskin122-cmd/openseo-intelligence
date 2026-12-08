from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from urllib.parse import urlparse
import ssl

USER_AGENT = "OpenSEO-Intelligence/0.1"

def validate_url(url):
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Provide a complete http:// or https:// URL.")
    if parsed.username or parsed.password:
        raise ValueError("Embedded URL credentials are not supported.")
    return url

def fetch(url, timeout=15):
    validate_url(url)
    request = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=timeout, context=ssl.create_default_context()) as r:
            body = r.read(2_000_001)
            return {"url": r.geturl(), "status": r.status, "headers": dict(r.headers.items()),
                    "body": body[:2_000_000], "truncated": len(body) > 2_000_000}
    except HTTPError as e:
        return {"url": e.geturl(), "status": e.code, "headers": dict(e.headers.items()),
                "body": e.read(2_000_000), "truncated": False}
    except (URLError, TimeoutError, OSError) as e:
        raise RuntimeError(f"Could not fetch {url}: {e}") from e

def fetch_status(url):
    try:
        return fetch(url, timeout=8)["status"]
    except Exception:
        return None

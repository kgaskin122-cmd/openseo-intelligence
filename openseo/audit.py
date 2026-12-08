from urllib.parse import urlparse, urljoin
from .fetch import fetch, fetch_status
from .parser import parse_page

def run_audit(url):
    response = fetch(url)
    page = parse_page(response["body"].decode("utf-8", errors="replace"), response["url"])
    parsed = urlparse(response["url"])
    origin = f"{parsed.scheme}://{parsed.netloc}"
    robots = fetch_status(urljoin(origin, "/robots.txt"))
    sitemap = fetch_status(urljoin(origin, "/sitemap.xml"))
    checks = []
    def add(area, name, status, detail):
        checks.append({"area": area, "check": name, "status": status, "detail": detail})
    add("Technical", "HTTP response", "pass" if 200 <= response["status"] < 400 else "fail", f"HTTP {response['status']}")
    add("On-page", "Title tag", "pass" if page["title"] else "fail", f"{len(page['title'])} characters")
    add("On-page", "Meta description", "pass" if page["meta_description"] else "warning", f"{len(page['meta_description'])} characters")
    h1 = sum(x["level"] == 1 for x in page["headings"])
    add("On-page", "H1 heading", "pass" if h1 == 1 else "warning", f"Found {h1} H1 headings")
    missing_alt = sum(x["alt"] is None or not x["alt"].strip() for x in page["images"])
    add("Accessibility", "Image alt text", "pass" if not missing_alt else "warning", f"{missing_alt} of {len(page['images'])} images missing alt")
    add("Technical", "Canonical URL", "pass" if page["canonical"] else "warning", page["canonical"] or "Not detected")
    noindex = "noindex" in page["robots_meta"].lower()
    add("Technical", "Robots meta", "warning" if noindex else "pass", page["robots_meta"] or "No robots meta directive")
    add("Technical", "robots.txt", "pass" if robots == 200 else "warning", f"HTTP {robots}" if robots else "Not retrieved")
    add("Technical", "sitemap.xml", "pass" if sitemap == 200 else "warning", f"HTTP {sitemap}" if sitemap else "Not retrieved")
    add("Structured data", "JSON-LD", "pass" if page["jsonld_blocks"] else "warning",
        f"{page['jsonld_blocks']} blocks; types: {', '.join(page['schema_types']) or 'none detected'}")
    add("Links", "Anchor text", "pass" if not page["empty_anchor_text"] else "warning",
        f"{page['empty_anchor_text']} links with no captured text")
    add("AI search", "Basic readiness signals", "pass" if page["title"] and page["meta_description"] and page["jsonld_blocks"] else "warning",
        "Metadata and JSON-LD heuristic only; does not predict AI citations or crawler access")
    summary = {"total": len(checks), "passed": sum(x["status"]=="pass" for x in checks),
               "warnings": sum(x["status"]=="warning" for x in checks), "failed": sum(x["status"]=="fail" for x in checks)}
    return {"url": url, "final_url": response["url"], "http_status": response["status"],
            "content_type": response["headers"].get("Content-Type", ""),
            "bytes_downloaded": len(response["body"]), "truncated": response["truncated"],
            "page": page, "checks": checks, "summary": summary}

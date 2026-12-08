import argparse, json, sys
from .audit import run_audit
from .report import write_html, write_json

def main():
    p = argparse.ArgumentParser(description="Audit a public webpage for SEO signals.")
    p.add_argument("url")
    p.add_argument("--format", choices=["text","json","html"], default="text")
    p.add_argument("--output")
    a = p.parse_args()
    try:
        result = run_audit(a.url)
        if a.format == "json":
            if a.output: write_json(result, a.output); print(f"Saved {a.output}")
            else: print(json.dumps(result, indent=2))
        elif a.format == "html":
            target = a.output or "openseo-report.html"
            write_html(result, target); print(f"Saved {target}")
        else:
            print(f"OpenSEO Intelligence — {result['final_url']}")
            print(f"HTTP {result['http_status']} | {result['bytes_downloaded']} bytes")
            print(result["summary"])
            for x in result["checks"]:
                print(f"[{x['status'].upper():7}] {x['area']} / {x['check']}: {x['detail']}")
            if a.output: write_json(result, a.output); print(f"Saved {a.output}")
    except (ValueError, RuntimeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        raise SystemExit(2)

if __name__ == "__main__":
    main()

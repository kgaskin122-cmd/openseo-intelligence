# OpenSEO Intelligence

Open-source single-page audit toolkit for technical SEO, on-page SEO, structured data, links and basic AI-search readiness signals.

## Install
Requires Python 3.10+.
```bash
git clone https://github.com/YOUR-USERNAME/openseo-intelligence.git
cd openseo-intelligence
python -m venv .venv
.venv\\Scripts\\activate
pip install -e .
```
On macOS/Linux activate with `source .venv/bin/activate`.

## Run
```bash
openseo https://example.com
openseo https://example.com --format json --output report.json
openseo https://example.com --format html --output report.html
```

## Checks
HTTP response, title, meta description, H1 count, image alt attributes, canonical, robots meta, robots.txt, sitemap.xml, JSON-LD presence/types, anchor text, and a conservative AI-search-readiness heuristic.

This is an MVP, not a ranking predictor or a guarantee of AI citations. It performs a small number of requests and is not a full crawler or load tester. Only audit sites you own or are authorised to test. Respect robots directives, terms and rate limits.

## Roadmap
- Bounded same-host crawler
- Core Web Vitals integration
- Search Console and Bing Webmaster integrations (opt-in)
- NAP consistency checks
- Sitemap URL sampling
- Plugin API and accessibility checks

Contributions welcome. See CONTRIBUTING.md. MIT licensed.

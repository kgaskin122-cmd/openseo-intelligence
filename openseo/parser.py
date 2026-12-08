from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
import json

class Parser(HTMLParser):
    def __init__(self, base):
        super().__init__(convert_charrefs=True)
        self.base = base
        self.title = ""
        self.description = ""
        self.canonical = ""
        self.robots = ""
        self.headings = []
        self.images = []
        self.links = []
        self.schemas = []
        self.in_title = False
        self.in_script = False
        self.script_data = []
        self.current_heading = None
        self.current_link = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title": self.in_title = True
        if tag == "meta":
            name = (a.get("name") or "").lower()
            if name == "description": self.description = a.get("content", "")
            if name == "robots": self.robots = a.get("content", "")
        if tag == "link" and "canonical" in (a.get("rel") or "").lower().split():
            self.canonical = urljoin(self.base, a.get("href", ""))
        if tag in {"h1","h2","h3","h4","h5","h6"}:
            self.current_heading = {"level": int(tag[1]), "text": ""}
            self.headings.append(self.current_heading)
        if tag == "img":
            self.images.append({"src": urljoin(self.base, a.get("src", "")), "alt": a.get("alt")})
        if tag == "a" and a.get("href"):
            self.current_link = {"url": urljoin(self.base, a["href"]), "text": ""}
            self.links.append(self.current_link)
        if tag == "script" and (a.get("type") or "").lower() == "application/ld+json":
            self.in_script = True
            self.script_data = []

    def handle_endtag(self, tag):
        if tag == "title": self.in_title = False
        if tag in {"h1","h2","h3","h4","h5","h6"}: self.current_heading = None
        if tag == "a": self.current_link = None
        if tag == "script" and self.in_script:
            try: self.schemas.append(json.loads("".join(self.script_data).strip()))
            except (ValueError, TypeError): self.schemas.append({"_parse_error": True})
            self.in_script = False

    def handle_data(self, data):
        if self.in_title: self.title += data
        if self.in_script: self.script_data.append(data)
        if self.current_heading: self.current_heading["text"] += data
        if self.current_link: self.current_link["text"] += data

def parse_page(source, base):
    p = Parser(base)
    p.feed(source)
    host = urlparse(base).netloc.lower()
    internal = external = empty = 0
    for link in p.links:
        target = urlparse(link["url"]).netloc.lower()
        if not target or target == host: internal += 1
        else: external += 1
        if not link["text"].strip(): empty += 1
    types = []
    for schema in p.schemas:
        candidates = schema if isinstance(schema, list) else [schema]
        for item in candidates:
            if isinstance(item, dict):
                t = item.get("@type", [])
                types.extend(str(x) for x in (t if isinstance(t, list) else [t]) if x)
                for node in item.get("@graph", []) if isinstance(item.get("@graph"), list) else []:
                    if isinstance(node, dict) and node.get("@type"): types.append(str(node["@type"]))
    return {"title": p.title.strip(), "meta_description": p.description.strip(),
            "canonical": p.canonical, "robots_meta": p.robots, "headings": p.headings,
            "images": p.images, "links": p.links, "internal_links": internal,
            "external_links": external, "empty_anchor_text": empty,
            "jsonld_blocks": len(p.schemas), "schema_types": sorted(set(types))}

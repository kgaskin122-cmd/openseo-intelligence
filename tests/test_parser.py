from openseo.parser import parse_page

def test_extracts_page_fields():
    source = '''<title>Example</title><meta name="description" content="Description">
    <link rel="canonical" href="https://example.com/page">
    <script type="application/ld+json">{"@type":"Organization"}</script>
    <h1>Heading</h1><img src="/a.png" alt="A"><a href="/about">About</a>
    <a href="https://elsewhere.test">External</a>'''
    data = parse_page(source, "https://example.com/")
    assert data["title"] == "Example"
    assert data["meta_description"] == "Description"
    assert data["canonical"] == "https://example.com/page"
    assert data["schema_types"] == ["Organization"]
    assert data["internal_links"] == 1
    assert data["external_links"] == 1

def test_missing_alt_is_preserved():
    data = parse_page('<img src="/x">', "https://example.com")
    assert data["images"][0]["alt"] is None

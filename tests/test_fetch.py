import pytest
from openseo.fetch import validate_url

def test_rejects_file_scheme():
    with pytest.raises(ValueError): validate_url("file:///etc/passwd")

def test_accepts_https():
    assert validate_url("https://example.com") == "https://example.com"

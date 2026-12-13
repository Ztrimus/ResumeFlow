from zlm.utils import scraper


def test_scrape_url_returns_none_for_empty_url():
    assert scraper.scrape_url("") is None
    assert scraper.scrape_url("   ") is None


def test_scrape_url_prefers_firecrawl(monkeypatch):
    monkeypatch.setattr(scraper, "_scrape_firecrawl", lambda url: "firecrawl")
    monkeypatch.setattr(scraper, "_scrape_jina", lambda url: "jina")

    assert scraper.scrape_url("https://example.com/job") == "firecrawl"


def test_scrape_url_falls_back_to_jina(monkeypatch):
    monkeypatch.setattr(scraper, "_scrape_firecrawl", lambda url: None)
    monkeypatch.setattr(scraper, "_scrape_jina", lambda url: "jina")

    assert scraper.scrape_url("https://example.com/job") == "jina"

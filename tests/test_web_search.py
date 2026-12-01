"""Tests de la recherche web de prix : analyse HTML, nettoyage et erreurs."""

from urllib import error

import pytest

from services import web_search

RESULTS_HTML = """
<html><body>
<div class="result">
  <a rel="nofollow" class="result__a"
     href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fshop.example%2Fitem%3Fid%3D1">
     Casque &amp; audio
  </a>
  <a class="result__snippet" href="#">Un bon <b>casque</b> sans fil.</a>
</div>
<div class="result">
  <a class="result__a" href="https://other.example/product">Autre offre</a>
  <div class="result__snippet">Prix 499 MAD</div>
</div>
</body></html>
"""


def test_search_web_parses_titles_snippets_and_cleans_redirects(monkeypatch):
    monkeypatch.setattr(web_search, "_fetch_html", lambda query, timeout: RESULTS_HTML)
    results = web_search.search_web("casque bluetooth")

    assert len(results) == 2
    assert results[0].title == "Casque & audio"
    assert results[0].url == "https://shop.example/item?id=1"
    assert results[0].snippet == "Un bon casque sans fil."
    assert results[1].url == "https://other.example/product"
    assert results[1].snippet == "Prix 499 MAD"


def test_search_web_deduplicates_and_ignores_unsafe_links(monkeypatch):
    html = """
    <a class="result__a" href="https://same.example/page">Premier</a>
    <a class="result__a" href="https://same.example/page">Doublon</a>
    <a class="result__a" href="javascript:alert(1)">Lien dangereux</a>
    <a class="result__a" href="ftp://files.example/x">Protocole refusé</a>
    """
    monkeypatch.setattr(web_search, "_fetch_html", lambda query, timeout: html)
    results = web_search.search_web("produit")
    assert [item.url for item in results] == ["https://same.example/page"]


def test_search_web_respects_the_result_limit(monkeypatch):
    html = "".join(
        f'<a class="result__a" href="https://site{i}.example/p">Offre {i}</a>'
        for i in range(10)
    )
    monkeypatch.setattr(web_search, "_fetch_html", lambda query, timeout: html)
    assert len(web_search.search_web("produit", max_results=3)) == 3
    # La limite maximale du module s'applique même si on en demande plus.
    assert len(web_search.search_web("produit", max_results=99)) == web_search.MAX_RESULTS


LITE_HTML = """
<table>
  <tr>
    <td><a rel="nofollow" href="//duckduckgo.com/l/?uddg=https%3A%2F%2Ffr.wikipedia.org%2Fwiki%2FRabat"
           class='result-link'>Rabat — Wikipédia</a></td>
  </tr>
  <tr><td class='result-snippet'>Rabat est la capitale du Maroc.</td></tr>
</table>
"""


def test_search_web_falls_back_to_lite_endpoint_when_main_page_is_empty(monkeypatch):
    monkeypatch.setattr(web_search, "_fetch_html", lambda query, timeout: "")
    monkeypatch.setattr(web_search, "_fetch_lite_html", lambda query, timeout: LITE_HTML)

    results = web_search.search_web("capitale du Maroc")

    assert len(results) == 1
    assert results[0].title == "Rabat — Wikipédia"
    assert results[0].url == "https://fr.wikipedia.org/wiki/Rabat"
    assert results[0].snippet == "Rabat est la capitale du Maroc."


def test_search_web_falls_back_to_lite_endpoint_when_main_page_fails(monkeypatch):
    def failing_main(query, timeout):
        raise web_search.SearchError("La recherche web est momentanément indisponible.")

    monkeypatch.setattr(web_search, "_fetch_html", failing_main)
    monkeypatch.setattr(web_search, "_fetch_lite_html", lambda query, timeout: LITE_HTML)

    results = web_search.search_web("capitale du Maroc")
    assert [item.url for item in results] == ["https://fr.wikipedia.org/wiki/Rabat"]


def test_search_web_does_not_use_fallback_when_main_page_has_results(monkeypatch):
    monkeypatch.setattr(web_search, "_fetch_html", lambda query, timeout: RESULTS_HTML)

    def unexpected(query, timeout):
        raise AssertionError("le secours ne doit pas être appelé")

    monkeypatch.setattr(web_search, "_fetch_lite_html", unexpected)
    assert len(web_search.search_web("casque bluetooth")) == 2


@pytest.mark.parametrize("query", ["", "   ", "?!"])
def test_search_web_rejects_empty_or_unusable_queries(query):
    with pytest.raises(web_search.SearchError):
        web_search.search_web(query)


def test_product_search_adds_moroccan_price_context(monkeypatch):
    captured = {}

    def fake_fetch(query, timeout):
        captured["query"] = query
        return ""

    monkeypatch.setattr(web_search, "_fetch_html", fake_fetch)
    monkeypatch.setattr(web_search, "_fetch_lite_html", fake_fetch)
    web_search.search_product_prices("casque bluetooth")
    assert "casque bluetooth" in captured["query"]
    assert "prix Maroc" in captured["query"]

    with pytest.raises(web_search.SearchError):
        web_search.search_product_prices("   ")


def test_fetch_html_maps_http_and_network_errors(monkeypatch):
    def http_error(*args, **kwargs):
        raise error.HTTPError("https://html.duckduckgo.com/html/", 503, "Unavailable", None, None)

    monkeypatch.setattr(web_search.request, "urlopen", http_error)
    with pytest.raises(web_search.SearchError) as info:
        web_search._fetch_html("test", 1.0)
    assert "indisponible" in str(info.value)

    def network_error(*args, **kwargs):
        raise error.URLError("réseau indisponible")

    monkeypatch.setattr(web_search.request, "urlopen", network_error)
    with pytest.raises(web_search.SearchError) as info:
        web_search._fetch_html("test", 1.0)
    assert "connexion" in str(info.value)


def test_search_images_parses_openverse_results_and_deduplicates(monkeypatch):
    payload = {
        "results": [
            {
                "title": "Casque Bluetooth",
                "thumbnail": "https://img.example/casque-thumb.jpg",
                "url": "https://img.example/casque.jpg",
                "foreign_landing_url": "https://site.example/casque",
                "creator": "Auteure",
                "license": "cc-by",
            },
            {
                "title": "Doublon",
                "thumbnail": "https://img.example/casque-thumb.jpg",
            },
            {
                "title": "Lien dangereux",
                "thumbnail": "javascript:alert(1)",
            },
        ]
    }
    monkeypatch.setattr(web_search, "_fetch_json", lambda url, timeout: payload)
    images = web_search.search_images("casque bluetooth")

    assert len(images) == 1
    image = images[0]
    assert image.title == "Casque Bluetooth"
    assert image.thumbnail_url == "https://img.example/casque-thumb.jpg"
    assert image.source_url == "https://site.example/casque"
    assert image.creator == "Auteure"
    assert image.license == "cc-by"


def test_search_images_limits_results_and_ignores_blank_queries(monkeypatch):
    payload = {
        "results": [
            {"title": f"Image {i}", "thumbnail": f"https://img.example/{i}.jpg"}
            for i in range(10)
        ]
    }
    monkeypatch.setattr(web_search, "_fetch_json", lambda url, timeout: payload)
    assert len(web_search.search_images("produit", max_results=2)) == 2
    assert len(web_search.search_images("produit", max_results=99)) == web_search.MAX_IMAGES
    assert web_search.search_images("   ") == []


def test_fetch_json_maps_images_service_errors(monkeypatch):
    def http_error(*args, **kwargs):
        raise error.HTTPError("https://api.openverse.org/", 503, "Unavailable", None, None)

    monkeypatch.setattr(web_search.request, "urlopen", http_error)
    with pytest.raises(web_search.SearchError) as info:
        web_search._fetch_json("https://api.openverse.org/v1/images/", 1.0)
    assert "indisponible" in str(info.value)


def test_format_results_cites_sources():
    lines = web_search.format_results(
        [
            web_search.SearchResult("Casque", "https://shop.example/p", "499 MAD"),
            web_search.SearchResult("Sans extrait", "https://other.example/p"),
        ]
    )
    assert lines[0] == "Casque — 499 MAD (source : https://shop.example/p)"
    assert lines[1] == "Sans extrait (source : https://other.example/p)"

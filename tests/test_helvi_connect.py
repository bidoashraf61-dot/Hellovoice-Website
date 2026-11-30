import re

from conftest import page

URL = "https://influencer-catalogue.hellovoice.co.uk/"
ALL = ["index.html", "about-us/index.html", "service/index.html",
       "service/influencer-campaigns/index.html", "contact-us/index.html",
       "projects/index.html", "404.html"]


def _links(html, attr):
    return re.findall(rf'<a\b[^>]*{attr}[^>]*>.*?</a>', html, flags=re.S)


def test_header_button(built_site):
    for rel in ["index.html", "about-us/index.html"]:
        html = page(built_site, rel)
        links = _links(html, "data-helvi-connect=")
        assert len(links) == 2, (rel, len(links))  # header + fullscreen menu
        for a in links:
            assert f'href="{URL}"' in a
            assert "HELVi Connect" in a
            assert re.search(r'<img\b[^>]*src="[^"]*connect-icon[^"]*"[^>]*alt=""', a)


def test_no_client_login_anywhere(built_site):
    for rel in ALL:
        assert "client login" not in page(built_site, rel).lower(), rel

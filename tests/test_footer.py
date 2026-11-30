import re

from conftest import page

URL = "https://influencer-catalogue.hellovoice.co.uk/"
ALL = ["index.html", "about-us/index.html", "service/index.html",
       "service/influencer-campaigns/index.html", "contact-us/index.html",
       "projects/index.html", "404.html"]


def _footer(html):
    return re.search(r"<footer.*?</footer>", html, re.S).group(0)


def test_footer_products(built_site):
    for rel in ALL:
        f = _footer(page(built_site, rel))
        assert f.count(">Products</p>") == 1, rel
        col = f[f.index(">Products</p>"):]
        assert re.search(r'<img\b[^>]*connect-logo', col), rel
        assert re.search(rf'<a\b[^>]*data-helvi-connect-footer[^>]*href="{URL}"|'
                         rf'<a\b[^>]*href="{URL}"[^>]*data-helvi-connect-footer', col), rel
        assert "Open HELVi Connect" in col, rel


def test_footer_products_idempotent():
    import clone
    once = clone.footer_products(page(__import__("conftest").SITE, "index.html"))
    assert clone.footer_products(once) == once


def test_footer_compact_rule_present(built_site):
    css = (built_site / "assets" / "css" / "clone.css").read_text(encoding="utf-8")
    assert "/* Compact footer" in css

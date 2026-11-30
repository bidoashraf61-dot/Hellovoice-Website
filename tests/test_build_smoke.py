from conftest import page

PAGES = ["index.html", "about-us/index.html",
         "service/influencer-campaigns/index.html", "service/index.html"]


def test_pages_exist(built_site):
    for rel in PAGES:
        html = page(built_site, rel)
        assert html.count("<h1") == 1, rel

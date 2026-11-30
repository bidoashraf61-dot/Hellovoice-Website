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


def _section(html):
    m = re.search(r'<section class="hc_section[^"]*" id="helvi-connect".*?</section>', html, re.S)
    return m.group(0) if m else None


def test_section_placement(built_site):
    home = page(built_site, "index.html")
    film_end = home.index("</section>", home.index('class="film_feature is-home"'))
    assert home[film_end + len("</section>"):].lstrip().startswith('<section class="hc_section')
    about = page(built_site, "about-us/index.html")
    hc = about.index('id="helvi-connect"')
    assert about.index('<section class="cta_section"') > hc
    assert "<section" not in about[about.index("</section>", hc) + 10:about.index('<section class="cta_section"')]
    inf = page(built_site, "service/influencer-campaigns/index.html")
    assert _section(inf) and "ig_cat_section" not in inf


def test_section_content(built_site):
    for rel in ["index.html", "about-us/index.html", "service/influencer-campaigns/index.html"]:
        s = _section(page(built_site, rel))
        assert s, rel
        assert re.search(r'<img\b[^>]*connect-logo', s)
        assert s.count('class="hc_module"') == 3
        assert 'class="hc_slider"' in s
        for label in ("Request access", "Sign in"):
            assert re.search(rf'<a\b[^>]*href="{URL}"[^>]*>.*?{label}', s, re.S), (rel, label)


def test_no_access_code_copy(built_site):
    for rel in ALL:
        low = page(built_site, rel).lower()
        assert "access code" not in low and "request a code" not in low, rel


def test_no_request_access_anchor(built_site):
    for f in built_site.rglob("*.html"):
        assert 'href="#request-access"' not in f.read_text(encoding="utf-8"), f


def test_missing_anchor_fails():
    import helvi_connect as HCX
    import pytest
    with pytest.raises(SystemExit):
        HCX.place_after("<main></main>", "film_feature is-home", "x")
    with pytest.raises(SystemExit):
        HCX.place_before("<main></main>", "cta_section", "x")



def test_helloVoice_logo_not_text(built_site):
    for rel in ["index.html", "about-us/index.html", "service/influencer-campaigns/index.html"]:
        s = _section(page(built_site, rel))
        assert "A HelloVoice product" not in s
        assert re.search(r'<img\b[^>]*class="hc_maker"[^>]*src="/assets/brand/logo-knockout\.webp"[^>]*alt="HelloVoice"', s), rel


def test_home_link_in_header(built_site):
    for rel in ["about-us/index.html", "service/influencer-campaigns/index.html"]:
        html = page(built_site, rel)
        nav = re.findall(r'<a\b[^>]*class="nav_link[^"]*"[^>]*>.*?</a>', html, re.S)
        assert 'href="/"' in nav[0] and "Home" in nav[0], rel


def test_screens_larger_column(built_site):
    css = (built_site / "assets" / "css" / "clone.css").read_text(encoding="utf-8")
    assert "/* Bigger screens" in css


def test_screens_slider(built_site):
    s = _section(page(built_site, "index.html"))
    slides = re.findall(r'<img\b[^>]*class="hc_slide( is-on)?" src="/assets/helvi/screens/(\d)\.webp\?v=[0-9a-f]{8}"', s)
    assert len(slides) == 5 and slides[0][0] == " is-on" and all(not on for on, _ in slides[1:])
    assert re.search(r'<button[^>]*class="hc_arrow is-prev"[^>]*aria-label="Previous screen"', s)
    assert re.search(r'<button[^>]*class="hc_arrow is-next"[^>]*aria-label="Next screen"', s)
    dots = re.findall(r'<button[^>]*class="hc_dot( is-on)?"[^>]*aria-label="Screen (\d) of 5"', s)
    assert len(dots) == 5 and dots[0][0] == " is-on"
    assert "<video" not in s
    js = (built_site / "assets" / "js" / "motion.js").read_text(encoding="utf-8")
    assert "hcSlider" in js


def test_maker_logo_in_actions_row(built_site):
    s = _section(page(built_site, "index.html"))
    actions = re.search(r'<div class="hc_actions">(.*?)</div>', s, re.S).group(1)
    assert 'class="hc_maker"' in actions

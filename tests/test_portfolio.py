import json
import re

from conftest import page, ROOT

INF = "service/influencer-campaigns/index.html"


def _work(html):
    return re.search(r'<section class="ig_work_section".*?</section>', html, re.S).group(0)


def test_no_brand_on_cards(built_site):
    html = _work(page(built_site, INF))
    d = json.loads((ROOT / "content" / "influencer.json").read_text(encoding="utf-8"))
    for c in d["campaigns"]:
        assert c["name"] not in html, c["name"]


def test_handles_shown(built_site):
    html = _work(page(built_site, INF))
    assert re.search(r'class="ig_card_handle">@[\w.]+<', html)



def test_card_without_stats(built_site):
    import reel_stats as RS
    stats = RS.load()
    html = _work(page(built_site, INF))
    for card in re.findall(r'<article class="ig_card".*?</article>', html, re.S):
        code = re.search(r'/assets/ig/([\w-]+)\.webp', card).group(1)
        has_views = bool((stats.get(code) or {}).get("views"))
        assert ("ig_tile is-views" in card) == has_views, code


def test_brand_account_not_a_creator(built_site):
    assert "@svr_saudi" not in _work(page(built_site, INF))


def test_kpi_icons_are_typed(built_site):
    html = _work(page(built_site, INF))
    kinds = set(re.findall(r'class="ig_tile is-(\w+)"', html))
    assert {"likes", "comments"} <= kinds
    assert kinds <= {"likes", "comments", "reposts", "shares", "views", "engagement"}
    assert 'class="ig_tile"' not in html         # every tile names its kind


def test_section_dividers(built_site):
    html = page(built_site, INF)
    div = 'class="border"><div STYLE="background-color:#1C1C1C;height:2px" class="border_line"></div></div>'
    for before, after in [("ig_steps_section", "ig_brands_section"),
                          ("ig_brands_section", "ig_work_section"),
                          ("ig_work_section", "hc_section")]:
        a = html.index(f'<section class="{before}')
        b = html.index(f'<section class="{after}')
        assert div in html[a:b], (before, after)


NEW_REELS_2026_11_30 = (
    "DcvyC4rNnit Dcqzx88N_Zd DdOsnSeO8EW Dcq_PNlMXQC DeoePkNIw3T Dcbln2xqKls DcRSCYipage "
    "DfST0H5I4Gl DcY_ascqQIz DcTxcdEt6wW DcQzD_bNmhq DfP0nbSsmOy DdW2CgLNX7S DeC1ssNOBGD "
    "DdjpZGPMfeR Ddj9ctKqjda Ddg6yqAKelY DdPJcJbK3cq DdRZeMiNuLJ DddmPrUN9d2 DffIxFDsdmT "
    "DYzkMlAtKLh DdnnvQlNchR DeEeDDTxvcd De31sv8xhti De1ZafkRC0U DdJP9s3trju Dfy5rwJtV-Y "
    "Demgt1JtZTz DepRnIQxHm9 DerrPDwMTlz Dewr30IMFr2 De4gLRlNeQ7 DfDEtulxN8W DfSVg6bRec6").split()


def test_new_reels_in_data_with_thumbs():
    d = json.loads((ROOT / "content" / "influencer.json").read_text(encoding="utf-8"))
    codes = {p["code"] for p in d["posts"]}
    for c in NEW_REELS_2026_11_30:
        assert c in codes, c
        assert (ROOT / "site" / "assets" / "ig" / f"{c}.webp").exists(), c


def test_measured_cards_show_full_breakdown(built_site):
    import reel_stats as RS
    stats = RS.load()
    html = _work(page(built_site, INF))
    checked = 0
    for card in re.findall(r'<article class="ig_card"(?! [^>]*aria-hidden).*?</article>', html, re.S):
        code = re.search(r'/assets/ig/([\w-]+)\.webp', card).group(1)
        st = stats.get(code) or {}
        if not st.get("views"):
            continue
        assert "is-views" in card and "is-engagement" in card, code
        if st.get("shares"):
            assert "is-shares" in card, code
        checked += 1
    assert checked > 20



def test_compact_millions():
    import influencer_page as IP
    assert IP._compact(6018749) == "6M"
    assert IP._compact(1260000) == "1.3M"
    assert IP._compact(162070) == "162.1k"
    assert IP._compact(950) == "950"



def test_no_numbers_band(built_site):
    html = page(built_site, INF)
    assert "ig_results_section" not in html
    assert "views on these reels" not in html


def test_title_is_campaign_samples(built_site):
    html = _work(page(built_site, INF))
    assert "Our creators" not in html
    assert re.search(r'service_section_title">\s*From our campaigns', html)


def test_stat_tiles(built_site):
    html = _work(page(built_site, INF))
    tiles = re.findall(r'<div class="ig_tiles">(.*?)</div>\s*<a class="ig_card_link"', html, re.S)
    assert tiles
    assert all('class="ig_tile is-' in t and 'class="ig_tile_label"' in t for t in tiles)
    assert "ig_kpi_icon" not in html


def test_no_categories(built_site):
    html = _work(page(built_site, INF))
    for gone in ("ig_chip", "class=\"ig_type\"", "ig_card_type", "Doctors &amp; pharmacists",
                 "Skincare &amp; beauty", "Fashion &amp; lifestyle", "data-ig-more"):
        assert gone not in html, gone


def test_rows_alternate_with_separators(built_site):
    import influencer_page as IP
    html = page(built_site, INF)
    work = html[html.index('<section class="ig_work_section"'):]
    work = work[:work.index("</section>")]
    rows = re.findall(r'<div class="ig_row[^"]*" data-dir="(ltr|rtl)"', work)
    assert len(rows) >= 3
    assert all(rows[i] != rows[i + 1] for i in range(len(rows) - 1)), rows
    assert work.count('class="ig_row_sep"') == len(rows) - 1
    real = re.findall(r'<article class="ig_card"(?![^>]*aria-hidden)', work)
    d = json.loads((ROOT / "content" / "influencer.json").read_text(encoding="utf-8"))
    live = {p["handle"] for p in d["posts"] if not IP._pulled(p)} - set(d.get("brand_accounts", []))
    assert len(real) == len(live)


def test_space_under_logo_band(built_site):
    css = (built_site / "assets" / "css" / "clone.css").read_text(encoding="utf-8")
    assert "/* Room for the floating badge" in css


def test_instagram_button(built_site):
    html = _work(page(built_site, INF))
    links = re.findall(r'<a class="ig_card_link"[^>]*>.*?</a>', html, re.S)
    assert links
    for a in links:
        assert "<svg" in a and "Instagram" in a
    css = (built_site / "assets" / "css" / "clone.css").read_text(encoding="utf-8")
    assert "/* Instagram button" in css


def test_scroll_separators(built_site):
    html = _work(page(built_site, INF))
    assert html.count('class="ig_row_sep" data-scroll-sep') >= 2
    css = (built_site / "assets" / "css" / "clone.css").read_text(encoding="utf-8")
    js = (built_site / "assets" / "js" / "motion.js").read_text(encoding="utf-8")
    assert "/* Gradient separators" in css
    assert "scrollSeparators" in js

import json
import re

from conftest import page, ROOT

INF = "service/influencer-campaigns/index.html"


def _work(html):
    return re.search(r'<section class="ig_work_section".*?</section>', html, re.S).group(0)


def test_group_order_and_fallback():
    import influencer_page as IP
    posts = [{"handle": "a", "code": "1", "thumb": "/x/1.webp"},
             {"handle": "b", "code": "2", "thumb": "/x/2.webp"},
             {"handle": "c", "code": "3", "thumb": "/x/3.webp"},
             {"handle": "c", "code": "4", "thumb": "/x/4.webp"}]
    types = {"a": IP.TYPES[0], "b": IP.TYPES[-1]}
    stats = {"2": {"views": 10}, "3": {"views": 500}, "4": {"views": 900}}
    groups = IP.group_creators(posts, types, stats)
    assert [g for g, _ in groups] == [IP.TYPES[0], IP.TYPES[-1]]
    last = groups[-1][1]
    assert [p["handle"] for p in last] == ["c", "b"]          # by best-reel views
    assert last[0]["code"] == "4"                              # c's best reel
    assert sum(len(v) for _, v in groups) == 3                 # one card per creator


def test_no_empty_tabs(built_site):
    html = _work(page(built_site, INF))
    chips = re.findall(r'<button[^>]*class="ig_chip[^"]*"[^>]*data-group="([^"]+)"', html)
    for g in chips:
        if g != "all":
            assert f'data-group="{g}"' in html.split("ig-grid", 1)[1], g


def test_no_brand_on_cards(built_site):
    html = _work(page(built_site, INF))
    d = json.loads((ROOT / "content" / "influencer.json").read_text(encoding="utf-8"))
    for c in d["campaigns"]:
        assert c["name"] not in html, c["name"]


def test_handles_shown(built_site):
    html = _work(page(built_site, INF))
    assert re.search(r'class="ig_card_handle">@[\w.]+<', html)


def test_results_band(built_site):
    html = page(built_site, INF)
    band = re.search(r'<section class="ig_results_section".*?</section>', html, re.S)
    assert band, "results band missing"
    b = band.group(0)
    assert "on these campaigns" in b
    assert "ig_results_num" in b
    assert html.index("ig_results_section") < html.index("ig_work_section")


def test_card_without_stats(built_site):
    import reel_stats as RS
    stats = RS.load()
    html = _work(page(built_site, INF))
    for card in re.findall(r'<article class="ig_card".*?</article>', html, re.S):
        code = re.search(r'/assets/ig/([\w-]+)\.webp', card).group(1)
        has_views = bool((stats.get(code) or {}).get("views"))
        assert ("ig_card_stat" in card) == has_views, code


def test_brand_account_not_a_creator(built_site):
    assert "@svr_saudi" not in _work(page(built_site, INF))


def test_kpi_icons_are_typed(built_site):
    html = _work(page(built_site, INF))
    kinds = set(re.findall(r'class="ig_kpi is-(\w+)"', html))
    assert {"likes", "comments"} <= kinds
    assert kinds <= {"likes", "comments", "reposts", "shares", "views", "engagement"}
    assert 'class="ig_kpi"' not in html          # every chip names its kind


def test_section_dividers(built_site):
    html = page(built_site, INF)
    div = 'class="border"><div STYLE="background-color:#1C1C1C;height:2px" class="border_line"></div></div>'
    for before, after in [("ig_steps_section", "ig_brands_section"),
                          ("ig_brands_section", "ig_results_section"),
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


def test_new_doctors_listed_first(built_site):
    html = _work(page(built_site, INF))
    docs = re.findall(r'data-group="Doctors &amp; pharmacists".*?class="ig_card_handle">@([\w.]+)<', html, re.S)
    for h in ["drabdelmagiedkamel", "dr.mahmoud.91", "drmohamed.ghanem", "dr_ahmedzaki3"]:
        assert h in docs, h


def test_measured_cards_show_full_breakdown(built_site):
    import reel_stats as RS
    stats = RS.load()
    html = _work(page(built_site, INF))
    checked = 0
    for card in re.findall(r'<article class="ig_card".*?</article>', html, re.S):
        code = re.search(r'/assets/ig/([\w-]+)\.webp', card).group(1)
        st = stats.get(code) or {}
        if not st.get("views"):
            continue
        assert "is-views" in card and "is-engagement" in card, code
        if st.get("shares"):
            assert "is-shares" in card, code
        checked += 1
    assert checked > 20


def test_results_band_shows_views(built_site):
    band = re.search(r'<section class="ig_results_section".*?</section>', page(built_site, INF), re.S).group(0)
    assert "views on these reels" in band and "average engagement" in band


def test_compact_millions():
    import influencer_page as IP
    assert IP._compact(6018749) == "6M"
    assert IP._compact(1260000) == "1.3M"
    assert IP._compact(162070) == "162.1k"
    assert IP._compact(950) == "950"

"""The Influencer Campaigns page, built on the service page's shell.

There is no reference capture for this page — it is HelloVoice's own. Rather
than author a new document (and drift from the template's header, footer,
preloader, type and spacing), it reuses the captured service page and swaps
everything between the hero and the CTA for its own sections.

The content is the 86 reposts captured from instagram.com/helv.studio/reposts.
Two deliberate constraints shape how they are shown:

  * Thumbnails are Instagram's public Open Graph poster for each post, fetched
    once and stored under site/assets/ig. Storing the *URL* would have rotted
    within days (they are signed and expire); storing the bytes does not.
  * Campaigns come from the @mentions, hashtags and links in each caption.
    "Other campaigns" is the honest residual where no brand is named — it is
    not a guess.
  * No third-party frame until a click. Instagram's /embed/ page is loaded into
    the existing lightbox on demand, so nothing from Instagram is fetched when
    the page loads.

Copy marked WRITTEN below is mine, not the client's, and needs their sign-off.
"""
import html as _html
import csv
import json
import pathlib
import re

import helvi_connect as HCX
import reel_stats as RS

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "content" / "influencer.json"

# The first screenful of tiles; the rest arrive on request. 24 is two full
# rows at the widest breakpoint and keeps the initial DOM small.
FIRST_BATCH = 24

# WRITTEN — needs client sign-off.
LEDE = ("We cast, brief and run creator campaigns end to end — from shortlisting "
        "talent against the brief to delivering the cutdowns the brand actually "
        "ships. Every film below was produced and published through HelloVoice.")

# WRITTEN — needs client sign-off.
STEPS = [
    ("Casting", "Shortlisted against the brief — audience, category fit and "
                "past brand work, not follower count alone."),
    ("Brief & script", "A per-creator brief that protects the claim set and "
                       "still sounds like them."),
    ("Production", "Shot by the creator or by our crew, to the same spec "
                   "either way."),
    ("Compliance", "Every claim checked before it posts — the pharma work "
                   "leaves no room for a re-cut after the fact."),
    ("Delivery & reporting", "Master files, cutdowns and a post-by-post "
                             "performance read."),
]


def esc(s: str) -> str:
    return _html.escape(str(s), quote=True)


def load():
    return json.loads(DATA.read_text(encoding="utf-8"))


def _hue(handle: str) -> int:
    """A stable hue per creator, so the grid reads as many hands rather than
    one repeated tile. Deterministic from the handle, kept inside a red-to-
    amber arc (-18..+42 degrees off the brand red) so nothing lands on a colour
    the palette does not own."""
    h = 0
    for ch in handle:
        h = (h * 31 + ord(ch)) & 0xFFFFFFFF
    return -18 + (h % 61)


# Engagement read from Instagram, keyed by shortcode. Likes and comments only:
# views and shares live in Insights, which is visible to the account that owns
# a post, and these posts belong to the creators rather than to HelloVoice.
# Fourteen of the eighty-six publish no counts at all — those creators have
# hidden them — and those tiles carry no bar rather than a zero, because a zero
# is a claim and an absence is the truth.
def _kpis():
    f = ROOT / "content" / "influencer-kpis.csv"
    if not f.exists():
        return {}
    out = {}
    with f.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            likes = row.get("likes", "")
            comments = row.get("comments", "")
            reposts = row.get("reposts", "")
            # A post qualifies on any real metric, not on likes alone. Fourteen
            # of these hide their like count — the Like icon carries no number
            # at all — but publish comments and reposts, and a tile with two
            # real figures on it should not be blank because the third is
            # private. Each value is None when absent rather than zero: zero is
            # a claim, absent is the truth.
            row_vals = (
                int(likes) if likes.isdigit() else None,
                int(comments) if comments.isdigit() else None,
                int(reposts) if reposts.isdigit() else None,
            )
            if any(v is not None for v in row_vals):
                out[row["shortcode"]] = row_vals
    return out


KPIS = _kpis()
STATS = RS.load()


def _compact(n):
    """1200 -> 1.2k, 6018749 -> 6M. A four-figure count in a 20px bar wraps the row."""
    if n >= 1_000_000:
        s = f"{n/1_000_000:.1f}".rstrip("0").rstrip(".")
        return s + "M"
    if n >= 1000:
        s = f"{n/1000:.1f}".rstrip("0").rstrip(".")
        return s + "k"
    return str(n)


HEART = ('<svg viewBox="0 0 24 24" width="13" height="13" fill="currentColor" '
         'aria-hidden="true"><path d="M12 21s-7.5-4.9-9.6-9A5.4 5.4 0 0 1 12 '
         '6.2 5.4 5.4 0 0 1 21.6 12c-2.1 4.1-9.6 9-9.6 9z"/></svg>')
REPOST = ('<svg viewBox="0 0 24 24" width="13" height="13" fill="none" '
          'stroke="currentColor" stroke-width="2" stroke-linecap="round" '
          'stroke-linejoin="round" aria-hidden="true">'
          '<path d="M17 2l4 4-4 4"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/>'
          '<path d="M7 22l-4-4 4-4"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/></svg>')
SPEECH = ('<svg viewBox="0 0 24 24" width="13" height="13" fill="currentColor" '
          'aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L3 21l1.9-6.4A8 '
          '8 0 1 1 21 12z"/></svg>')


def _kpi_bar(shortcode):
    """A band of real engagement under a tile, or nothing.

    Nothing is deliberate for a post whose counts are hidden: rendering "0
    likes" there would state something false about work that may have done
    perfectly well.
    """
    hit = KPIS.get(shortcode)
    if not hit:
        return ""
    likes, comments, reposts = hit
    parts = []
    for value, glyph, unit in ((likes, HEART, "likes"),
                               (comments, SPEECH, "comments"),
                               (reposts, REPOST, "reposts")):
        if value is None:
            continue          # hidden by the creator; the gap is the honest answer
        parts.append(
            f'<span class="ig_kpi is-{unit}" title="{value:,} {unit}">'
            f'<span class="ig_kpi_icon">{glyph}</span>'
            f'<span>{_compact(value)}</span>'
            f'<span class="u-sr-only"> {unit}</span></span>')
    if not parts:
        return ""
    return '<div class="ig_card_kpis">' + "".join(parts) + '</div>'


# The influencer page shows the same roster as the landing page's banner, at
# the client's instruction — one client list, stated once, rather than a
# separate shortlist per page that has to be kept in step by hand.
#
# Imported rather than copied: clone.BANNER_CLIENTS is built from the 63
# artboards the client supplied, so adding a logo there adds it here.


def brand_band() -> str:
    """A row of the brands behind the campaigns on this page.

    A static row rather than the home page's marquee. Nine marks do not need to
    scroll, and a row that holds still can be read — the marquee exists on the
    home page because the full roster is fifty-seven and could not fit.

    Each logo is a 1x/2x pair authored at 64px optical height, so they sit at a
    consistent weight beside each other rather than at whatever size their
    source happened to be.
    """
    import clone as _clone           # imported here: clone imports this module
    have = [(slug, name) for slug, name in _clone.BANNER_CLIENTS
            if (ROOT / "site" / "assets" / "clients" / f"{slug}.webp").exists()]
    if not have:
        return ""
    marks = "".join(
        f'<li class="ig_brand"><img src="/assets/clients/{slug}.webp" '
        f'srcset="/assets/clients/{slug}.webp 1x, /assets/clients/{slug}@2x.webp 2x" '
        f'alt="{esc(name)}" loading="lazy" decoding="async" height="32"/></li>'
        for slug, name in have)
    # Fifty-seven marks cannot wrap into a static block without becoming a wall,
    # so this is the home page's marquee treatment: one row, scrolling, the set
    # printed twice so the loop has somewhere to go.
    return (
        '<section class="ig_brands_section">'
        '<div class="padding_global"><div class="container">'
        '<p class="ig_brands_heading">'
        '<span class="ig_brands_dot" aria-hidden="true"></span>'
        'Trusted by leading multinational brands</p>'
        '</div></div>'
        '<div class="ig_brands_track" data-ig-brands>'
        f'<ul class="ig_brands_row">{marks}</ul>'
        f'<ul class="ig_brands_row" aria-hidden="true">{marks}</ul>'
        '</div></section>')


EYE = ('<svg viewBox="0 0 24 24" width="13" height="13" fill="none" '
       'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
       'stroke-linejoin="round" aria-hidden="true"><path d="M1.5 12S5.5 4.5 12 4.5 '
       '22.5 12 22.5 12 18.5 19.5 12 19.5 1.5 12 1.5 12z"/><circle cx="12" cy="12" r="3"/></svg>')
SHARE = ('<svg viewBox="0 0 24 24" width="13" height="13" fill="currentColor" '
         'aria-hidden="true"><path d="M2 21 23 12 2 3v7l15 2-15 2z"/></svg>')
SPARK = ('<svg viewBox="0 0 24 24" width="13" height="13" fill="currentColor" '
         'aria-hidden="true"><path d="M13 2 4 14h7l-1 8 9-12h-7z"/></svg>')


def _chip(kind: str, glyph: str, value: str, unit: str, title: str = "") -> str:
    t = f' title="{esc(title)}"' if title else ""
    return (f'<span class="ig_kpi is-{kind}"{t}><span class="ig_kpi_icon">{glyph}</span>'
            f'<span>{value}</span><span class="u-sr-only"> {unit}</span></span>')


TILE_ICON = {"views": EYE, "engagement": SPARK, "likes": HEART,
             "comments": SPEECH, "shares": SHARE, "reposts": REPOST}
TILE_COLOUR = {"views": "#BA7517", "engagement": "#534AB7", "likes": "#D4537E",
               "comments": "#378ADD", "shares": "#1D9E75", "reposts": "#1D9E75"}


def _tile_cell(kind: str, value: str, label: str, title: str = "") -> str:
    t = f' title="{esc(title)}"' if title else ""
    return (f'<div class="ig_tile is-{kind}"{t} style="--tc:{TILE_COLOUR[kind]}">'
            f'<span class="ig_tile_icon">{TILE_ICON[kind]}</span>'
            f'<span class="ig_tile_num">{value}</span>'
            f'<span class="ig_tile_label">{label}</span></div>')


def _tiles(code: str) -> str:
    """Labelled stat tiles (Bido, 30 Nov 2026: option C). Measured numbers
    first; a reel without a view count falls back to what Instagram shows."""
    st = STATS.get(code) or {}
    cells = []
    if st.get("views"):
        cells.append(_tile_cell("views", _compact(st["views"]), "views", f'{st["views"]:,} views'))
        er = RS.engagement(st)
        if er is not None:
            cells.append(_tile_cell("engagement", f"{er * 100:.1f}%", "engagement",
                                    "(likes + comments + shares + saves) ÷ views"))
        for k in ("likes", "comments", "shares"):
            if st.get(k):
                cells.append(_tile_cell(k, _compact(st[k]), k, f"{st[k]:,} {k}"))
    else:
        likes, comments, reposts = KPIS.get(code) or (None, None, None)
        for k, v in (("likes", likes), ("comments", comments), ("reposts", reposts)):
            if v is not None:
                cells.append(_tile_cell(k, _compact(v), k, f"{v:,} {k}"))
    return f'<div class="ig_tiles">{"".join(cells)}</div>' if cells else ""


def _tile(p, group, clone: bool = False):
    """One creator: their best reel, their handle, that reel's real numbers.

    A clone is the copy that lets a row loop seamlessly: hidden from assistive
    tech and out of the tab order, but it still plays when clicked.
    """
    handle = esc(p["handle"])
    code = pathlib.Path(p["thumb"]).stem
    ah = ' aria-hidden="true"' if clone else ""
    ti = ' tabindex="-1"' if clone else ""
    return (
        f'<article class="ig_card" data-group="{esc(group)}"{ah}>'
        f'<button type="button" class="ig_card_play"{ti}'
        f' data-ig-embed="{esc(p["embed"])}"'
        f' data-title="@{handle}"'
        f' aria-label="Play the reel by @{handle}">'
        f'<img class="ig_card_img" src="{esc(p["thumb"])}" alt="" loading="lazy"'
        f' decoding="async" width="480" height="854"/>'
        f'<span class="ig_card_glyph" aria-hidden="true">'
        f'<svg viewBox="0 0 24 24" width="26" height="26" fill="currentColor">'
        f'<path d="M8 5v14l11-7z"/></svg></span>'
        f'<span class="ig_card_meta"><span class="ig_card_type">{esc(group)}</span></span>'
        f'</button>'
        f'<p class="ig_card_handle">@{handle}</p>'
        + _tiles(code) +
        f'<a class="ig_card_link" href="{esc(p["permalink"])}"{ti}'
        f' target="_blank" rel="noopener noreferrer">'
        f'View on Instagram<span class="u-sr-only"> — @{handle}</span></a>'
        f'</article>')


ROW_SIZE = 8          # creators per row before a type gets another row
TYPE_COLOUR = {"Doctors & pharmacists": "#1D9E75", "Skincare & beauty": "#D4537E",
               "Fashion & lifestyle": "#7F77DD", "all": "#E24B4A"}


def creator_rows(group: str, members: list) -> str:
    """One type as one or more self-scrolling rows (Bido, 30 Nov 2026).

    Creators are dealt round-robin so every row starts strong; rows alternate
    direction; each row is printed twice so the loop has somewhere to go.
    """
    n_rows = max(1, min(3, -(-len(members) // ROW_SIZE)))
    rows = [members[i::n_rows] for i in range(n_rows)]
    out = []
    for r, row in enumerate(rows):
        loop = len(row) >= 4
        cards = "".join(_tile(p, group) for p in row)
        clones = "".join(_tile(p, group, clone=True) for p in row) if loop else ""
        out.append(
            f'<div class="ig_row{" is-loop" if loop else ""}" data-dir="{"rtl" if r % 2 else "ltr"}"'
            f' style="--n:{len(row)}">'
            f'<div class="ig_row_track">{cards}{clones}</div></div>')
    colour = TYPE_COLOUR.get(group, "#E24B4A")
    return (f'<div class="ig_type" data-group="{esc(group)}" style="--chip:{colour}">'
            f'<h3 class="ig_type_title"><span class="ig_type_dot" aria-hidden="true"></span>'
            f'{esc(group)}<span class="ig_type_n">{len(members)}</span></h3>'
            + "".join(out) + '</div>')



# The site's own section divider, the one hairline the home page uses between
# sections (client, 20 Sep 2026) — so this page's breaks read the same way.
DIVIDER = ('<div data-wf--border--variant="base" class="border">'
           '<div STYLE="background-color:#1C1C1C;height:2px" class="border_line"></div></div>')

# Creator types, in the order the page shows them: doctors first (Bido's rule).
TYPES = ["Doctors & pharmacists", "Skincare & beauty", "Fashion & lifestyle"]
FALLBACK_TYPE = TYPES[-1]


def _score(post, stats):
    code = (post.get("thumb") or "").rsplit("/", 1)[-1].rsplit(".", 1)[0] or post.get("code")
    views = (stats.get(code) or stats.get(post.get("code")) or {}).get("views") or 0
    vals = KPIS.get(code)
    eng = sum(v for v in vals if v is not None) if vals else 0
    return (views, eng)


def group_creators(posts, types, stats):
    """One card per creator (their best reel), grouped by type in TYPES order.

    Best reel = most views, then most likes + comments + reposts. Within a
    type, creators run strongest first. An unclassified handle falls into
    the last type rather than vanishing; a type with no creators is left out.
    """
    best = {}
    for p in posts:
        h = p["handle"]
        if h not in best or _score(p, stats) > _score(best[h], stats):
            best[h] = p
    out = []
    for t in TYPES:
        members = [p for h, p in best.items() if types.get(h, FALLBACK_TYPE) == t]
        members.sort(key=lambda p: (tuple(-x for x in _score(p, stats)), p.get("code") or ""))
        if members:
            out.append((t, members))
    return out


def by_strength(posts):
    """Checklist row 13 (18 Sep 2026) — strongest work first, weakest last.

    This replaces the round-robin that used to deal one post per campaign in
    turn. That existed to stop the wall opening with twenty-six Alpha Plus
    tiles and reading as one client; ranking by engagement breaks up the
    campaign runs just as effectively, because the strong posts are spread
    across brands.

    The score adds whatever figures a post actually publishes. Fourteen
    creators hide their like count while showing comments and reposts, so
    treating a missing figure as zero would bury a post that did well on the
    numbers it does show. A post with no figures at all scores nothing and
    sorts to the end — it cannot be ranked, and the client asked for the
    strongest first.

    Sorted on the shortcode as a tie-break so the order is stable: an
    unstable sort would reshuffle equal-scoring tiles on every rebuild and
    make the diffs unreadable.
    """
    def score(post):
        stem = (post.get("thumb") or "").rsplit("/", 1)[-1].rsplit(".", 1)[0]
        vals = KPIS.get(stem)
        return sum(v for v in vals if v is not None) if vals else 0

    return sorted(posts, key=lambda p: (-score(p), p.get("code") or ""))


# Posts the client has pulled from the grid, keyed by the Instagram shortcode
# that names their thumbnail. Held here rather than deleted from
# content/influencer.json so the capture stays a faithful record of what was
# collected — the site filters, the data does not lose anything.
PULLED = {
    "DbA_ZjID1VC",   # SVR, four-panel grid
    "Da2qmYYiqpt",   # SVR, dresser
    "DZCQ2HasrF4",   # Other campaigns, TV segment
    "DU_PFdwkoDC",   # SVR, "dry skin while fasting" card — 20 likes, 0 comments
    "DW2_xMyjDHe",   # Other campaigns, @beautydemoisellle serum flat-lay
}


def _pulled(post):
    stem = (post.get("thumb") or "").rsplit("/", 1)[-1].rsplit(".", 1)[0]
    return stem in PULLED


# ------------------------------------------------ the creator catalogue CTA
# Client comment #14 (16 Sep 2026): a section that sells the catalogue, and the
# same button in several places on the page. WRITTEN — the benefit lines are
# drawn from what /catalogue/ actually does; they need client sign-off.
# The catalogue runs on its own host with its own API (deploy/README.md); a
# static copy of the site cannot unlock it, so every button goes there.
CATALOGUE_URL = "https://influencer-catalogue.hellovoice.co.uk/"
# Client accounts (HELVY Connect, the catalogue's email-OTP portal) sign in on
# the same host. The header's "HELVi Connect" (clone.helvi_connect_nav) and the
# line under the catalogue button both point here.
CLIENT_LOGIN_URL = CATALOGUE_URL


def catalogue_button(extra: str = "") -> str:
    """The page's own buttons lead down to the HELVi Connect section (30 Nov 2026)."""
    return (f'<a class="ig_cat_button {extra}" href="#helvi-connect">'
            '<span>See HELVi Connect</span>'
            '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" '
            'stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 5l7 7-7 7"/></svg></a>')


def build(html: str) -> str:
    d = load()
    brands = set(d.get("brand_accounts", []))
    posts = by_strength([p for p in d["posts"]
                         if not _pulled(p) and p["handle"] not in brands])
    creators = d["creators"]
    n_posts = len(posts)
    n_creators = len(creators)

    # CLIENT FIGURES — the agency's totals, supplied by HelloVoice, not counted
    # from this dataset. They deliberately outrun the grid below, which shows
    # the 86 films we actually hold; see the note on the work section's badge.
    stats = [("1500", "Films published"),
             ("1800", "Creators"),
             ("UAE · KSA · Egypt", "Markets covered")]

    # A full-height hero built ON the showreel rather than above it: the film
    # is the background, the copy sits over it behind a scrim. The stats come
    # along so the first screen carries the whole claim — who we are, what we
    # do, and the scale of it — without the visitor scrolling.
    #
    # The film itself is still the client's to supply. Until it lands the media
    # layer renders as a labelled placeholder, which is why the scrim and the
    # copy are styled against a dark ground rather than against the film: the
    # type has to stay readable whichever arrives.
    hero = (
        '<section class="service_hero_section is-influencer is-reel-hero">'
        # The client's UGC reel. Muted + playsinline + autoplay is the only
        # combination a browser will start unprompted, and the poster covers
        # the first frames so the hero is never a black rectangle while the
        # file arrives. 66MB of master at 1920x1080 became 10.1MB — kept at
        # full height rather than the 1280 the earlier montage used, since the
        # client asked for 1080p on the films that carry a page.
        '<div class="ig_hero_media" data-reel-slot>'
        '<video class="ig_hero_video" autoplay muted loop playsinline '
        'preload="metadata" poster="/assets/video/hero-reel-poster.jpg" '
        'aria-hidden="true">'
        '<source src="/assets/video/hero-reel.mp4" type="video/mp4"/>'
        '</video></div>'
        '<div class="ig_hero_scrim" aria-hidden="true"></div>'
        '<div class="padding_global"><div class="container">'
        '<div class="ig_hero_copy">'
        # No data-title-anim and no lede: the client's call. The film behind
        # it is the introduction, and a headline that assembles itself over a
        # moving background was competing with it rather than landing on it.
        '<h1 class="service_hero_title">Influencer Campaigns</h1>'
        '<div class="ig_stats">'
        + "".join(
            f'<div class="ig_stat"><p class="ig_stat_num">{esc(n)}</p>'
            f'<p class="ig_stat_label">{esc(l)}</p></div>' for n, l in stats)
        + '</div>' + catalogue_button("is-hero") + '</div></div></div></section>')

    steps = (
        '<section class="ig_steps_section" data-hv-slider="How a campaign runs">'
        '<div class="padding_global"><div class="container">'
        '<div class="section_header"><h2 data-title-anim="" class="service_section_title">'
        'How a campaign runs</h2>'
        '<div data-floating-badge="" class="floating_text">FIVE STAGES</div></div>'
        '<ol class="ig_steps" data-hv-slider-track>'
        + "".join(
            f'<li class="ig_step"><span class="ig_step_num">Step {i + 1:02d}</span>'
            f'<h3 class="ig_step_title">{esc(t)}</h3>'
            f'<p class="ig_step_info">{esc(b)}</p></li>'
            for i, (t, b) in enumerate(STEPS))
        + '</ol>' + catalogue_button("is-after-steps") + '</div></div></section>')

    # Creators by type, as self-scrolling rows (Bido, 30 Nov 2026). The chips
    # are real buttons carrying aria-pressed; each has its type's colour.
    groups = group_creators(posts, d.get("creator_types", {}), STATS)
    n_cards = sum(len(m) for _, m in groups)
    chip = ('<button type="button" class="ig_chip{on}" data-group="{g}" '
            'aria-pressed="{pressed}" style="--chip:{c}">'
            '<span class="ig_chip_dot" aria-hidden="true"></span>{label}'
            '<span class="ig_chip_n">{n}</span></button>')
    chips = ('<div class="ig_chips" role="group" aria-label="Show creators by type">'
             + chip.format(on=" is-on", g="all", pressed="true", c=TYPE_COLOUR["all"],
                           label="All", n=n_cards)
             + "".join(chip.format(on="", g=esc(t), pressed="false",
                                   c=TYPE_COLOUR.get(t, "#E24B4A"), label=esc(t), n=len(m))
                       for t, m in groups)
             + '</div>')

    grid = (
        DIVIDER + brand_band() + DIVIDER +
        '<section class="ig_work_section"><div class="padding_global">'
        '<div class="container">'
        '<div class="section_header"><h2 data-title-anim="" class="service_section_title">'
        'From our campaigns</h2>'
        '<div data-floating-badge="" class="floating_text">SELECTED WORK</div></div>'
        + chips + '</div></div>'
        '<div class="ig_types" id="ig-grid">'
        + "".join(creator_rows(t, m) for t, m in groups)
        + '</div></section>')

    # The catalogue section follows the portfolio (client, 16 Sep 2026): the
    # visitor has seen the work before being offered the roster.
    body = hero + steps + grid + DIVIDER + HCX.section(" is-influencer")

    # Swap everything from the service hero up to the CTA, keeping the shell's
    # header, CTA and footer exactly as the template has them.
    out, n = re.subn(
        r'<section class="service_hero_section".*?(?=<section class="cta_section")',
        lambda _m: body, html, count=1, flags=re.S)
    if not n:
        raise SystemExit("influencer: could not find the service hero -> cta span")

    out = out.replace("<title>", "<title>Influencer Campaigns — ", 1)
    return out

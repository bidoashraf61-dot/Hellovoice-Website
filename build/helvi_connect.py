"""HELVi Connect, HelloVoice's influencer platform, as a section of the site.

One section, three places (Bido, 30 Nov 2026): the home page right after The
Four Coats, About before the closing call to action, and the Influencer
Campaigns page in place of the old creator-catalogue block.

The platform is staff-only since 15 Nov 2026: an outside visitor who follows
either button lands on its request-access page, a member of the team on the
sign-in. So the buttons promise access and sign-in, never a login an outsider
cannot use. The screen loop is recorded from demo data only (see
build/record_portal.mjs).
"""

from __future__ import annotations

import re
from html import escape as esc
import hashlib
import pathlib

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "site" / "assets" / "helvi"


def _v(name: str) -> str:
    """Content stamp: /assets is cached for 30 days, so a new loop needs a new URL."""
    f = ASSETS / name
    return hashlib.md5(f.read_bytes()).hexdigest()[:8] if f.exists() else "0"

PORTAL = "https://influencer-catalogue.hellovoice.co.uk/"

TITLE = "Plan, run and measure influencer campaigns in one place."
LEDE = "HelloVoice’s own influencer platform. Brands get access on request."
MODULES = [
    ("select", "Select", "Find and shortlist vetted creators."),
    ("track", "Track", "Live campaign results, post by post."),
    ("intelligence", "Intelligence", "Competitor and audience insight."),
]


SCREENS = [
    "Campaign dashboard",
    "All creators, ranked",
    "What people did",
    "What people say",
    "Clicks to sales",
]


def slider() -> str:
    """The portal's screens as a slider (Bido, 30 Nov 2026): arrows and dots
    show it moves; it advances on its own and pauses on hover or focus."""
    n = len(SCREENS)
    slides = "".join(
        f'<img class="hc_slide{" is-on" if i == 0 else ""}" src="/assets/helvi/screens/{i + 1}.webp?v={_v(f"screens/{i + 1}.webp")}" '
        f'width="1520" height="760" alt="HELVi Connect: {esc(t)}"'
        f'{"" if i == 0 else " loading=\"lazy\""} decoding="async"/>'
        for i, t in enumerate(SCREENS))
    arrow = ('<button type="button" class="hc_arrow is-{k}" aria-label="{label}">'
             '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" '
             'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
             '<path d="{d}"/></svg></button>')
    dots = "".join(
        f'<button type="button" class="hc_dot{" is-on" if i == 0 else ""}" aria-label="Screen {i + 1} of {n}"'
        f'{" aria-current=\"true\"" if i == 0 else ""}></button>' for i in range(n))
    return (
        '<div class="hc_slider" data-hc-slider aria-roledescription="carousel" aria-label="HELVi Connect screens">'
        f'<div class="hc_slides">{slides}</div>'
        + arrow.format(k="prev", label="Previous screen", d="M15 5l-7 7 7 7")
        + arrow.format(k="next", label="Next screen", d="M9 5l7 7-7 7")
        + f'<div class="hc_dots">{dots}</div>'
        '<p class="hc_caption" aria-live="polite">' + esc(SCREENS[0]) + '</p>'
        '</div>')


def section(where: str = "") -> str:
    mods = "".join(
        '<li class="hc_module">'
        f'<img class="hc_module_mark" src="/assets/helvi/{k}.webp" width="128" height="128" '
        'alt="" loading="lazy" decoding="async"/>'
        f'<p class="hc_module_text"><span class="hc_module_name">{esc(n)}</span>'
        f'<span class="hc_module_line">{esc(line)}</span></p></li>'
        for k, n, line in MODULES)
    return (
        f'<section class="hc_section{where}" id="helvi-connect" aria-labelledby="hc-title">'
        '<div class="hc_glow" aria-hidden="true"></div>'
        '<div class="padding_global"><div class="container"><div class="hc_inner">'
        '<div class="hc_copy">'
        '<img class="hc_logo" src="/assets/helvi/connect-logo-dark.webp" width="640" height="320" '
        'alt="HELVi Connect" loading="lazy" decoding="async"/>'
        f'<h2 class="hc_title" id="hc-title">{esc(TITLE)}</h2>'
        f'<p class="hc_lede">{esc(LEDE)}</p>'
        f'<ul class="hc_modules">{mods}</ul>'
        '<div class="hc_actions">'
        f'<a class="hc_btn is-primary" href="{PORTAL}">Request access'
        '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
        'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M5 12h14M13 6l6 6-6 6"/></svg></a>'
        f'<a class="hc_btn is-quiet" href="{PORTAL}">Sign in</a>'
        '<span class="hc_note"><span class="u-sr-only">A product by </span>'
        '<img class="hc_maker" src="/assets/brand/logo-knockout.webp" width="760" height="166" '
        'alt="HelloVoice" loading="lazy" decoding="async"/></span>'
        '</div>'
        '</div>'
        '<figure class="hc_screens">'
        '<div class="hc_screens_bar" aria-hidden="true"><i></i><i></i><i></i>'
        '<span>influencer-catalogue.hellovoice.co.uk</span></div>'
        + slider() +
        '</figure>'
        '</div></div></div></section>')


def _section_end(html: str, start: int) -> int:
    depth = 0
    for t in re.finditer(r"<(/?)section\b[^>]*>", html[start:]):
        depth += -1 if t.group(1) else 1
        if depth == 0:
            return start + t.end()
    raise SystemExit("helvi_connect: unbalanced <section>")


def place_after(html: str, cls: str, block: str) -> str:
    m = re.search(rf'<section class="{re.escape(cls)}"', html)
    if not m:
        raise SystemExit(f"helvi_connect: no <section class=\"{cls}\"> to place after")
    end = _section_end(html, m.start())
    return html[:end] + block + html[end:]


def place_before(html: str, cls: str, block: str) -> str:
    m = re.search(rf'<section class="{re.escape(cls)}"', html)
    if not m:
        raise SystemExit(f"helvi_connect: no <section class=\"{cls}\"> to place before")
    return html[:m.start()] + block + html[m.start():]

# HELVi Connect on the website + influencer portfolio rework — design

Date: 2026-11-30 · Owner: Bido (Business Unit Manager, HelloVoice) · Site: hellovoice.co.uk
Repo: `Hellovoice-Website`, branch `main` (local worktree `Blue Admin/HELV Website Live/`). Live = `github/main` = server, verified identical 2026-11-30.

## 1. Intent

HelloVoice now has a product, **HELVi Connect** (influencer platform: Select, Track, Intelligence). The website treats it as a
"Client login" link and an out-of-date "Creator catalogue" block. Bido wants the site to **present HELVi Connect as one of
our products** and to make the influencer page **prove that we run full campaigns end to end with real results**.

Success = a brand manager leaving the site believes (a) HelloVoice runs complete influencer campaigns and can show real
results, and (b) HelloVoice has its own platform behind that work, which they can ask to access.

## 2. Scope (what changes)

### 2.1 Header button
- The current "Client login" link (header + fullscreen menu, `clone.client_login_nav`) becomes **"HELVi Connect"** with
  the **HELVi Connect icon** (`Server Access/HELVi-Connect-logo/HELVi-Connect-icon.png`) before the text, styled as a
  pill button. Same target URL: `https://influencer-catalogue.hellovoice.co.uk/`.

### 2.2 HELVi Connect product section (one shared component, three placements)
Placements:
1. **Home**: directly after The Four Coats section (`film_feature is-home`), before the showreel.
2. **About**: same section, same content. Placement: before the CTA band (builder's call if another spot reads better).
3. **Influencer Campaigns** (`/service/influencer-campaigns/`): **replaces** the black `ig_cat_section`
   ("Creator catalogue … open it with the access code we sent you"), which is out of date.

Content:
- Eyebrow "Our product", HELVi Connect logo (light/dark files in `Server Access/HELVi-Connect-logo/`).
- One-line intro: plan, run and measure influencer campaigns in one place.
- Three modules, one line each: **Select** (find and shortlist vetted creators), **Track** (live campaign results,
  post by post), **Intelligence** (competitor and audience insight). Module marks exist in `Server Access/HELVi_Logos/modules`.
- A looping **animated carousel of real portal screens** (GIF, or a muted looping video if it is much lighter — builder's call).
  Screens are **recorded from the portal's Demo Campaign / dummy data only** — no real client, creator or revenue data.
- Two buttons: **"Request access"** (primary) and **"Sign in"** (secondary). Both go to the portal URL; the portal itself
  shows the request-access page to outsiders and sign-in to staff.

Why two buttons: the portal has been **staff-only since 2026-11-15** (outside emails are locked out and see a
request-access form that creates a lead). The site must not promise outsiders a login or a trial.

### 2.3 Footer (every page)
- Make it **noticeably shorter** (target roughly half the current height; the giant footer wordmark and large paddings are
  the main cost).
- Add a **"Products"** column: HELVi Connect logo + a small "Open HELVi Connect →" button to the portal.
- Keep Contact, Pages, Services, Social and the copyright line.

### 2.4 Influencer portfolio rework (`ig_work_section` on the influencer page)
Today: one flat grid of 86 reels tagged by brand (Alpha Plus 26, "Other campaigns" 19, SVR 13, …), likes/comments per card.

New structure, top to bottom:
1. **Results band** — real totals across all our campaigns, **all brands combined**: views, average engagement,
   creators, posts. No per-brand split.
2. **How a campaign runs** — the existing five-stage strip (Casting → Brief & script → Production → Compliance → Reporting)
   stays; it is the "end to end" proof.
3. **Our creators**, grouped **by creator type** in tabs, **doctors first**: Doctors · Skincare & beauty · Mums & family ·
   Lifestyle (final list follows the data). Each **creator card**: their best reel (existing click-to-play embed),
   **@handle** (kept — posts are public and handles are already shown), and that reel's real numbers (views, engagement).
4. Brand names are **not highlighted**: no brand tags on cards, no per-brand case studies. The "Other campaigns" bucket
   disappears.

Bido will send **updated links to new influencer work**; they are added to `content/influencer.json` and can change which
creators lead each group.

### 2.5 Fixes included
- Remove the "access code" wording (replaced section, 2.2).
- Every link/button into the portal promises access or the product, never a client login for outsiders.

## 3. Non-goals
- No change to the portal itself (catalogue app, staff-only gate, request form).
- No new pages; no Arabic version in this round.
- No case studies per client; no client logos added to the portfolio.

## 4. Anti-goals (failure even if it "works")
- Any real client name tied to numbers, any price/cost, or any real creator/client data visible in the portal GIF.
- Showing the total roster size anywhere (standing rule: never show the total creator count client-facing). The results
  band counts creators **who worked on our campaigns**, not the roster.
- Invented or benchmark numbers presented as measured. If a figure can't be sourced, leave the metric out.
- Edits that the next `build/clone.py` run silently wipes.
- Layout regressions: overlaps or sideways scroll at any width (check at least 375, 768, 1024, 1280, 1440, 1920).

## 5. Constraints
- Site is static; `site/` is committed and served as-is. Generated by `build/clone.py` (+ `influencer_page.py` etc.),
  which transforms the reference Webflow markup; existing styles/motion must be reused, not re-authored.
- Build needs Python with Pillow; not installed on this Mac yet. First step: set up a local env and confirm a clean
  rebuild reproduces live `site/` with no unexpected diff before changing anything.
- Design execution goes through the `impeccable:impeccable` skill (Bido's hard rule).
- Deploy: push `main` to GitHub, then `ssh AWS '/home/ubuntu/hellovoice-website/update.sh'`. Verify on the live site after.
- Server scope lock: only the `hellovoice-website` project is touched.

## 6. Approaches considered
- **A. Add to the build script (chosen by Bido).** Shared section/header/footer in the generator, portfolio rebuilt from
  `content/influencer.json` with new fields. Survives rebuilds; one edit updates all three pages. Cost: one-time Python setup.
- B. Hand-edit `site/` HTML — fastest, but the next build wipes it and three copies drift. Rejected.
- C. Inject the section with JavaScript — one file, but pop-in on load and weaker SEO for the product. Rejected.

## 7. Decided by Bido
- Header: "HELVi Connect" + HELVi Connect icon.
- Product section after The Four Coats on Home, same on About, replacing the black block on Influencer.
- Footer shorter with a Products column (logo + button).
- Portfolio message: "we run full campaigns end to end with real results"; talk in terms of influencers, not brands;
  group by creator type (doctors first); keep handles.
- Build approach A.

### Answers to the builder check (Bido, 2026-11-30)
- **Numbers:** run one small Apify job (~$1, within the current budget) to fetch **public play counts** for every reel on the
  page; likes/comments come from `content/influencer-kpis.csv` refreshed in the same run. The results band = totals of
  **the reels shown on the page only** (not all HELVi Track campaigns). Engagement = (likes + comments) ÷ views, the same
  formula for every card. Reels with no counts still appear but carry no numbers and are left out of the totals.
- **Hero figures** ("1500 films published", "1800 creators", on the influencer page and `/service/`): **keep as is.**
  The results band labels its creator figure clearly as creators *on these campaigns* so the two don't read as a clash.
- **"Trusted by leading multinational brands" logo band:** keep, unchanged.
- **Site request-access form** (`request_access_form()`, `data-kind="Catalogue access"`): **removed** with the black block.
  "Request access" goes to the portal's own request page, so every lead lands in one inbox (Admin › Portal access).
  Any `#request-access` links on the site are repointed to the portal URL.

## 8. Left to the builder (Claude's calls, flagged for Bido's review)
- Exact copy for the product intro and module lines (English, tight).
- Portal carousel: recorded with a staff session (Playwright). Track screens from the Demo Campaign (dummy data);
  Select and Intelligence screens from real pages with **every creator photo and handle blurred**. No portal changes.
  Frame count, GIF vs looping video: builder's call (lighter wins).
- Data: aggregation lives in a build-time JSON (`content/influencer-results.json`); the site makes no live calls.
- Creator-type classification: from the catalogue's creator categories/tags, hand-corrected where needed.
- Bido's new influencer links are added to `content/influencer.json` whenever they arrive (bare URLs are fine: capture
  and classification are part of the same data step). The build does not wait for them.
- Visual details of the button, section and footer, via Impeccable, in the site's existing design language.

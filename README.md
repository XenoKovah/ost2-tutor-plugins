# ost2-tutor-plugins

Standalone [Tutor](https://docs.tutor.edly.io/) plugins for the OpenSecurityTraining2
Open edX deployments — **dev** (`dev.ost2.fyi`), **p** (`p.ost2.fyi`, live prod),
and **beta** (`beta.ost2.fyi`).

These are **single-file Tutor plugins** — mostly Python v1 plugins (each registers its
hooks directly via `tutor.hooks`), plus declarative **YAML patch plugins** (`.yml`).
They are dropped into the Tutor plugins root
(`$(tutor plugins printroot)` = `~/.local/share/tutor-plugins/`) and enabled per box.
Most are **settings-only** — the Open edX settings dir is bind-mounted into the
containers, so applying a change needs only `tutor config save` + a service restart,
**no image rebuild** (the few that change an MFE fork/image are noted below).

> This is distinct from `tutor-contrib-rgg`, which is the pip-installed RGG *plugin
> package* (`tutorrgg/`). This repo holds the loose per-box `ost2_*.py` (and other)
> standalone plugins that were previously untracked.

## Layout

```
common/   plugins byte-identical AND enabled on all three boxes
dev/      dev.ost2.fyi extras + dev-specific variants
p/        p.ost2.fyi   extras + p-specific variants
beta/     beta.ost2.fyi extras + beta-specific variants
host-scripts/  stdlib scripts run from cron on the Tutor HOST — NOT Tutor plugins
               (gamma-backfill/ = the RGG backfill + daily anti-gaming toolkit)
```

> **Never copy `host-scripts/` into the Tutor plugins root** — Tutor imports every `*.py`
> it finds there.

**To (re)provision a box: install `common/*.py` + `<box>/*.py`.** The plugin set for
each box is exactly `common` (12) plus that box's directory. Contents were captured verbatim
from the running boxes (`~/.local/share/tutor-plugins/`) on 2026-07-31; committed files are
md5-identical to what is deployed. **p and beta were re-captured on 2026-10-10**: `common/` +
`p/` and `common/` + `beta/` (33 each) are md5-identical to every plugin-root file
that box has *enabled* in `~/tutor-venv/bin/tutor plugins list`; p then gained
`sitemap_seo` v2 (34). Plugins present but disabled on a box are not captured.

## Enablement matrix

| Plugin | dev | p | beta | Source |
|---|:--:|:--:|:--:|---|
| disable_studio_course_pagination | ● | ● | ● | `common/` |
| ost2_authn_mfe_fork | ● | ● | ● | `dev/`, `p/`, `beta/` (dev=p=beta) — `teak3_2_registration-age-country-help`; needs `tutor images build mfe` |
| ost2_authoring_mfe_fork | ● | ● | ● | per-box — **differs** |
| ost2_disable_survey_report | ● | ● | ● | `common/` |
| ost2_email_ratelimit | ● | ● | ● | `common/` |
| ost2_forum_sort_fix | ● | ● | ● | `common/` |
| ost2_handouts | ● | ● | ● | `common/` |
| ost2_legacy_course_catalog | | | | `common/` — Verawood only (no-op on Teak); see the Verawood section |
| password_policy | ● | ● | ● | `common/` |
| registration_custom_fields | ● | ● | ● | `dev/`, `p/`, `beta/` (dev=p=beta) — country **required** |
| enable_instructor_certificate_management | ● | ● | ● | `common/` |
| ost2_gamification_faq_static | ● | ● | ● | `common/` |
| ost2_lil_stranger_other_hosts | ● | ● | ● | `common/` — needs ost2_lil_stranger + ost2_mfe_media_proxy |
| ost2_course_discovery_sort | ● | ● | ● | per-box — **differs** |
| ost2_discussions_mfe_fork | ● | ● | ● | `dev/`, `p/`, `beta/` (dev=p=beta) — `teak3_3_lil_stranger_empty_image` |
| ost2_forum_profile_links | ● | ● | ● | per-box — host |
| ost2_mfe_media_proxy | ● | ● | ● | per-box — host (dev=p) |
| ost2_courses_hide_completed | ● | ● | ● | `dev/`, `p/`, `beta/` (dev=p=beta) |
| GoogleAnalytics4Plugin | ● | ● | ● | per-box — GA id (never copy between boxes) |
| ost2_student_grade_lookup | ● | ● | ● | `dev/`, `p/`, `beta/` (dev=p=beta) |
| ost2_default_grading_policy | ● | ● | ● | `dev/`, `p/`, `beta/` (dev=p=beta) |
| ost2_communications_mfe_fork | ● | ● | ● | `dev/`, `p/`, `beta/` (dev=p=beta) — needs matching LMS branch |
| ost2_search_unreleased_for_staff | — | — | ● | `beta/` |
| disable_markdown_safemode | ● | ● | ● | `dev/`, `p/`, `beta/` (dev=p=beta) |
| ost2_markdown_xblock_parse_xml | ● | ● | ● | `dev/`, `p/`, `beta/` (dev=p=beta) — needs `tutor images build openedx` |
| ost2_learning_mfe_fork | ● | ● | ● | `dev/`, `p/`, `beta/` — all `teak3_6_unenrolled-public-view` (teak3_5 + signed-in unenrolled learners get the read-only public_view; pairs with edx-platform teak3_23+; copies differ only in header comments; mid-class nudge only active where the flag plugin is, i.e. beta); needs `tutor images build mfe` |
| ost2_timing_feedback_midclass_nudge | — | — | ● | `beta/` only — MFE_CONFIG flag for the mid-class Timing Feedback nudge (TF is mandatory on beta); never on dev/p |
| ost2_learner_dashboard_mfe_fork | ● | ● | ● | `dev/`, `p/`, `beta/` (dev=p=beta) — learner-dashboard fork `teak3_3_ost2-dashboard-customizations` (multi-select unenroll survey + current-grade banners + header labels); needs `tutor images build mfe` and a tutor-indigo without the old learner-dashboard patches |
| ost2_mfe_bookworm_base | ● | ● | ● | `dev/`, `p/`, `beta/` — MFE image on node bookworm (bullseye apt is 404 since EOL); survives `config save`. p=beta 0.2.0 (`OST2_MFE_NPM_TUNING` npm-throttle switch, true on both); dev 0.1.0 |
| ost2_lil_stranger | ● | ● | ● | `dev/`, `p/`, `beta/` (dev=p=beta) |
| ost2_report_inappropriate_content | ● | ● | ● | `dev/`, `p/`, `beta/` (dev=p=beta) |
| ost2_report_missing_accomplishments | ● | ● | ● | `dev/`, `p/`, `beta/` (dev=p=beta) |
| ost2_help_page | ● | ● | ● | `dev/`, `p/`, `beta/` (identical; dark mode follows the site's light/dark toggle) — `/help` page (common problems + "Something else" form emailing xeno@ost2.fyi); sets `MFE_CONFIG["SUPPORT_URL"]` so the MFE header Help link goes there |
| ost2_unstarted_enrollment_guard | ● | ● | — | `dev/`, `p/` (dev=p) |
| ost2_ga4_conversions | ● | ● | — | `dev/`, `p/` (dev=p) — GA4 conversion events for Google Ads; reports to the box's own GA4 property; mode + API secret are per-box config. dev and p only, **never beta** |
| ost2_bulk_email_from | — | ● | ● | per-box — bulk-email From (p `noreply@`, beta `noreply2@`; never copy between boxes) |
| ost2_help_email | ● | ● | ● | `common/` — help and support addresses shown to learners are help@ost2.fyi (senders unchanged) |
| enable_sso | ? | ● | ● | `p/`, `beta/` (p=beta) |
| set_default_enrollment | ? | ● | ○ | `p/` — beta's disabled copy differs and is not captured |
| set_parental_consent_age_limit | ? | ● | ● | `p/`, `beta/` (p=beta) |
| sitemap_seo | — | ● | — | `p/` — v2, host-agnostic; never enable on dev |

● enabled · ○ present but **disabled** · — not installed · ? not verified

"dev=p=beta" above means the per-box copies are byte-identical. They are duplicated rather than
moved to `common/` because `common/` requires byte-identical *and* enabled on all three boxes
verified live, and on 2026-10-10 dev's SSH was unreachable (p and beta were verified; dev is
per the `dev/` capture). Once dev is re-verified, the dev=p=beta rows are candidates for `common/`.

### Per-box differences

- **GoogleAnalytics4Plugin** — GA4 measurement ID differs: p = `G-2J9NKZGFKK`,
  beta = `G-GL3SQZS9CB`, dev = `G-KR83SZ2FGC` (its own property "dev.ost2.fyi - GA4", created
  2026-10-10 so dev traffic stays out of p's reports; before that dev's copy carried p's id and
  stayed disabled). Never copy this file from one box to another.
- **ost2_forum_profile_links**, **ost2_mfe_media_proxy** — differ only by the baked-in MFE
  host (`apps.dev|p|beta.ost2.fyi`). dev's and p's `ost2_mfe_media_proxy.py` are
  byte-identical; beta's differs only in its docstring. **ost2_discussions_mfe_fork** no
  longer bakes a host: dev, p and live beta run the same file (its header still says
  "built on ap.ost2.fyi").
- **ost2_authoring_mfe_fork** — all three boxes pin `teak3_9_add-component-menu` (one
  byte-identical copy, in `common/`).
- **disable_markdown_safemode** — enabled on all three with the same file; beta's old
  disabled 2024 copy has been replaced.
- **p's disabled plugins (not captured)** — p also has `disable_course_discovery.yml`, `enable_instructor_grade_report_generation.yml`,
  `set_PLATFORM_TWITTER_ACCOUNT.yml` and `YTAPI.yml` in its plugins root, all installed but
  **not enabled**. `YTAPI.yml` contains secrets: never commit it.
- **beta's disabled plugins (not captured)** — `YTAPI.yml` (secrets), `custom_certificate.yml`
  (plugin `enable_custom_certs`), `default_advanced_modules.yml`, `disable_course_discovery.yml`,
  `disable_user_tours.py`, `enable_instructor_grade_report_generation.yml`,
  `enable_third_party_auth.py`, `set_PLATFORM_TWITTER_ACCOUNT.yml` and
  `set_default_enrollement.yml` (differs from p's). beta's plugins root also holds macOS `._*`
  AppleDouble files and `registration_custom_fields.py.bak-stale-may23`; Tutor does not list them.
- **ost2_course_discovery_sort** — **dev runs a newer variant** (sorts the `/courses`
  catalog by course start date, then course title `content.display_name` as tie-break);
  p and beta run the older **start-only** variant. Converging p/beta to dev's version is
  purely a content update (re-index not required — Meilisearch re-sorts on
  `sortableAttributes` change).
- **ost2_authn_mfe_fork**, **registration_custom_fields** — dev, p and beta all run the
  newer variants (dev 2026-10-10, p and beta synced the same day): Country/Region is required
  at signup, and the authn fork branch `teak3_2_registration-age-country-help` shows grey help
  text under Age and Country while focused. The copies are now byte-identical (dev=p=beta).
- **ost2_mfe_bookworm_base** — p and beta run 0.2.0, dev runs 0.1.0. 0.2.0 renders the
  npm-throttle `ENV npm_config_maxsockets=4 …` line after the MFE Dockerfile's `FROM` when
  `OST2_MFE_NPM_TUNING` is true (default false), replacing the hand-inserted line that every
  `tutor config save` wiped. p and beta set it true (p since 2026-10-10), which renders
  byte-identically to the old hand-edit, so the cached base layer is reused; dev needs neither.
- **ost2_ga4_conversions** — dev and p only (decided 2026-10-10); never install it on beta.
- **ost2_bulk_email_from** — p sends bulk email From `noreply@ost2.fyi`, beta From
  `noreply2@ost2.fyi` (each box's own `SMTP_USERNAME`; added 2026-10-16). dev doesn't have it
  and still sends From `CONTACT_EMAIL` (info@), which Gmail rewrites to `noreply@`.

## What each plugin does

- **disable_studio_course_pagination** — Studio home lists all courses on one page (pre-Teak behavior).
- **ost2_authn_mfe_fork** — repoint the authn MFE to the XenoKovah fork. All three boxes: `teak3_2_registration-age-country-help` (`teak3_1_password18`'s 18-char password policy plus grey focus-only help text under Age and Country/Region, and a country box that lists every country when clicked even when pre-filled). Changes an MFE image, so it needs an MFE rebuild.
- **ost2_authoring_mfe_fork** — repoint the authoring (Studio) MFE to the XenoKovah fork
  (`teak3_9_add-component-menu` on all three boxes).
- **ost2_disable_survey_report** — disable the LMS Django-admin "Open edX Data Sharing Initiative" banner (`SURVEY_REPORT_ENABLE=False`).
- **ost2_email_ratelimit** — `RateLimitedEmailBackend` to stay under Gmail send throttles.
- **ost2_help_email** — all three boxes (Xeno, 2026-12-27): every help or support address Open edX shows (`CONTACT_EMAIL`, `DEFAULT_FEEDBACK_EMAIL`, `TECH_SUPPORT_EMAIL`, `BUGS_EMAIL`, MFE `INFO_EMAIL` and `PASSWORD_RESET_SUPPORT_LINK`) is help@ost2.fyi. Set in the production-settings patches, after Tutor derives the sender addresses from `CONTACT_EMAIL`, so `DEFAULT_FROM_EMAIL` and the other senders stay info@ and `CONTACT_EMAIL` in config.yml is unchanged. Settings-only — `tutor plugins enable` + `tutor config save` + restart lms, cms and the workers.
- **ost2_bulk_email_from** — set `BULK_EMAIL_DEFAULT_FROM_EMAIL` to the box's SMTP mailbox, so instructor bulk email is From the account that sends it instead of `CONTACT_EMAIL` (info@, which Gmail rewrote anyway because it is not a Send-mail-as alias). Transactional mail (`DEFAULT_FROM_EMAIL`) is unchanged. Settings-only — `tutor plugins enable` + restart lms-worker (and lms/cms).
- **ost2_forum_sort_fix** — force-install the forum fork with the MySQL child-comment sort fix.
- **ost2_handouts** — course handouts fix.
- **ost2_legacy_course_catalog** — Verawood only: drop tutor-mfe's catalog MFE so the legacy `/` and `/courses` pages (and the discovery plugins on them) stay in use.
- **password_policy** — `AUTH_PASSWORD_VALIDATORS` (min length 18, no complexity, max 128) + longer generated passwords so OAuth signups don't 400.
- **registration_custom_fields** — custom registration fields. Age and Country/Region required on all three boxes (country picks the account's country Leaderboard). Settings-only — `tutor config save` + `tutor local restart lms`.
- **enable_instructor_certificate_management** — show the instructor-dashboard **Certificates** tab (`/courses/<id>/instructor#view-certificates`) to course-team **Admins** (`CourseInstructorRole`), not only to global site staff. Sets `FEATURES["ENABLE_CERTIFICATES_INSTRUCTOR_MANAGE"] = True`, because `instructor_dashboard.py` gates that section on `access['admin']`, which is Django's site-wide `request.user.is_staff` despite the name. The certificate endpoints in `instructor/permissions.py` are already `is_staff | HasAccessRule('instructor')`, so this only reveals UI the course Admin was already authorized to use — it does not widen who may call those endpoints. Effect is per-course (only where they hold Admin). Does **not** enable the bulk Generate/Regenerate panel — that is a separate flag, `CERTIFICATES_INSTRUCTOR_GENERATION`, left off.
- **ost2_gamification_faq_static** — serve the Gamification FAQ screenshots at `/GamificationFAQ/<file>` on the LMS, Studio and `apps.*` hosts, so course markdown can use `![](/GamificationFAQ/x.jpg)`. The images are not in the plugin: they live in the LMS media volume, `$(tutor config printroot)/data/openedx-media/GamificationFAQ/`, and Caddy rewrites `/GamificationFAQ/*` to `/media/GamificationFAQ/*` (the `apps.*` host reaches `/media` through `ost2_mfe_media_proxy`). Adding an image is just copying it into that directory. Caddy-only — `tutor config save` + `caddy reload` in the caddy and mfe containers, no restart.
- **ost2_lil_stranger_other_hosts** — reverse-proxy `/lil-stranger*` (served by the LMS via `ost2_lil_stranger`) from the Studio and `apps.*` hosts to the LMS, so relative `/lil-stranger/<img>` URLs render in Studio previews and MFE-rendered content. Caddy-only, like the above.
- **ost2_course_discovery_sort** — sort the `/courses` discovery catalog (oldest start first; +title tie-break on dev).
- **ost2_discussions_mfe_fork** — repoint the discussions MFE to the XenoKovah fork (default Oldest-first sort, etc.).
- **ost2_forum_profile_links** — make forum `/u/<name>` author links resolve to the profile MFE (`PROFILE_MFE_BASE`).
- **ost2_mfe_media_proxy** — proxy LMS content paths (`/media`, `/asset-v1`) from the MFE host to the LMS so Discussions-MFE forum images resolve.
- **ost2_courses_hide_completed** — hide already-completed courses from the `/courses` listing.
- **GoogleAnalytics4Plugin** — inject the GA4 tag id on the LMS + MFEs.
- **ost2_lil_stranger** — public Li'l Stranger "says hello" page at `/lil-stranger/` on the LMS,
  plus the `hello.webp` / `telescope.webp` images every Li'l Stranger image on the site links to
  or uses (images embedded base64). LMS-only — `tutor config save` + `tutor local restart lms`.
- **ost2_report_inappropriate_content** — login-required `/report-user/<username>/` form behind the
  profile MFE's "Report inappropriate content" link; emails the report to `xeno@ost2.fyi` through
  the rate-limited SMTP backend. LMS-only.
- **ost2_report_missing_accomplishments** — login-required `/report-missing-accomplishments/` form
  behind the gamma dashboard's "Report missing or incorrect accomplishments" link; emails it to
  `xeno@ost2.fyi`. LMS-only.
- **ost2_unstarted_enrollment_guard** — a learner actively enrolled in 5+ courses that are all
  still at 0% current grade (no downloadable certificate) is sent to
  `/too-many-unstarted-classes/` instead of enrolling in another; global staff exempt. LMS-only.
- **ost2_ga4_conversions** — server-side GA4 events for Google Ads (Ad Grants) conversion tracking:
  `sign_up` on account creation, `course_enroll` on every enrollment, and `first_enrollment` when it is
  the learner's first-ever enrollment (params `course_id`, `course_number`). Hooks the `REGISTER_USER` and
  `ENROLL_STATUS_CHANGE` signals, so every enroll path counts (About-page button, auto-enroll after
  registering, Learning MFE "Enroll now"). Sent with the GA4 Measurement Protocol using the visitor's own
  `_ga` / `_ga_<stream>` cookies, so GA joins it to the ad-click session; only for the learner's own request,
  after the DB commit. Config: `OST2_GA4_CONV_MODE` (`off` | `validate` | `send`, default `validate` =
  GA's validation server, nothing recorded), `OST2_GA4_CONV_MEASUREMENT_ID` (default: the LMS
  `GOOGLE_ANALYTICS_4_ID`, so each box reports to its own property), `OST2_GA4_CONV_API_SECRET`
  (the box's own stream secret; set on the box only, never commit). LMS-only —
  `tutor config save` + `tutor local restart lms`. For dev and p only; never beta.
- **enable_sso** — turn on third-party auth with the Google and GitHub OAuth2 backends (no
  credentials in this file).
- **set_default_enrollment** — `COURSE_MODE_DEFAULTS` = free
  **Honor** mode (honor certificate), instead of stock audit.
- **sitemap_seo** — LMS-served `/sitemap.xml` and `/robots.txt` (allow all + `Sitemap:` line).
  The sitemap is built from the course catalog (cached 1 hour): `/`, `/courses`, `/tos`, and the
  About page of every started, non-invitation-only course whose About page is public
  (`catalog_visibility` `both` or `about`), with `<lastmod>` from the course overview. Host comes
  from `LMS_ROOT_URL`. Replaces v1, a Caddy patch with a hand-written 30-class list frozen at
  2026-05-23. Never enable on dev (p's data; should not be crawled). LMS-only —
  `tutor config save` + `tutor local restart lms`.
- **set_parental_consent_age_limit** — `PARENTAL_CONSENT_AGE_LIMIT = None` and
  `EMAIL_OPTIN_MINIMUM_AGE = None`, so learners with no year of birth are not forced to a
  private profile or opted out of email.
- **ost2_student_grade_lookup** — staff-only `/admin/student-grade-lookup/` page: look up a learner by username/email/ID and list all enrollments + live grade % + certificate status (incl. certificate-exception flag); sortable columns; linked from the admin index.
- **ost2_communications_mfe_fork** — repoint the communications (bulk email) MFE to the XenoKovah fork, which adds the "Don't send to" → "Students who completed the class." checkbox and a switch under the "Body" heading that turns the rich text editor into a plain textarea. The checkbox requires the edx-platform branch `teak3_12_bulk_email_exclude_completed`, which teaches the LMS the `exclude_completed` target; without it the LMS rejects the send with a 400. The plaintext switch is frontend-only. Changes an MFE image, so it needs an MFE rebuild, not just `tutor config save`.
- **ost2_learner_dashboard_mfe_fork** — repoint the learner-dashboard MFE to the XenoKovah fork branch `teak3_3_ost2-dashboard-customizations` (upstream `release/teak.3` + the multi-select unenroll survey and its tracking-log write, which feeds `host-scripts/ost2_unenroll_report.py`, + the "Current grade: N%" banners and "My Enrolled Courses" / "Discover New Courses" header labels that used to be tutor-indigo build patches). **Pair it with a tutor-indigo that no longer carries those patches** (their guard greps would fail the build); a box that does not pin this fork needs the patches. Changes an MFE image, so it needs an MFE rebuild.
- **ost2_default_grading_policy** — a newly created course comes up with OST2's house
  grading criteria instead of the Open edX stock one, and every new subsection is created
  graded as **Progress Marker**. Assignment types become *Progress Marker* /
  `ProgressMarker` (weight 100, total number 1, 0 droppable) and *Timing Feedback* /
  `TimingFeedback` (weight 0, total number 1, 0 droppable); the Overall Grade Range becomes
  Fail 0-99 / Pass 99-100 (`GRADE_CUTOFFS` `Pass` = 0.99). This is the setup documented in
  the InstructorHowTo class (“Grading”), which until now had to be rebuilt by hand on every
  new class. Works by mutating `xmodule.course_metadata_utils.DEFAULT_GRADING_POLICY` **in
  place** — XBlock keeps that exact object as `CourseFields.grading_policy`'s `Field._default`
  — in `openedx-common-settings`, so the CMS Grading page and LMS grade computation agree.
  The subsection default wraps `contentstore…create_xblock.create_xblock` (the single funnel
  for the legacy outline, the Authoring MFE, and the v0 CMS REST API) and calls the same
  `CourseGradingModel.update_section_grader_type()` the “Grade as” dropdown does. It fires
  only when the course's *own* policy defines a Progress Marker type, and reuses that
  course's spelling of it (older classes use the no-space `ProgressMarker`), so a course
  still on the stock Homework/Lab/Midterm/Final policy is left alone and no subsection can
  get an assignment type its course does not define. Course *import* bypasses
  `create_xblock`: verified on dev that importing an OLX over a freshly created course
  restores the OLX's own `GRADER`/`GRADE_CUTOFFS` and per-subsection `graded`/`format`
  exactly. Caveat — an OLX with **no** `policies/<run>/grading_policy.json` has nothing to
  override with, so it now falls back to this default rather than the upstream one (a normal
  Studio export always writes that file). Settings-only —
  `tutor config save` + `tutor local restart lms cms lms-worker cms-worker`.
- **disable_markdown_safemode** — stop the Markdown component from deleting raw HTML.
  hastexo's markdown-xblock hardcodes markdown2 `safe_mode='replace'`, which replaces every
  run of raw HTML with the literal string `[HTML_REMOVED]`, rewrites link hrefs it does not
  like to `#`, and leaks `<!-- author notes -->` as visible page text. Code fences do **not**
  protect their contents: with safe_mode on, markdown2 defers the `fenced-code-blocks` extra
  to `Stage.LINK_DEFS`, i.e. *after* its HTML-hashing pass (`markdown2.py` `test()`; stages run
  `PREPROCESS → HASH_HTML → LINK_DEFS`), so an HTML sample inside a triple-backtick fence — or in a
  4-space code block — is eaten before the fence is ever recognised. Sets
  `XBLOCK_SETTINGS["markdown"]`. **`safe_mode: False`, not `'escape'`**: of the 163 affected
  blocks on dev only 20 had their HTML inside a fence — 143 used raw HTML *outside* one,
  authored to render, which `escape` would turn into visible tag soup. The `extras` list is
  pinned to markdown_xblock's own 5 `DEFAULT_EXTRAS`; an earlier 2024 revision of this file —
  present on dev and beta but not enabled on either since the Teak cutover — also added header-ids / smarty-pants / strike / target-blank-links / wiki-tables
  / tag-friendly / pyshell, which would have changed the rendering of all 2447 markdown blocks
  on the box (curly quotes, heading ids, every link forced to `target=_blank`). Verified on dev
  by rendering every markdown block before and after: `[HTML_REMOVED]` 164 → 0, 2190 of 2447
  byte-identical, and no block lost content. Settings-only — `tutor config save` +
  `tutor local restart lms cms lms-worker cms-worker`.
- **ost2_markdown_xblock_parse_xml** — stop OLX course import from **silently dropping every
  Markdown component**. markdown-xblock 1.4.0 declares
  `parse_xml(cls, node, runtime, keys, id_generator)`, but XBlock 5.2.0 (Teak) removed the
  `id_generator` argument, so each `<markdown/>` element raises
  `TypeError: MarkdownXBlock.parse_xml() missing 1 required positional argument`.
  `xmodule/vertical_block.py` catches that and only logs "Unable to load child when parsing
  Vertical. Continuing...", so the import reports success while the blocks are discarded —
  observed importing two courses beta → dev, where 10 markdown blocks became 0 and 35 became 0.
  Only XML import is affected (`parse_xml` is not used for rendering, Studio editing or export),
  so it bites on course import, course rerun, and any export/import round trip. Patches the
  installed `html.py` at image-build time with a base64-embedded python script (same
  `echo <b64> | base64 -d | python -` pattern as `ost2_handouts`) to make `id_generator`
  optional and derive the resource path from `url_name`; upstream only used `id_generator` to
  compute `base`, which is always the literal `markdown` directory, so it is behaviour
  preserving. The script is idempotent and **fails the image build loudly** if its anchors ever
  stop matching, rather than silently no-op'ing. Hook is **`openedx-dockerfile`**, *not*
  `openedx-dockerfile-post-python-requirements` — the latter renders before the
  `OPENEDX_EXTRA_PIP_REQUIREMENTS` loop that installs markdown-xblock, so the file would not
  exist yet; `openedx-dockerfile` sits at the end of the `production` stage, after the venv
  `COPY` and while `USER` is `app`, and `development`/`final` both derive `FROM production`.
  Changes the image — needs `tutor images build openedx` + `tutor local start -d`. Belongs
  upstream in hastexo/markdown-xblock; drop this plugin if a release ever supports XBlock 5.
- **ost2_search_unreleased_for_staff** — let course staff search courses that have not started yet. edx-search's `SearchFilterGenerator.filter_dictionary()` hard-codes `{"start_date": DateRange(None, utcnow())}`, and `LmsSearchFilterGenerator` does not override it, so every block of a future-dated course is filtered out of search results — for staff and superusers too. OST2 uses a far-future start (typically 2030-01-01) as the “keep this course unreleased” sentinel, so those courses were silently unsearchable even though they were fully indexed (InstructorHowTo: 123 docs in Meilisearch, 36 matching “video”, `/search/` returned 0). **Reindexing does not fix this and never will.** Points `SEARCH_FILTER_GENERATOR` at a wrapper that delegates to the stock generator and drops *only* the `start_date` bound, and only for staff: with a `course_id`, for anyone holding `has_access(user, 'staff', course_key)` (course staff/instructor or global staff); without one, for global staff only. Learners keep the stock filter, so unreleased text cannot leak via the `/search/` endpoint; any error fails closed. Imports are deferred into method bodies because the settings module loads before `django.setup()`. Settings-only — `tutor config save` + `tutor local restart lms`.

## Deploy (per box)

Copy `common/` + the box's directory into the Tutor plugins root, enable each, then
apply:

```
box=dev                                     # or p , beta
root=$(~/tutor-venv/bin/tutor plugins printroot)
cp common/* "$box"/* "$root"/
for f in common/* "$box"/*; do
  b=$(basename "$f"); ~/tutor-venv/bin/tutor plugins enable "${b%.*}"
done
~/tutor-venv/bin/tutor config save
~/tutor-venv/bin/tutor local restart lms cms
```

On p and beta the file for `set_default_enrollment` is still named `set_default_enrollement.yml`
(the repo uses the plugin name). Remove that old file when you copy `set_default_enrollment.yml`
in, so the plugin is not defined twice.

The `ost2_forum_sort_fix`, `ost2_authn_mfe_fork`, `ost2_authoring_mfe_fork`, and
`ost2_discussions_mfe_fork` plugins pin MFE/forum forks that are baked at image build
— changing those needs the corresponding `tutor images build` (mfe / openedx), not just
a restart. `ost2_markdown_xblock_parse_xml` likewise patches a python package inside the
`openedx` image, so it needs `tutor images build openedx` + `tutor local start -d`.

## Verawood (branch `verawood_1_port_plugins`)

This branch holds the plugins ported to Open edX Verawood (Tutor 22). Do not deploy it on
the Teak boxes: the forum pin and the discovery sort need Verawood's packages. Checked on the
GCP upgrade clone `upg.ost2.fyi` (a copy of dev) on 2026-12-19, in an openedx image built with
these plugins enabled.

Changed for Verawood:
- `ost2_forum_sort_fix` pins the Verawood forum fork (0.4.2.post1 + OST2's three fixes).
- `ost2_course_discovery_sort` now wraps edx-search 5's `MeilisearchEngine.search` and passes
  `sort_by`. The Teak copy of that method dropped edx-search 5's `sort_by`/`is_multivalue`.
  edx-search 5 also resets the index's sortable attributes to its `INDEX_SORTABLES` list, so the
  plugin adds its sort fields there.
- `ost2_courses_hide_completed` adds its exclusion in a wrapper of the same engine method. The
  Teak copy of `course_discovery_search()` made `/search/course_discovery/` return 500 on
  Verawood. A new init task makes `_pk` filterable on the existing index, so no reindex is needed.
- `ost2_forum_profile_links` 1.2.0: the discussions anchor follows Verawood's `AuthorLabel.jsx`
  (the learner-posts link is now wrapped in an OverlayTrigger). The legacy link's profile host comes
  from Tutor config (`MFE_HOST`) at build time, not a hard-coded per-box constant.
- New `common/ost2_legacy_course_catalog.py` drops tutor-mfe's catalog MFE. Without it, `/` and
  `/courses` 301 to `apps.<host>/catalog/` and the two discovery plugins never run.

Checked on upg and working:
- password_policy, ost2_disable_survey_report, ost2_email_ratelimit (lms+cms),
  enable_instructor_certificate_management, enable_sso, set_parental_consent_age_limit,
  YTAPI_Plugin, registration_custom_fields (Age required in the registration form),
  disable_markdown_safemode, ost2_markdown_xblock_parse_xml (patched at build),
  ost2_default_grading_policy (cms), ost2_handouts (course app registered; build-time gates applied)
- Routes: ost2_help_page, ost2_lil_stranger (+ `_other_hosts` on studio and apps),
  ost2_report_inappropriate_content, ost2_report_missing_accomplishments,
  ost2_unstarted_enrollment_guard, ost2_student_grade_lookup, ost2_gamification_faq_static,
  ost2_mfe_media_proxy (`/media` on the apps host)
- ost2_course_discovery_sort and ost2_courses_hide_completed, after the changes above
- The legacy-template half of ost2_forum_profile_links
- ost2_forum_sort_fix: the image installs the fork commit; Learners list and reply order checked in the LMS shell

Not yet checked:
- beta's ost2_timing_feedback_midclass_nudge.
- p/beta-only plugin not on dev: ost2_search_unreleased_for_staff.

Obsolete on Verawood:
- disable_studio_course_pagination: Verawood's authoring MFE no longer reads
  `ENABLE_HOME_PAGE_COURSE_API_V2` (upstream removed the flag and the unpaginated v1 call). The
  authoring fork's `verawood_1_port_teak3_stack` now requests every course in one page instead, so
  the plugin does nothing there. Disable it at the cutover.

Checked 2026-12-21 (MFE forks): all six MFE-fork plugins (authn, authoring, communications,
discussions, learner_dashboard, learning) point at `verawood_1_port_teak3_stack`, and the mfe image
built with them on upg (build_v12, 900 s). The served bundles carry OST2's strings (dashboard
"Current grade… View Progress page", authn 18-character passwords, communications "Don't send to",
discussions "Oldest first").

Not a plugin, but needed at the cutover: Verawood turns notifications (the header bell, and
notification email) ON unless the waffle flags `notifications.disable_notifications` and
`notifications.disable_email_notifications` are on. Teak's were opt-in, so p has none. Set both
for everyone (`./manage.py lms waffle_flag <flag> --everyone --create`); done on upg 2026-12-21.

Checked 2026-12-20 (p-only plugins):
- ost2_bulk_email_from (p copy) and set_default_enrollment are enabled on upg: Tutor 22 still
  renders the `lms-env` patch, and Verawood still reads `COURSE_MODE_DEFAULTS` and
  `BULK_EMAIL_DEFAULT_FROM_EMAIL`.
- sitemap_seo works but stays OFF on upg (like dev: a copy of p's data must not invite
  crawlers). Its builder, run in upg's LMS shell, listed 46 URLs including 43 course About pages.
- GoogleAnalytics4Plugin and ost2_ga4_conversions stay OFF on upg so its traffic doesn't reach
  p's GA4 property; enable them at cutover. Verawood's LMS templates and MFE bundles still read
  `GOOGLE_ANALYTICS_4_ID`, and the `REGISTER_USER` and `ENROLL_STATUS_CHANGE` signals the
  conversions plugin hooks are still sent.
- ost2_mfe_bookworm_base is obsolete: Verawood's MFE image already builds on
  `node:24-bookworm-slim`. p's `OST2_MFE_NPM_TUNING` throttle isn't needed on upg.
- Flows that need a logged-in browser, like submitting the report forms.

### beta's Verawood set (branch `verawood_2_beta_plugins`)

The `beta/` copies on this branch are the ones beta runs on Verawood. They were rehearsed on the
GCP copy of beta (2026-12-24):
- The five MFE-fork plugins (authn, communications, discussions, learner_dashboard, learning) pin
  `verawood_1_port_teak3_stack`, as on dev. The learning port carries the mid-class Timing
  Feedback nudge, which `ost2_timing_feedback_midclass_nudge` switches on for beta only.
- `ost2_forum_profile_links` is dev's 1.2.0, which reads the profile host from `MFE_HOST`.
- Enabled on beta: its Teak set minus `ost2_mfe_bookworm_base`, plus
  `common/ost2_legacy_course_catalog.py`. `ost2_unstarted_enrollment_guard` and
  `set_default_enrollment` stay dev/p-only.
- `ost2_search_unreleased_for_staff` still works: edx-search 5 keeps the
  `SearchFilterGenerator` interface (`field_dictionary`, `filter_dictionary`,
  `exclude_dictionary`, loaded through `SEARCH_FILTER_GENERATOR`).
- beta's Teak `OPENEDX_EXTRA_PIP_REQUIREMENTS` pinned DoneXBlock from git. Verawood bundles
  `done-xblock` 3.0.0 in edx-platform, so the Verawood list drops that pin (55 of beta's
  courses use the block).

## Host scripts (`host-scripts/`)

### ost2_unenroll_report.py — weekly unenrollment-reasons email

Emails the learner-dashboard "Why are you unenrolling?" survey answers collected since the
last report (Sundays 08:00 UTC, to `xeno@ost2.fyi`). Needs the learner-dashboard MFE branch
`teak3_2_unenroll-survey-multiselect`, which POSTs each submitted survey to the LMS `/event`
endpoint so it lands in `tracking.log` as an `unenrollment_reason.selected` record. (Before
that MFE is deployed nothing records these answers — the stock Segment tracker is a no-op
because `SEGMENT_KEY` is empty.) Python 3 standard library only; reads SMTP settings
(`SMTP_*`, `CONTACT_EMAIL`) from `~/tutor-venv/bin/tutor config printvalue`, so it sends
through the same Gmail relay as the LMS. Each response line shows the learner's username (no
email, user id or IP); BY COURSE lists the reasons given under each course. It sends even when
the week was empty, so silence means the job is broken.

The last section, BY COURSE (ALL TIME), is the same breakdown over every answer ever logged.
Running totals are kept in `~/.local/share/ost2-unenroll-report/all_time.json` and each run adds
only the period since the file's `through` time. The first run with no file seeds it from every
`tracking.log` on disk (a one-off full scan); `--rebuild-all-time` discards the file and re-seeds.

Window = end of the last successful report (`~/.local/share/ost2-unenroll-report/last_report_end`)
→ now, so a missed week is caught up rather than lost; the first run covers 7 days. On a
failure the marker is not advanced and `last_failure` is written next to it.

Install on a box (then check the dry run before trusting the cron line):

```
mkdir -p ~/ost2-host-scripts ~/.local/share/ost2-unenroll-report
cp host-scripts/ost2_unenroll_report.py ~/ost2-host-scripts/
python3 ~/ost2-host-scripts/ost2_unenroll_report.py --to xeno@ost2.fyi --dry-run
( crontab -l 2>/dev/null; echo '0 8 * * 0 /usr/bin/python3 /home/ubuntu/ost2-host-scripts/ost2_unenroll_report.py --to xeno@ost2.fyi >> /home/ubuntu/.local/share/ost2-unenroll-report/report.log 2>&1' ) | crontab -
```

Cron uses the box clock (UTC on dev). Send one now with the real SMTP path:
`python3 ~/ost2-host-scripts/ost2_unenroll_report.py --to xeno@ost2.fyi --since 2026-01-01`
(an explicit `--since` replays history and never moves the weekly marker). Tests:
`cd host-scripts && python3 -m unittest -v test_ost2_unenroll_report`.

Caveat: `tracking.log` is deliberately never rotated (see the `openedx-tutor` logrotate
file), so on p it is tens of GB; the script pre-filters with `grep -F` so a run is a linear
scan, not a parse. Per-box: install it separately on p and beta when those get the MFE.

### ost2_completion_nudge.py — nudge learners stuck just short of finishing

Daily cron job that emails the "Li'l Stranger nudge" (the platform logo in the same light-gray header
band as normal course emails, linked to the box's home page; the mascot image; links to the class, to its
Progress page, and to the box's own `/gamma_dashboard/dashboard/` (Accomplishments) and
`/gamma_dashboard/leaderboard/` (Leaderboard) pages, built from `LMS_HOST`/`MFE_HOST` so p's email
points at p; then a course-email footer with a one-click per-class unsubscribe) to learners whose current grade is above 90% but who have not passed and have
not touched the class for more than 14 days. "% done" is the persisted course grade, the same number
the learner dashboard shows as "Current grade" (`grades_persistentcoursegrade.percent_grade`);
activity is the newest `courseware_studentmodule.modified` for that learner and course. Skipped:
inactive/staff accounts, inactive enrollments, courses that have not started, have ended or are
hidden, learners who hold a certificate or allowlist entry, opted out of that course's email, or
are on its course team, and learners who passed, got a certificate or were recently active in
another run of the same-named class. Python 3 standard library only; learners are selected on the
host with `docker exec <mysql container> mysql` (SELECT only, session READ ONLY).

**How it sends: through the same route as every other system email.** The host script renders the
messages and hands them to a small delivery agent that it runs inside the LMS container
(`docker exec -i tutor_local-lms-1 ./manage.py lms shell`, source on stdin, nothing installed). The
agent sends with Django's configured `EMAIL_BACKEND`, which on OST2 boxes is the
`ost2_email_ratelimit` plugin's `RateLimitedEmailBackend`: one Redis budget shared by ALL server mail
(password resets, forum notifications, instructor bulk email, these nudges) with messages at least 2 s
apart (30/min) and a hard daily cap (1,800 of Gmail's ~2,000/day for the one Workspace account all mail
is relayed through). On top of that the agent yields (stops once the whole server has sent 50% of the
daily cap today, `--yield-above`), keeps 2 s between its own messages (`--delay`), backs off and
retries when the limiter has no slot free (5/15/45/90 s) or Gmail answers 421/4xx (60 s, 5 min,
15 min), and ends the run on the daily cap or a Gmail quota reply. Those early stops are normal (exit 0,
nothing is dropped or double-sent, the next run resumes); credentials/network/route problems write
`last_failure` and exit 1. It refuses to send if the box's route is a real SMTP backend WITHOUT the
limiter, or if the limiter's Redis is unreachable (fail-open would send unpaced). The footer's
unsubscribe link is built by `bulk_email.api.get_unsubscribed_link` and opens the platform's
confirm page (no login; GET changes nothing, the Confirm button writes the `bulk_email_optout` row the
selection already honours). Course-email opt-out is PER CLASS in Open edX, there is no global one: the
only other place is the "Email settings" item in the menu on each class card of the learner dashboard,
which is why the stock footer's "update your course email settings here" (a link to `/dashboard`) is
left out. The host script no longer reads any SMTP setting.

Nothing is sent unless asked: no flag = dry run (counts, who would be nudged by learner id, a pre-flight
of the mail route with today's server-wide usage and an unsubscribe-link check, a preview of the first
email); `--only-to ADDR` = test (the real email for the top candidate, delivered to ADDR only, subject
tagged `[TEST]`, ledger untouched; its unsubscribe link belongs to the account owning ADDR or to
`--unsub-as USERNAME`, never to the learner whose data was used); `--send` = live. A learner is nudged
about a class at most once ever and at most once every 7 days overall
(`~/.local/share/ost2-completion-nudge/sent.jsonl`, ids only, so missed days and reruns are harmless).
One run sends at most 100 emails, closest-to-done and most-recently-active first, so a backlog drains
over several days; `--max-inactive-days 365` leaves out learners who vanished years ago. The mascot
and the header logo must both be reachable before anything is sent.

**dev never delivers mail:** the dev-only plugin `ost2_dev_mail_to_files` points the LMS at the file
backend so a copy of p's learners can never be emailed from dev. There the dry run says "NOTHING IS
DELIVERED from here", and `--send`/`--only-to` write files and leave the ledger alone. To really
deliver one test from dev, force the limiter backend in a test run (refused with `--send`):

```
python3 ~/ost2-host-scripts/ost2_completion_nudge.py --only-to xeno@ost2.fyi --unsub-as Xeno --mail-backend openedx.core.lib.ost2_ratelimit_email_backend.RateLimitedEmailBackend
```

The header logo is the one course emails use, `https://<LMS_HOST>/theming/asset/images/logo.png` (it
redirects to the theme's hashed static file; `--logo-url` overrides it). The mascot is the transparent
PNG `host-scripts/assets/lil-stranger/hello.png` (made from
`/lil-stranger/hello.webp` by `assets/make_lil_stranger_png.py`; 600 px wide, displayed at 300 px). It
is served from the LMS media volume at `https://<LMS_HOST>/media/lil-stranger/hello.png`, so it needs a
file copy on each box and no restart.

This script, the PNG and the cron line are NOT carried to another box by the OST2-sync-with-dev skill
(it syncs images, pins and enabled Tutor plugins only), so each box needs the install below. On p the
dry run must report `RateLimitedEmailBackend` as the mail route before the cron line is added.

Install on a box, check the dry run, send one test, then add the cron line:

```
mkdir -p ~/ost2-host-scripts ~/.local/share/ost2-completion-nudge ~/.local/share/tutor/data/openedx-media/lil-stranger
cp host-scripts/ost2_completion_nudge.py ~/ost2-host-scripts/
cp host-scripts/assets/lil-stranger/hello.png ~/.local/share/tutor/data/openedx-media/lil-stranger/
python3 ~/ost2-host-scripts/ost2_completion_nudge.py
python3 ~/ost2-host-scripts/ost2_completion_nudge.py --only-to xeno@ost2.fyi --unsub-as Xeno
( crontab -l 2>/dev/null; echo '17 15 * * * /usr/bin/python3 /home/ubuntu/ost2-host-scripts/ost2_completion_nudge.py --send >> /home/ubuntu/.local/share/ost2-completion-nudge/nudge.log 2>&1' ) | crontab -
```

Do not put the `--send` cron on dev (it would only write files, and dev holds p's learners' real
addresses). Tests: `cd host-scripts && python3 -m unittest -v test_ost2_completion_nudge`.

### ost2_bounce_delete.py — delete accounts whose activation email bounced

Daily job (Xeno 2026-10-26). It reads the sending mailbox (`SMTP_USERNAME`, noreply@ost2.fyi)
read-only over IMAP with the LMS's own App Password. When the sign-up email "Action Required:
Activate your OpenSecurityTraining2 account" came back as Gmail's "Address not found", it fully
deletes that never-activated account: LMS, gamma and the Mongo forum store, using the same recipe
as the manual 2026-10-16/-25 deletions.

**Forged bounces are ignored.** A notice only counts when all of these hold:
- Gmail's own top `Authentication-Results` shows `dkim=pass` for googlemail.com and `dmarc=pass`
  for header.from=googlemail.com.
- The From is exactly `mailer-daemon@googlemail.com` and the Return-Path is null.
- The delivery-status report is a 5.x.x failure for one recipient, matching Google's "Address not
  found" text.
- The returned Message-ID, subject, sender and recipient match a message in Sent Mail.

**Accounts it holds instead of deleting** (it lists them in the email):
- several accounts on one address;
- an active or staff account;
- a certificate, completions, a role, an SSO link or forum posts.

It also checks that the activation key in the Sent Mail copy's `/activate/<key>` link is this
account's own key. Dev sends from the same mailbox, so this keeps a dev bounce from deleting a p
account.

**7-day grace period:** an account is only deleted once it is more than 7 days old and has had
no sign-in or courseware activity for 7 days. Registration signs the account in, so the person
may still be in that first session. Until then it WAITS and is re-checked every run (pending
notices are kept in `processed.json`). While it waits, or when it is held, the job sets the LMS
user preference `ost2_activation_bounce` to `{"address", "bounced_at", "delete_after"}`. The
platform can use it to tell the learner (`delete_after` is null when held). The job removes the
preference once the account's email has been changed away from the bounced address.

**Backups and undo:** every row is saved under `~/.local/share/ost2-bounce-delete/runs/<time>/`
(0600) before the deletes run. `restore <run dir>` dry-runs the undo and `restore <run dir> --apply`
does it.

**Review mode:** `run --review` never deletes. Accounts that are due go in the email as "DUE FOR
DELETION" (every run, until they are deleted or fixed), and their bounce flags are set with today as
`delete_after`. p's cron runs with `--review` until the first deletions have been checked by hand;
a run without `--review` then deletes what is due.

**Safety limits:**
- More than `--max-deletes` (10) in one run deletes nothing and sends an alert.
- A partial failure writes `STOP`, and nothing more is deleted until a human removes it.

The email goes out only when something was deleted, held, due (review mode) or looked forged. The full rules are in
the module docstring.

Install on a box (p only: dev's and beta's mailboxes are not this one):

```
mkdir -p ~/ost2-host-scripts ~/.local/share/ost2-bounce-delete && chmod 700 ~/.local/share/ost2-bounce-delete
cp host-scripts/ost2_bounce_delete.py ~/ost2-host-scripts/
python3 ~/ost2-host-scripts/ost2_bounce_delete.py run --to xeno@ost2.fyi --dry-run
python3 ~/ost2-host-scripts/ost2_bounce_delete.py run --to xeno@ost2.fyi --test-apply
python3 ~/ost2-host-scripts/ost2_bounce_delete.py run --to xeno@ost2.fyi --review --lookback-days 30
( crontab -l 2>/dev/null; echo '30 6 * * * /usr/bin/python3 /home/ubuntu/ost2-host-scripts/ost2_bounce_delete.py run --to xeno@ost2.fyi --review >> /home/ubuntu/.local/share/ost2-bounce-delete/cron.log 2>&1' ) | crontab -
```

The `--lookback-days 30` run picks up bounces from before the install; it keeps them as waiting, so
later 7-day runs still see them. Drop `--review` from the cron line to let it delete on its own.

`--test-apply` runs the LMS and gamma deletes in transactions that are rolled back. The LMS one also
round-trips its backup. Gamma's delete handlers still drop the user from the Redis leaderboard until
the next rebuild. Tests: `cd host-scripts && python3 -m unittest -v test_ost2_bounce_delete`.

### gamma-backfill/ — RGG badge backfills + the daily anti-gaming run

The toolkit behind the 2026-10-02 RGG backfill on p (BACKFILLS.md §0-§8) and the daily
flag-only anti-gaming report. On a box it lives flat in `~/gamma-backfill/`, i.e. the contents
of `gamma-backfill/scripts/`. `scripts/` was captured from **p's `~/gamma-backfill/` on
2026-10-16**: its 44 `*.py`/`*.sh`/`*.sql` files are md5-identical to p's, except that
`cc_regrade.py` is newer here (it adds the `ALLOWLIST_GOLD_FROM` cutover, Veronica's
2026-10-05 decision). `scripts/dev-only/` (mirror-reset and validation helpers) and `tests/` come
from the local working copy and are not on p.

The only scheduled job is the anti-gaming report (p crontab, 05:00 UTC daily). Everything else
is one-off and run by hand, each script dry-running unless told to apply:

```
0 5 * * * CONFIRM_HOST=p.ost2.fyi MAIL_TO=xeno@ost2.fyi bash /home/ubuntu/gamma-backfill/anti_gaming_daily.sh >> /home/ubuntu/anti-gaming/cron.log 2>&1
```

Install: `mkdir -p ~/gamma-backfill ~/anti-gaming && cp host-scripts/gamma-backfill/scripts/*.{py,sh,sql} ~/gamma-backfill/`.
The scripts read MySQL and gamma credentials from `~/tutor-venv/bin/tutor config printvalue` at
run time; nothing secret is stored in them. **Not in git, on purpose:** the per-learner inputs
and outputs (`manual/*.txt|tsv` username lists, `exports/`, `backups/`, logs). They name real
learners and this repository is public. Tests: `cd host-scripts/gamma-backfill && pytest -q tests/*.py`
(`tests/gamma_dropins/` run inside a gamma checkout instead; see each file's docstring).

## Implementation notes

- Tutor **Jinja-renders** `ENV_PATCHES` strings, so any Python injected as a patch
  string must avoid `{{`, `{%`, `{#` (empty `{}` and lone `}}` are fine). Prefer
  `%`-formatting over f-strings and inline `style=` attributes over CSS blocks.
- The rendered `.../settings/lms/production.py` is bind-mounted **read-only**;
  syntax-check it with the built-in `compile(open(p).read(), p, 'exec')` (not
  `py_compile`, which tries to write a `.pyc`).

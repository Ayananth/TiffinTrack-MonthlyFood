# AGENTS.md — TiffinTrack

Guidance for AI agents continuing work on this project.

## What this project is

**TiffinTrack** is a Django + simple HTML templates reimplementation of a monthly mess / tiffin subscription product.

Users browse kitchens that sell **monthly food subscriptions** (breakfast / lunch / dinner), similar to a neighbourhood mess canteen:

- One item from a fixed rotation is delivered each day (subscriber does not pick the daily dish).
- Plans can be single meals or combos (any mix of breakfast, lunch, dinner).
- Subscribers can cancel/skip meals; refunds go to a **wallet** only if cancelled before the kitchen’s cut-off.
- Kitchens may offer **dine-in**, **home delivery**, and/or **restaurant pickup**.

Brand name is always **TiffinTrack** (no space).

## Stack

- Python 3 + **Django 5.2**
- Server-rendered **Django templates** + **Bootstrap 5.3** (CDN)
- Custom CSS in `static/css/app.css` (CSS variables, Fraunces + Figtree fonts)
- SQLite for local Django defaults (`db.sqlite3` is gitignored)
- **No REST API**, no React, no auth/models yet for domain data

Git repo root: this folder (`tiffintrack/`). Parent folder `../README.md` is a short project note only.

## Current implementation stage

UI-first with **dummy data** in templates and a few helpers in `core/views.py`.

- `core/models.py` is empty — do not assume DB-backed kitchens, subscriptions, or wallet.
- Profile “actions” (cancel meal, cancel day, subscribe) are **client-side / confirm dialogs only**; they do not persist.
- Prefer extending the dummy template approach unless the user asks for real models/auth.

There may be a local git stash: `WIP: hero delivery illustration` (homepage hero image work). Check `git stash list` before discarding or popping.

## Run locally

```bash
cd tiffintrack   # this directory
python3 manage.py runserver
```

App: http://127.0.0.1:8000/

## Project layout

```
manage.py
requirements.txt
tiffintrack/          # Django project package (settings, root urls)
core/                 # Main app (views, urls; models unused)
templates/
  base.html           # Nav, Bootstrap, fonts, {% block scripts %}
  core/
    home.html
    restaurant_detail.html
    profile_base.html # Profile shell + sidebar
    profile.html      # Dashboard
    profile_*.html    # Profile subpages
static/css/app.css
```

## Routes

| Path | Name | Purpose |
|------|------|---------|
| `/` | `home` | Browse kitchens (dummy cards) |
| `/kitchens/<slug>/` | `restaurant_detail` | Kitchen detail (dummy; all cards link to `ammas-kitchen`) |
| `/profile/` | `profile` | Dashboard (today’s deliveries, overview) |
| `/profile/schedule/` | `profile_schedule` | Future days: cancel meal or whole day |
| `/profile/info/` | `profile_info` | Account info |
| `/profile/wallet/` | `profile_wallet` | Wallet + transaction ledger |
| `/profile/subscriptions/` | `profile_subscriptions` | Manage plans (dummy buttons) |
| `/profile/skips/` | `profile_skips` | Skip / cancel history |
| `/profile/preferences/` | `profile_preferences` | Preferences (display-only) |

Root URLconf: `tiffintrack/urls.py` → includes `core.urls`.

## Domain rules already encoded (dummy)

Shared meal definitions and time logic live in `core/views.py` (`ACTIVE_MEALS`, IST `Asia/Kolkata`).

### Meal cut-offs & sample refunds (Amma's Kitchen)

| Meal | Delivery window | Cancel cut-off for refund | Sample refund |
|------|-----------------|---------------------------|---------------|
| Breakfast | 7:30–9:00 AM | Previous night 9:00 PM | ₹40 |
| Lunch | 12:00–1:30 PM | Same day 9:00 AM | ₹60 |
| Dinner | 7:00–8:30 PM | Same day 3:00 PM | ₹55 |

- After cut-off but before delivery end: cancel allowed, **no refund**.
- After delivery end: show **Delivered** (today’s dashboard only).
- Refund amounts are kitchen-set (not always “full day price”).

### Menu frequency labels (kitchen detail)

Each menu item uses exactly one of:

1. **Several times a week**
2. **Up to N / week**
3. **Up to N / month**

### Plan pricing (dummy on kitchen detail)

Single meals + combos (Breakfast+Lunch, Breakfast+Dinner, Lunch+Dinner, all three). Subscribe panel uses checkboxes; JS maps combos to discounted totals.

### Dummy subscriber (profile)

- Name: Priya Sharma  
- Two active plans at Amma's Kitchen: Lunch+Dinner delivery, Breakfast pickup  
- Wallet balance shown once in profile header chip (₹320)

## UI / design conventions

- Extend `templates/base.html`; profile pages extend `core/profile_base.html`.
- Reuse classes: `tt-panel`, `tt-info-grid`, `tt-table`, `tt-service-badge`, `tt-upcoming-card`, `tt-subscribe-btn`, etc. in `static/css/app.css`.
- Accent color: `#e23744` (not the unused orange logo palette unless the user asks).
- Keep pages responsive (Bootstrap grid + existing media queries).
- Profile sidebar: horizontal scroll on mobile, sticky column on desktop.
- Do not reintroduce duplicate wallet balances on the dashboard.
- Today’s meals → dashboard; future cancellations → **Schedule** page (not mixed).

## Conventions when adding features

1. Match existing dummy-template style unless asked for models/auth.
2. Keep business times in IST helpers in `views.py` when logic is shared.
3. Wire new profile pages through `profile_base` sidebar + `profile_section` active state.
4. Prefer small, focused commits when the user asks to commit.
5. Do not commit secrets; `db.sqlite3` stays ignored.

## Likely next steps (if user asks)

- Real Django models: Kitchen, MenuItem, Plan, Subscription, WalletTransaction, Skip
- Auth (signup/login) and tie profile to `request.user`
- Persist cancels/skips and wallet credits
- Per-kitchen detail pages (not only `ammas-kitchen`)
- Make subscribe / pause / renew buttons real

## Quick mental model

```text
Browse kitchens → Kitchen detail (menus, prices, rules, reviews)
                → Subscribe (dummy)
Profile dashboard → Today's deliveries (cancel / refund rules)
Schedule          → Tomorrow+7 days (cancel meal or whole day)
Wallet / Skips    → History views (dummy ledgers)
```

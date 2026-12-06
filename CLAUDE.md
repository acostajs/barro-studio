# Barro Studio

Demo online store for a handmade ceramics studio, built with Django. It is a portfolio project, not a real shop: payments run in Stripe test mode only.

## Stack

- Python 3.13, Django 6.1, server-rendered Django templates (HTMX is planned for partial updates; no SPA framework)
- PostgreSQL in production via `DATABASE_URL`, SQLite locally
- Stripe Checkout + webhooks, Cloudinary for media, WhiteNoise for static files
- Translations: English, French, Spanish (`locale/`)
- Tooling: `uv`, Ruff, djLint, pytest, Playwright, Locust, Lefthook, GitHub Actions

## Commands

```bash
uv sync                                   # install deps (dev group included)
uv run manage.py migrate
uv run manage.py runserver                # http://127.0.0.1:8000
uv run pytest                             # unit, integration, API and e2e (smoke excluded)
uv run pytest tests/unit tests/integration tests/api   # fast loop, no browser
uv run pytest tests/smoke                 # smoke tests (needs Playwright browsers)
uv run ruff format && uv run ruff check   # format + lint Python
uv run djlint . --check                   # lint templates
uv run manage.py makemessages -l fr -l es # after changing user-facing strings
uv export --no-dev -o /tmp/req.txt && uvx pip-audit -r /tmp/req.txt --disable-pip  # dependency audit
```

Settings: `manage.py` uses `main.settings.development`; `wsgi.py` uses `main.settings.production`.

## Layout

| Path | What it holds |
| --- | --- |
| `main/` | Project settings (`settings/base.py`, `development.py`, `production.py`), root URLs, shared mixins |
| `shop/` | Collections, products, home page, products JSON API |
| `cart/` | Cart, checkout, orders, Stripe session + webhook |
| `account/` | Custom user model (`account.Account`), auth, addresses, wishlist |
| `contact/` | Contact form |
| `templates/`, `static/` | Site-wide templates, partials, CSS, icons, images |
| `tests/` | `unit/`, `integration/`, `api/`, `e2e/` (Page Object Model in `e2e/pages/`), `smoke/`, `performance/` |
| `docs/` | Project docs |

## Rules

- **No secrets in code or tests.** Read keys and tokens from settings, which read them from env vars. Never read, print or commit `.env`. Add new variables to `.env.example` with a placeholder.
- **Stripe test mode only.** Never add code paths that accept a live key.
- **Test first for bugs.** Write a failing test that reproduces the bug, then fix it.
- **Every change ships with tests** at the lowest level that covers it (unit before integration before e2e). Do not lower coverage, and never skip, xfail or delete a test to make CI pass.
- **Django conventions.** Use the ORM (no raw SQL), `get_object_or_404`, `@login_required` / `@require_POST` on views that need them, and `transaction.atomic` for multi-row writes such as orders and stock.
- **Ownership checks.** Any view that loads a user's object (order, cart, wishlist, address) must filter by `request.user`.
- **i18n.** Wrap user-facing strings in `gettext` / `gettext_lazy` in Python and `{% translate %}` in templates.
- **Type hints** on new or changed functions; short docstrings that say what, not how.
- **Templates** stay server-rendered. Prefer small partials in `templates/partials/` or `<app>/templates/<app>/partials/` that HTMX can swap.
- **Dependencies** are managed with `uv add` / `uv add --dev`; keep `uv.lock` committed. Do not add a package for something Django already does.
- **Small PRs.** One concern per branch and PR. Never push to `main` directly.
- **No dead code.** Remove unused functions, imports, templates and CSS in the same PR that makes them unused.

## Definition of done

1. `uv run ruff format --check`, `uv run ruff check` and `uv run djlint . --check` pass.
2. `uv run pytest` passes with no new warnings from your change.
3. New or changed behavior has tests; bug fixes have a regression test.
4. Translations updated if user-facing strings changed.
5. README or `docs/` updated if setup, commands or behavior changed.

## Subagents

Project subagents live in `.claude/agents/`:

- `reviewer`: reviews a diff for bugs, security and the rules above. Run it before opening a PR.
- `test-writer`: writes pytest and Playwright tests that follow the existing structure.
- `django-dev`: implements views, models, forms, templates and HTMX partials.

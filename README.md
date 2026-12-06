# Barro Studio [![Coverage Status](https://coveralls.io/repos/github/acostajs/barro-studio/badge.svg)](https://coveralls.io/github/acostajs/barro-studio)

A full stack **Django** online store for a handmade ceramics studio. *Barro* is Spanish for clay.

Customers can browse the catalog, create an account, manage a cart and pay with **Stripe Checkout**. Store owners manage products and orders from the Django admin. The app is server-rendered with Django templates and backed by PostgreSQL in production.

Every feature ships with tests: unit, integration, API, end-to-end with Playwright, smoke and Locust load tests, all running in CI.

🌐 Project page: [acostajs.github.io/pages/barro-studio.html](https://acostajs.github.io/pages/barro-studio.html)

---

# Features

* Product catalog organized in collections, with product detail pages
* Customer registration, login and profile with order history
* Session-based shopping cart
* Stripe Checkout payments, with webhooks to confirm orders
* Contact form
* English, French and Spanish translations
* Django admin for products and orders

---

# Roadmap

* Add **HTMX** for cart and catalog interactions without full page reloads
* Rename the app inside the code from "Ceramic shop" to **Barro Studio**
* Deploy a live demo

---

# Tech Stack

### Backend

* Django 6.1
* Python 3.13+

### Frontend

* Django Templates
* HTML
* CSS

### Database

* PostgreSQL (Production)
* SQLite (Development)

### Payments

* Stripe Checkout
* Stripe Webhooks

### Development Tools

* pytest
* Ruff
* GitHub Actions
* Lefthook
* Astral uv

---

# Project Structure

The application is organized into Django apps by feature, with a dedicated testing folder.

```
tests/
    api/
    docs/
    e2e/
        pages/
    integration/
    performance/
    smoke/
    unit/
    conftest.py

main/
shop/
cart/
account/
contact/
```

The **tests/** folder contains different types of automated tests:

* **Unit tests** for models, forms, and views
* **Integration tests** for application workflows and Stripe webhooks
* **API tests** for backend endpoints
* **End-to-end browser tests** using the Page Object Model
* **Smoke tests** to quickly verify the application works
* **Performance tests** using Locust

---

# AI-Assisted Development

The repository is set up for AI coding agents with clear rules and guardrails:

* [`CLAUDE.md`](CLAUDE.md): stack, commands, coding rules and definition of done ([`AGENTS.md`](AGENTS.md) points other tools to it)
* [`.claude/agents/`](.claude/agents): subagents for code review, test writing and Django development
* [`.claude/settings.json`](.claude/settings.json): permissions plus hooks that format edited files, block commits that fail Ruff, and block pushes to `main`, force pushes and reading `.env`

---

# Getting Started

## Requirements

* Python 3.13+
* Astral uv
* Stripe test account

## Install

```bash
git clone https://github.com/acostajs/barro-studio.git
cd barro-studio

uv venv
source .venv/bin/activate
uv sync
```

---

## Environment Variables

Copy `.env.example` to `.env` and fill in your values. The main ones:

```env
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True

STRIPE_PUBLISHABLE_KEY=pk_test_...
STRIPE_SECRET_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...

# Bearer token for /shop/api/products/ (empty disables the API)
PRODUCTS_API_TOKEN=a-long-random-token

# Login, registration and contact are rate limited per IP.
# RATELIMIT_TRUST_PROXY reads the client IP from X-Forwarded-For
# (default: False locally, True in production settings).
RATELIMIT_ENABLED=True
RATELIMIT_TRUST_PROXY=False
RATELIMIT_PROXY_COUNT=1
```

---

## Run the Application

```bash
uv run manage.py migrate
uv run manage.py createsuperuser
uv run manage.py runserver
```

---

# Code Quality

Run formatting and linting checks:

```bash
uv run ruff format --check
uv run ruff check
```

---

# Running Tests

The test strategy is documented in [tests/docs/README.md](tests/docs/README.md).

Run the complete test suite:

```bash
uv run pytest
```

Generate a coverage report:

```bash
uv run task coverage
```

Generate an HTML coverage report:

```bash
uv run task coverage-report
```

---

# Performance Testing

Run performance tests with Locust. Start the server with `RATELIMIT_ENABLED=False` first, so the load test isn't blocked by the login and contact rate limits.

```bash
uv run task perf
```

Run a headless performance test:

```bash
uv run task perf-report
```

The application averages **17 ms response times** with a **0.00% failure rate** during the included load test.

---

# Git Hooks

The project uses **Lefthook** to help keep the codebase clean.

Before every commit:

* Runs Ruff formatting and linting, and djLint on templates
* Scans staged changes for secrets with [gitleaks](https://github.com/gitleaks/gitleaks) (skipped with a notice if gitleaks is not installed)

Before every push:

* Runs the automated test suite

Install the Git hooks with:

```bash
uvx lefthook install
```

---

# Continuous Integration

GitHub Actions runs on every pull request and on pushes to `main`, in three jobs:

* **Lint**: Ruff format and lint, djLint
* **Tests**: missing-migration check, unit, integration, API and Playwright e2e tests with coverage, then smoke tests
* **Security**: gitleaks over the full git history, bandit (medium and high severity), `manage.py check --deploy` and pip-audit on production dependencies (any known vulnerability fails the build)

Dependabot opens weekly grouped updates for Python packages and GitHub Actions.

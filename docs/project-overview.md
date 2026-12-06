# Project Overview

## Project Name

Ceramic Shop

## Business Context

Ceramic shop is a direct-to-consumer online store for an artisanal ceramics business. It allows customers to browse a catalog of handmade ceramic products, create an account, manage a shopping cart, and complete purchases through Stripe.

The project is part of my full stack portfolio as **Barro Studio**. It shows how I build a production-style Django application end to end, from requirements and design to automated test coverage.

## Goals of the Application

- Provide a simple, reliable online storefront for a small ceramics business.
- Support the full customer purchase journey from discovery -> Cart -> Account -> Checkout -> Payment confirmation.
- Demonstrate a secure handling of payment data via Stripe (no card data touches the app's own server)

## Primary Users

- **Guest / Customer:** Browses the catalog, can register an account, manages a cart, checks out.
- **Registered Customer:** Has an account, can log in, view order history, manage profile.
- **Admin:** Manages products. view orders via Django Admin.

## Key Features

- Product catalog browsing.
- Shopping cart management.
- Customer account registration and authentication.
- Checkout and payment processing via Stripe checkout and webhooks.

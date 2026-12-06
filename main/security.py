"""Small security helpers: client IP lookup and cache-based rate limiting."""

from django import forms
from django.conf import settings
from django.contrib import messages
from django.core.cache import cache
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.utils.translation import gettext_lazy as _


def client_ip(request: HttpRequest) -> str:
    """Return the client IP, trusting X-Forwarded-For only behind a known proxy.

    Each proxy appends the address it saw to X-Forwarded-For, so with N trusted
    proxies the client's real address is the Nth entry from the end; entries
    before it can be forged by the client.
    """
    if getattr(settings, "RATELIMIT_TRUST_PROXY", False):
        hops = max(1, getattr(settings, "RATELIMIT_PROXY_COUNT", 1))
        entries = [
            ip.strip()
            for ip in request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")
            if ip.strip()
        ]
        if len(entries) >= hops:
            return entries[-hops]
    return request.META.get("REMOTE_ADDR", "")


def is_rate_limited(request: HttpRequest, scope: str, limit: int, period: int) -> bool:
    """Count this request and return True once the client exceeds `limit` per `period` seconds.

    Counters live in the default cache. With the in-memory cache they are per
    process, so with several gunicorn workers each worker counts separately.
    """
    if not getattr(settings, "RATELIMIT_ENABLED", True):
        return False

    key = f"ratelimit:{scope}:{client_ip(request)}"
    cache.add(key, 0, timeout=period)
    try:
        count = cache.incr(key)
    except ValueError:
        # The key expired between add() and incr(): start a new window.
        cache.set(key, 1, timeout=period)
        count = 1
    return count > limit


def rate_limited_response(
    request: HttpRequest, template_name: str, form: forms.BaseForm
) -> HttpResponse:
    """Re-render a form page with a 'too many attempts' message and status 429."""
    messages.error(request, _("Too many attempts. Please try again later."))
    return render(request, template_name, {"form": form}, status=429)

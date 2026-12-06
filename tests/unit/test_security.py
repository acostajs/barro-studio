from django.test import Client, RequestFactory
from django.urls import reverse
from pytest_django import Settings

from contact.models import ContactMessage
from main.security import client_ip, is_rate_limited

API_URL = "/en/shop/api/products/"


# --- Products API token ---------------------------------------------------


def test_api_rejects_old_hardcoded_token(client: Client, settings: Settings) -> None:
    """The token that used to be hardcoded in the code no longer grants access."""
    settings.PRODUCTS_API_TOKEN = "a-configured-token"
    response = client.get(API_URL, HTTP_AUTHORIZATION="Bearer secret-api-token-123")
    assert response.status_code == 403


def test_api_accepts_token_from_settings(client: Client, settings: Settings) -> None:
    """The bearer token is read from settings."""
    settings.PRODUCTS_API_TOKEN = "a-configured-token"
    response = client.get(API_URL, HTTP_AUTHORIZATION="Bearer a-configured-token")
    assert response.status_code == 200


def test_api_denies_everyone_when_token_not_configured(
    client: Client, settings: Settings
) -> None:
    """With no token configured, no bearer value (not even empty) is accepted."""
    settings.PRODUCTS_API_TOKEN = ""
    response = client.get(API_URL, HTTP_AUTHORIZATION="Bearer ")
    assert response.status_code in (401, 403)
    response = client.get(API_URL, HTTP_AUTHORIZATION="Bearer anything")
    assert response.status_code == 403


def test_api_non_ascii_token_is_rejected_not_crashing(
    client: Client, settings: Settings
) -> None:
    """A non-ASCII bearer token gets a 403, not a server error."""
    settings.PRODUCTS_API_TOKEN = "a-configured-token"
    response = client.get(API_URL, HTTP_AUTHORIZATION="Bearer é")
    assert response.status_code == 403


# --- Rate limiting --------------------------------------------------------


def test_rate_limit_blocks_after_limit(rf: RequestFactory) -> None:
    """The request after the limit is reached is blocked."""
    request = rf.post("/", REMOTE_ADDR="203.0.113.5")
    results = [is_rate_limited(request, "test", limit=3, period=60) for _ in range(4)]
    assert results == [False, False, False, True]


def test_rate_limit_is_per_ip_and_scope(rf: RequestFactory) -> None:
    """Limits are counted separately per client IP and per scope."""
    first = rf.post("/", REMOTE_ADDR="203.0.113.5")
    second = rf.post("/", REMOTE_ADDR="203.0.113.6")
    assert not is_rate_limited(first, "a", limit=1, period=60)
    assert is_rate_limited(first, "a", limit=1, period=60)
    assert not is_rate_limited(second, "a", limit=1, period=60)
    assert not is_rate_limited(first, "b", limit=1, period=60)


def test_rate_limit_can_be_disabled(rf: RequestFactory, settings: Settings) -> None:
    """RATELIMIT_ENABLED=False turns limiting off (for load tests)."""
    settings.RATELIMIT_ENABLED = False
    request = rf.post("/", REMOTE_ADDR="203.0.113.5")
    assert not any(is_rate_limited(request, "x", limit=1, period=60) for _ in range(3))


def test_client_ip_ignores_forwarded_for_by_default(rf: RequestFactory) -> None:
    """A spoofed X-Forwarded-For header is ignored unless a proxy is trusted."""
    request = rf.get("/", REMOTE_ADDR="10.0.0.1", HTTP_X_FORWARDED_FOR="1.2.3.4")
    assert client_ip(request) == "10.0.0.1"


def test_client_ip_uses_last_forwarded_for_behind_proxy(
    rf: RequestFactory, settings: Settings
) -> None:
    """Behind a trusted proxy, the IP the proxy appended (the last one) is used."""
    settings.RATELIMIT_TRUST_PROXY = True
    request = rf.get(
        "/", REMOTE_ADDR="10.0.0.1", HTTP_X_FORWARDED_FOR="6.6.6.6, 198.51.100.7"
    )
    assert client_ip(request) == "198.51.100.7"


def test_client_ip_skips_hops_for_multiple_proxies(
    rf: RequestFactory, settings: Settings
) -> None:
    """With two trusted proxies, the second-to-last entry is the client."""
    settings.RATELIMIT_TRUST_PROXY = True
    settings.RATELIMIT_PROXY_COUNT = 2
    request = rf.get(
        "/",
        REMOTE_ADDR="10.0.0.2",
        HTTP_X_FORWARDED_FOR="6.6.6.6, 198.51.100.7, 10.0.0.1",
    )
    assert client_ip(request) == "198.51.100.7"


def test_client_ip_falls_back_without_forwarded_for(
    rf: RequestFactory, settings: Settings
) -> None:
    """Behind a trusted proxy but with no header, REMOTE_ADDR is used."""
    settings.RATELIMIT_TRUST_PROXY = True
    request = rf.get("/", REMOTE_ADDR="10.0.0.1")
    assert client_ip(request) == "10.0.0.1"


def test_login_is_rate_limited(client: Client) -> None:
    """Too many login attempts from one IP get a 429 and no authentication."""
    url = reverse("account:login_submit")
    data = {"username": "nobody", "password": "wrong"}
    statuses = [client.post(url, data).status_code for _ in range(6)]
    assert statuses[:5] == [200] * 5
    assert statuses[5] == 429


def test_contact_is_rate_limited(client: Client) -> None:
    """Too many contact submissions from one IP get a 429 and are not saved."""
    url = reverse("contact:contact_submit")
    data = {
        "name": "Ana",
        "email": "ana@example.com",
        "subject": "Hi",
        "message": "Hello",
    }
    statuses = [client.post(url, data).status_code for _ in range(4)]
    assert statuses == [302, 302, 302, 429]
    assert ContactMessage.objects.count() == 3


def test_registration_is_rate_limited(client: Client) -> None:
    """Too many registration attempts from one IP get a 429."""
    url = reverse("account:registration_submit")
    statuses = [client.post(url, {}).status_code for _ in range(6)]
    assert statuses[:5] == [200] * 5
    assert statuses[5] == 429


# --- Honeypot -------------------------------------------------------------


def test_contact_honeypot_rejects_bots(client: Client) -> None:
    """A filled honeypot field means a bot: nothing is saved or sent."""
    data = {
        "name": "Bot",
        "email": "bot@example.com",
        "subject": "Spam",
        "message": "Buy now",
        "hp_website": "http://spam.example.com",
    }
    response = client.post(reverse("contact:contact_submit"), data)
    assert response.status_code == 200
    assert ContactMessage.objects.count() == 0


def test_login_honeypot_rejects_bots(client: Client, test_user) -> None:
    """A filled honeypot blocks login even with valid credentials."""
    data = {
        "username": test_user.username,
        "password": "password123",
        "hp_website": "http://spam.example.com",
    }
    response = client.post(reverse("account:login_submit"), data)
    assert response.status_code == 200
    assert "_auth_user_id" not in client.session


def test_honeypot_is_hidden_from_people(client: Client) -> None:
    """The honeypot input is rendered inside a hidden container, not as a field."""
    response = client.get(reverse("contact:contact"))
    html = response.content.decode()
    assert 'class="hp-field"' in html
    assert 'name="hp_website"' in html

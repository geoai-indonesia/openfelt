"""OAuth/OIDC client registry (Authlib).

Providers register only when their credentials are configured, so the app runs
fine in dev with password sign-in alone. GitHub is wired as the reference
provider; adding Google/Keycloak is the same shape.
"""

from authlib.integrations.starlette_client import OAuth

from ..config import settings

oauth = OAuth()
ENABLED_PROVIDERS: set[str] = set()

if settings.github_client_id and settings.github_client_secret:
    oauth.register(
        name="github",
        client_id=settings.github_client_id,
        client_secret=settings.github_client_secret,
        access_token_url="https://github.com/login/oauth/access_token",
        authorize_url="https://github.com/login/oauth/authorize",
        api_base_url="https://api.github.com/",
        client_kwargs={"scope": "read:user user:email"},
    )
    ENABLED_PROVIDERS.add("github")


def provider_enabled(name: str) -> bool:
    return name in ENABLED_PROVIDERS

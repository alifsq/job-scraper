from app.core.config import settings

print("Client ID:", bool(settings.google_client_id))
print("Client Secret:", bool(settings.google_client_secret))
print("Redirect URI:", settings.google_redirect_uri)
print("Token Path:", settings.gmail_token_path)
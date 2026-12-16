import os
import secrets
from pathlib import Path
import base64
import mimetypes
from email.message import EmailMessage

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build

from app.core.config import settings

os.environ["OAUTHLIB_RELAX_TOKEN_SCOPE"] = "1"


SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/userinfo.email",
]

oauth_flows: dict[str, Flow] = {}


class EmailSenderService:
    def __init__(self):
        self.token_path: Path = settings.gmail_token_path

    def get_client_config(self) -> dict:
        if not settings.google_client_id or not settings.google_client_secret:
            raise ValueError("Google OAuth credentials are not configured")

        return {
            "web": {
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [settings.google_redirect_uri],
            }
        }

    def create_flow(self, state: str | None = None) -> Flow:
        flow = Flow.from_client_config(
            self.get_client_config(),
            scopes=SCOPES,
            state=state,
        )
        flow.redirect_uri = settings.google_redirect_uri

        return flow

    def get_authorization_url(self) -> str:
        state = secrets.token_urlsafe(32)
        flow = self.create_flow(state=state)

        authorization_url, _ = flow.authorization_url(
            access_type="offline",
            include_granted_scopes="true",
            prompt="consent",
        )

        oauth_flows[state] = flow

        return authorization_url

    def handle_oauth_callback(self, code: str, state: str) -> Credentials:
        flow = oauth_flows.pop(state, None)

        if flow is None:
            raise ValueError("Invalid or expired OAuth state")

        flow.fetch_token(code=code)

        credentials = flow.credentials

        granted_scopes = set(credentials.granted_scopes or credentials.scopes or [])

        required_scope = "https://www.googleapis.com/auth/gmail.send"

        if required_scope not in granted_scopes:
            raise ValueError("Google did not grant the Gmail send permission.")

        self.token_path.parent.mkdir(parents=True, exist_ok=True)
        self.token_path.write_text(
            credentials.to_json(),
            encoding="utf-8",
        )

        return credentials

    def get_credentials(self) -> Credentials:
        if not self.token_path.exists():
            raise ValueError("Gmail account is not connected")

        credentials = Credentials.from_authorized_user_file(
            str(self.token_path),
            SCOPES,
        )

        if credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())

            self.token_path.write_text(
                credentials.to_json(),
                encoding="utf-8",
            )

        if not credentials.valid:
            raise ValueError("Gmail credentials are invalid")

        return credentials

    def get_gmail_status(self) -> dict:
        credentials = self.get_credentials()

        service = build(
            "oauth2",
            "v2",
            credentials=credentials,
            cache_discovery=False,
        )

        profile = service.userinfo().get().execute()

        return {
            "connected": True,
            "email": profile.get("email"),
        }

    def disconnect(self) -> bool:
        if self.token_path.exists():
            self.token_path.unlink()

        return True

    def send_email(
        self,
        recipient_email: str,
        subject: str,
        body: str,
        attachment_path: Path | None = None,
    ) -> str:
        credentials = self.get_credentials()

        gmail_service = build(
            "gmail",
            "v1",
            credentials=credentials,
            cache_discovery=False,
        )

        message = EmailMessage()
        message["To"] = recipient_email
        message["Subject"] = subject
        message.set_content(body)

        if attachment_path is not None:
            attachment_path = Path(attachment_path)

            if not attachment_path.exists():
                raise ValueError("Resume attachment not found")

            mime_type, _ = mimetypes.guess_type(str(attachment_path))

            if mime_type is None:
                mime_type = "application/octet-stream"

            maintype, subtype = mime_type.split("/", 1)

            with attachment_path.open("rb") as file:
                message.add_attachment(
                    file.read(),
                    maintype=maintype,
                    subtype=subtype,
                    filename=attachment_path.name,
                )

        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")

        result = (
            gmail_service.users()
            .messages()
            .send(
                userId="me",
                body={"raw": encoded_message},
            )
            .execute()
        )

        return result["id"]

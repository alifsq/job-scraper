from fastapi import HTTPException, status

from app.modules.email_sender.service import EmailSenderService


class EmailSenderHandler:
    def __init__(self, service: EmailSenderService):
        self.service = service

    async def get_authorization_url(self) -> dict:
        try:
            authorization_url = self.service.get_authorization_url()

            return {
                "authorization_url": authorization_url,
            }

        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc),
            ) from exc

    async def handle_oauth_callback(
        self,
        code: str,
        state: str,
    ) -> dict:
        try:
            self.service.handle_oauth_callback(code, state)

            return {
                "message": "Gmail account connected successfully",
            }

        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc),
            ) from exc

    async def get_gmail_status(self) -> dict:
        try:
            return self.service.get_gmail_status()

        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc),
            ) from exc

    async def disconnect(self) -> dict:
        self.service.disconnect()

        return {
            "message": "Gmail account disconnected successfully",
        }

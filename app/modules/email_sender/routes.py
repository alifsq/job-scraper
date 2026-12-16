
from fastapi import APIRouter, Depends, Query
from fastapi.responses import RedirectResponse

from app.modules.email_sender.dependencies import (
    get_email_sender_service,
)
from app.modules.email_sender.handlers import EmailSenderHandler
from app.modules.email_sender.service import EmailSenderService

router = APIRouter(prefix="/email-sender", tags=["Email Sender"])


def get_email_sender_handler(
    service: EmailSenderService = Depends(get_email_sender_service),
) -> EmailSenderHandler:
    return EmailSenderHandler(service)


@router.get("/oauth/login")
async def oauth_login(
    handler: EmailSenderHandler = Depends(get_email_sender_handler),
):
    result = await handler.get_authorization_url()
    return RedirectResponse(url=result["authorization_url"])


@router.get("/oauth/callback")
async def oauth_callback(
    code: str = Query(...),
    state: str = Query(...),
    handler: EmailSenderHandler = Depends(get_email_sender_handler),
):
    return await handler.handle_oauth_callback(
        code=code,
        state=state,
    )


@router.get("/gmail/status")
async def gmail_status(
    handler: EmailSenderHandler = Depends(get_email_sender_handler),
):
    return await handler.get_gmail_status()


@router.delete("/gmail/disconnect")
async def gmail_disconnect(
    handler: EmailSenderHandler = Depends(get_email_sender_handler),
):
    return await handler.disconnect()

from app.modules.email_sender.service import EmailSenderService

def get_email_sender_service() -> EmailSenderService:
    return EmailSenderService()

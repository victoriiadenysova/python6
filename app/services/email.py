import asyncio
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import aiosmtplib

from app.config import settings

logger = logging.getLogger(__name__)


def _build_verification_url(token: str) -> str:
    """
    Build the email verification URL path.

    :param token: The verification token.
    :type token: str
    :return: Absolute URL for email verification.
    :rtype: str
    """
    return f"{settings.app_base_url}/auth/verify-email?token={token}"


def _build_password_reset_url(token: str) -> str:
    """
    Build the password reset URL path.

    :param token: The password reset verification token.
    :type token: str
    :return: Absolute URL for password reset.
    :rtype: str
    """
    return f"{settings.app_base_url}/auth/password-reset-confirm?token={token}"


def _build_message(to_email: str, token: str) -> MIMEMultipart:
    """
    Construct the email multipart message for email verification.

    :param to_email: Recipient email address.
    :type to_email: str
    :param token: Verification token.
    :type token: str
    :return: Mimemultipart email message.
    :rtype: MIMEMultipart
    """
    url = _build_verification_url(token)
    msg = MIMEMultipart("alternative")
    msg["From"] = settings.smtp_from
    msg["To"] = to_email
    msg["Subject"] = "Підтвердження електронної пошти"

    text = f"Перейдіть за посиланням для підтвердження email:\n{url}"
    html = f"""\
    <html>
    <body style="font-family:Arial,sans-serif;background:#f4f4f4;padding:20px;">
      <div style="max-width:480px;margin:auto;background:#fff;border-radius:8px;padding:32px;box-shadow:0 2px 8px rgba(0,0,0,.1);">
        <h2 style="color:#333;">Підтвердження email</h2>
        <p>Натисніть кнопку нижче, щоб підтвердити вашу електронну адресу:</p>
        <a href="{url}" style="display:inline-block;padding:12px 24px;background:#4f46e5;color:#fff;text-decoration:none;border-radius:6px;font-weight:bold;">
          Підтвердити email
        </a>
        <p style="margin-top:20px;font-size:12px;color:#888;">Або скопіюйте посилання:<br>{url}</p>
      </div>
    </body>
    </html>"""
    msg.attach(MIMEText(text, "plain"))
    msg.attach(MIMEText(html, "html"))
    return msg


def _build_reset_message(to_email: str, token: str) -> MIMEMultipart:
    """
    Construct the email multipart message for password reset.

    :param to_email: Recipient email address.
    :type to_email: str
    :param token: Password reset token.
    :type token: str
    :return: Mimemultipart email message.
    :rtype: MIMEMultipart
    """
    url = _build_password_reset_url(token)
    msg = MIMEMultipart("alternative")
    msg["From"] = settings.smtp_from
    msg["To"] = to_email
    msg["Subject"] = "Скидання пароля"

    text = f"Перейдіть за посиланням для скидання пароля:\n{url}"
    html = f"""\
    <html>
    <body style="font-family:Arial,sans-serif;background:#f4f4f4;padding:20px;">
      <div style="max-width:480px;margin:auto;background:#fff;border-radius:8px;padding:32px;box-shadow:0 2px 8px rgba(0,0,0,.1);">
        <h2 style="color:#333;">Скидання пароля</h2>
        <p>Натисніть кнопку нижче, щоб встановити новий пароль:</p>
        <a href="{url}" style="display:inline-block;padding:12px 24px;background:#e11d48;color:#fff;text-decoration:none;border-radius:6px;font-weight:bold;">
          Скинути пароль
        </a>
        <p style="margin-top:20px;font-size:12px;color:#888;">Або скопіюйте посилання:<br>{url}</p>
      </div>
    </body>
    </html>"""
    msg.attach(MIMEText(text, "plain"))
    msg.attach(MIMEText(html, "html"))
    return msg


async def _send_async(msg: MIMEMultipart, to_email: str) -> None:
    """
    Send raw MIME message asynchronously over SMTP.

    :param msg: The configured email message.
    :type msg: MIMEMultipart
    :param to_email: Recipient email address.
    :type to_email: str
    """
    try:
        kwargs: dict = {
            "hostname": settings.smtp_host,
            "port": settings.smtp_port,
        }
        # Only use TLS and auth when credentials are provided (not for Mailpit)
        if settings.smtp_user and settings.smtp_password:
            kwargs["username"] = settings.smtp_user
            kwargs["password"] = settings.smtp_password
            kwargs["start_tls"] = True

        await aiosmtplib.send(msg, **kwargs)
        logger.info("Email sent successfully to %s", to_email)
    except Exception:
        logger.exception("Failed to send email to %s", to_email)


def send_verification_email(to_email: str, token: str) -> None:
    """
    Fire-and-forget verification email (works from sync context).

    :param to_email: Recipient email address.
    :type to_email: str
    :param token: Verification token.
    :type token: str
    """
    msg = _build_message(to_email, token)
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(_send_async(msg, to_email))
    except RuntimeError:
        asyncio.run(_send_async(msg, to_email))


def send_password_reset_email(to_email: str, token: str) -> None:
    """
    Fire-and-forget password reset email.

    :param to_email: Recipient email address.
    :type to_email: str
    :param token: Reset token.
    :type token: str
    """
    msg = _build_reset_message(to_email, token)
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(_send_async(msg, to_email))
    except RuntimeError:
        asyncio.run(_send_async(msg, to_email))

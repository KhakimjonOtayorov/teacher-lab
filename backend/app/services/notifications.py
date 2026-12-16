"""Transactional email and SMS delivery adapters for DARS LAB."""

import httpx
import uuid

from app.core.config import settings


def _send_email(destination: str, code: str) -> str | None:
    if not settings.resend_api_key or not settings.resend_from_email:
        raise RuntimeError("Resend sozlamalari to‘liq kiritilmagan (API key va From email).")

    response = httpx.post(
        settings.resend_api_url,
        headers={
            "Authorization": f"Bearer {settings.resend_api_key}",
            "Content-Type": "application/json",
        },
        json={
            "from": settings.resend_from_email,
            "to": [destination],
            "subject": "DARS LAB — tasdiqlash kodi",
            "text": f"DARS LAB hisobingizni tasdiqlash kodi: {code}. Kod 10 daqiqa davomida amal qiladi. Uni hech kimga bermang.",
            "html": (
                "<div style='font-family:Arial,sans-serif;max-width:520px;margin:auto'>"
                "<h2>DARS LAB</h2><p>Hisobingizni tasdiqlash kodi:</p>"
                f"<p style='font-size:30px;font-weight:700;letter-spacing:6px'>{code}</p>"
                "<p>Kod 10 daqiqa davomida amal qiladi. Uni hech kimga bermang.</p></div>"
            ),
        },
        timeout=15.0,
    )
    response.raise_for_status()
    try:
        return response.json().get('id')
    except ValueError:
        return None


def _send_sms(destination: str, code: str) -> str | None:
    if not settings.playmobile_username or not settings.playmobile_password or not settings.playmobile_originator:
        raise RuntimeError("PlayMobile sozlamalari to‘liq kiritilmagan (login, parol va sender ID).")

    recipient = "".join(ch for ch in destination if ch.isdigit())
    if recipient.startswith("00"):
        recipient = recipient[2:]
    if recipient.startswith("0"):
        recipient = "998" + recipient[1:]
    if recipient.startswith("998") is False or len(recipient) != 12:
        raise RuntimeError("Telefon raqami PlayMobile uchun 998XXXXXXXXX formatiga keltirilmadi.")

    # PlayMobile HTTP API expects Basic Auth and a messages[] JSON payload.
    payload = {
        "messages": [{
            "recipient": recipient,
            "message-id": f"darslab{uuid.uuid4().hex[:12]}",
            "sms": {
                "originator": settings.playmobile_originator,
                "content": {
                    "text": f"DARS LAB tasdiqlash kodi: {code}. Kod 10 daqiqa amal qiladi. Hech kimga bermang."
                },
            },
        }]
    }
    response = httpx.post(
        settings.playmobile_api_url,
        auth=(settings.playmobile_username, settings.playmobile_password),
        headers={"Content-Type": "application/json; charset=utf-8"},
        json=payload,
        timeout=15.0,
    )
    response.raise_for_status()
    return None


def send_verification_code(*, channel: str, destination: str, code: str) -> str | None:
    if channel == "email":
        if settings.email_provider.lower() != "resend":
            raise RuntimeError("Email provayderi Resend sifatida sozlanmagan.")
        return _send_email(destination, code)
    if channel == "phone":
        if settings.sms_provider.lower() != "playmobile":
            raise RuntimeError("SMS provayderi PlayMobile sifatida sozlanmagan.")
        return _send_sms(destination, code)
    raise RuntimeError("Noma’lum tasdiqlash kanali.")

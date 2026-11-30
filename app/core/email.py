import logging
import os

import requests

logger = logging.getLogger(__name__)


# Email config (set these in Railway env vars to enable real email delivery)
# Railway blocks outbound SMTP ports, so we send email over HTTPS via Resend
# instead of raw SMTP. Sign up at resend.com, verify a sending domain (or use
# their onboarding@resend.dev for testing), and set RESEND_API_KEY in Railway.
RESEND_API_KEY = os.getenv("RESEND_API_KEY")

FROM_EMAIL = os.getenv("FROM_EMAIL", "onboarding@resend.dev")

FRONTEND_URL = os.getenv("FRONTEND_URL", "https://stemline101.com")

def send_email(to_email: str, subject: str, body: str):
    if not RESEND_API_KEY:
        # Not configured yet — log it instead of failing, so the flow still works in dev
        logger.warning(f"RESEND_API_KEY not configured. Would have emailed {to_email}: {subject}\n{body}")
        return
    try:
        response = requests.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {RESEND_API_KEY}"},
            json={
                "from": FROM_EMAIL,
                "to": [to_email],
                "subject": subject,
                "text": body,
            },
            timeout=10,
        )
        if response.status_code >= 400:
            logger.error(f"Failed to send email to {to_email}: {response.status_code} {response.text}")
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {e}")

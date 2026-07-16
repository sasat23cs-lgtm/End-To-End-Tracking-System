"""
Thin wrappers around email/SMS delivery. In this reference
implementation they log to the console instead of calling a real
provider — swap in smtplib / Twilio / MSG91 etc. using the credentials
already defined in config.py (SMTP_*, SMS_API_KEY).
"""
from flask import current_app


def send_email_alert(alert) -> bool:
    cfg = current_app.config
    if not cfg.get("SMTP_HOST"):
        current_app.logger.info(f"[EMAIL-STUB] Would send email alert: {alert.title} - {alert.message}")
        return False
    # TODO: integrate smtplib / an email API using cfg['SMTP_*']
    return True


def send_sms_alert(alert) -> bool:
    cfg = current_app.config
    if not cfg.get("SMS_API_KEY"):
        current_app.logger.info(f"[SMS-STUB] Would send SMS alert: {alert.title} - {alert.message}")
        return False
    # TODO: integrate an SMS gateway using cfg['SMS_API_KEY']
    return True

"""Email service for verification and password reset."""

import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from app.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)


class EmailService:
    """SMTP email delivery service."""

    def __init__(self) -> None:
        self.host = settings.smtp_host
        self.port = settings.smtp_port
        self.user = settings.smtp_user
        self.password = settings.smtp_password
        self.from_email = settings.email_from
        self.frontend_url = settings.frontend_url

    @property
    def is_configured(self) -> bool:
        """Check if SMTP credentials are configured."""
        return bool(self.user and self.password)

    def _send_email(self, to_email: str, subject: str, html_body: str) -> bool:
        """Send an HTML email via SMTP."""
        if not self.is_configured:
            logger.warning(
                "SMTP not configured. Email to %s with subject '%s' was not sent. "
                "Configure SMTP_USER and SMTP_PASSWORD in .env for production.",
                to_email,
                subject,
            )
            logger.info("Email body preview: %s", html_body[:500])
            return False

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = self.from_email
            msg["To"] = to_email
            msg.attach(MIMEText(html_body, "html"))

            with smtplib.SMTP(self.host, self.port) as server:
                server.starttls()
                server.login(self.user, self.password)
                server.sendmail(self.from_email, to_email, msg.as_string())
            return True
        except Exception as exc:
            logger.error("Failed to send email to %s: %s", to_email, exc)
            return False

    def send_verification_email(self, to_email: str, token: str, full_name: str) -> bool:
        """Send email verification link."""
        verify_url = f"{self.frontend_url}/verify-email?token={token}"
        html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; background: #0f0f1a; color: #e2e8f0; padding: 40px;">
            <div style="max-width: 600px; margin: 0 auto; background: rgba(30,30,60,0.8);
                        border-radius: 16px; padding: 40px; border: 1px solid rgba(139,92,246,0.3);">
                <h1 style="color: #a78bfa; margin-bottom: 8px;">Welcome to Agentic BI Platform</h1>
                <p>Hello {full_name},</p>
                <p>Please verify your email address to activate your account.</p>
                <a href="{verify_url}"
                   style="display: inline-block; background: linear-gradient(135deg, #7c3aed, #3b82f6);
                          color: white; padding: 14px 28px; border-radius: 8px; text-decoration: none;
                          margin: 24px 0; font-weight: bold;">
                    Verify Email
                </a>
                <p style="color: #94a3b8; font-size: 12px;">
                    If you did not create this account, please ignore this email.
                </p>
            </div>
        </body>
        </html>
        """
        return self._send_email(to_email, "Verify Your Email - Agentic BI Platform", html)

    def send_password_reset_email(self, to_email: str, token: str, full_name: str) -> bool:
        """Send password reset link."""
        reset_url = f"{self.frontend_url}/reset-password?token={token}"
        html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; background: #0f0f1a; color: #e2e8f0; padding: 40px;">
            <div style="max-width: 600px; margin: 0 auto; background: rgba(30,30,60,0.8);
                        border-radius: 16px; padding: 40px; border: 1px solid rgba(139,92,246,0.3);">
                <h1 style="color: #a78bfa;">Password Reset Request</h1>
                <p>Hello {full_name},</p>
                <p>Click the button below to reset your password. This link expires in 1 hour.</p>
                <a href="{reset_url}"
                   style="display: inline-block; background: linear-gradient(135deg, #7c3aed, #3b82f6);
                          color: white; padding: 14px 28px; border-radius: 8px; text-decoration: none;
                          margin: 24px 0; font-weight: bold;">
                    Reset Password
                </a>
                <p style="color: #94a3b8; font-size: 12px;">
                    If you did not request a password reset, please ignore this email.
                </p>
            </div>
        </body>
        </html>
        """
        return self._send_email(to_email, "Reset Your Password - Agentic BI Platform", html)

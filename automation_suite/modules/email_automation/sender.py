import smtplib
import os
from email.message import EmailMessage
from pathlib import Path
from config import AppConfig
from utils.logger import setup_logger

logger = setup_logger("email_automation", "email_automation.log")

class EmailSender:
    def __init__(self):
        conf = AppConfig.get("email_automation", {})
        self.smtp_server = conf.get("smtp_server", "smtp.gmail.com")
        self.smtp_port = conf.get("smtp_port", 587)
        self.sender_email = conf.get("sender_email") or os.environ.get("SENDER_EMAIL")
        self.sender_password = os.environ.get("SENDER_PASSWORD")
        self.templates_dir = Path(conf.get("templates_dir", "./templates"))
        self.templates_dir.mkdir(parents=True, exist_ok=True)

    def load_template(self, template_name, **kwargs):
        template_path = self.templates_dir / template_name
        if not template_path.exists():
            logger.error(f"Template {template_name} not found.")
            return ""
            
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        try:
            return content.format(**kwargs)
        except KeyError as e:
            logger.warning(f"Missing key in template vars: {e}")
            return content

    def send_email(self, recipient, subject, body, is_html=False):
        if not self.sender_email or not self.sender_password:
            logger.error("Sender credentials not configured. Set SENDER_EMAIL and SENDER_PASSWORD environment variables.")
            return False

        msg = EmailMessage()
        msg['Subject'] = subject
        msg['From'] = self.sender_email
        msg['To'] = recipient
        
        if is_html:
            msg.add_alternative(body, subtype='html')
        else:
            msg.set_content(body)

        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            logger.info(f"Email sent successfully to {recipient}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email to {recipient}: {e}")
            return False

    def send_bulk(self, recipients_list, subject, template_name, **kwargs):
        """Sends identical or softly customized email to multiple recipients."""
        success_count = 0
        for recipient in recipients_list:
            body = self.load_template(template_name, **kwargs)
            if self.send_email(recipient, subject, body, is_html=template_name.endswith('.html')):
                success_count += 1
        return success_count

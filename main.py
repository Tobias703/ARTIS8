import os
import smtplib
import ssl
from email.message import EmailMessage
from pathlib import Path
import sys
from client import *

# -------------------- configuration --------------------

TEMPLATES = {
    "announcement": {
        "subject": "Important Announcement",
        "body": """Hello,

This is an important announcement.

Details:
- Item A
- Item B

Regards,
Admin
"""
    },
    "maintenance": {
        "subject": "Scheduled Maintenance",
        "body": """Hello,

Scheduled maintenance will occur at:

  Date: 2025-01-10
  Time: 02:00–04:00 UTC

Service may be unavailable.

Regards,
Ops Team
"""
    },
    "custom": {
        "subject": "Custom Message",
        "body": """Hello,

This is a custom message template.

Regards,
Sender
"""
    }
}

# -------------------- helpers --------------------

def load_config(path: str = ".env") -> dict[str, str]:
    cfg = {}
    p = Path(path)

    if not p.exists():
        raise RuntimeError(f"Config file not found: {path}")

    for lineno, line in enumerate(p.read_text().splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue

        if "=" not in line:
            raise RuntimeError(f"Invalid line {lineno} in {path}")

        key, value = line.split("=", 1)
        cfg[key.strip()] = value.strip()

    return cfg


def load_recipients(path: Path) -> list[str]:
    recipients = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        recipients.append(line)
    return recipients


def build_message(from_addr: str, to_addr: str, subject: str, body: str) -> EmailMessage:
    msg = EmailMessage()
    msg["From"] = from_addr
    msg["To"] = to_addr
    msg["Subject"] = subject
    msg.set_content(body)
    return msg


# -------------------- main --------------------

def main():
    cfg = load_config()
    if len(sys.argv) == 2:
        mode = 1
    elif len(sys.argv) == 1:
        mode = 2
    else:
        print("usage: python bulk_mailer.py <template_name> <email_list_file>")
        print(f"available templates: {', '.join(TEMPLATES.keys())}")
        sys.exit(1)
        
    email_file = Path("mails.txt")
    if not email_file.exists():
            raise RuntimeError(f"Email list not found: {email_file}")
        
    if mode == 1:
        template_name = sys.argv[1]
        if template_name not in TEMPLATES:
            raise RuntimeError(f"Unknown template: {template_name}")
        template = TEMPLATES[template_name]
        mail_subject = template["subject"]
        mail_body = template["body"]
    else:
        data = generate_mail(build_prompt(SCENARIO))
        print(data)
        mail_subject, mail_body = parse_email(data)
        
    smtp_host = cfg["SMTP_HOST"]
    smtp_port = int(cfg["SMTP_PORT"])
    smtp_user = cfg["SMTP_USER"]
    smtp_pass = cfg["SMTP_PASS"]
    from_addr = cfg["FROM_ADDR"]
    
    recipients = load_recipients(email_file)
    
    context = ssl.create_default_context()
    if smtp_port == 465:
        server = smtplib.SMTP_SSL(smtp_host, smtp_port, context=context)
    else:
        server = smtplib.SMTP(smtp_host, smtp_port)
        server.starttls(context=context)
    with server:
        server.login(smtp_user, smtp_pass)
        for addr in recipients:
            msg = build_message(
                from_addr=from_addr,
                to_addr=addr,
                subject=mail_subject,
                body=mail_body
            )
            server.send_message(msg)
            print(f"sent to {addr}")
    print(f"done ({len(recipients)} emails)")


if __name__ == "__main__":
    main()

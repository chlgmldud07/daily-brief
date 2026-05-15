"""SMTP 이메일 발송 (HTML 형식)"""

import argparse
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
MAIL_TO = os.getenv("MAIL_TO", "")


def markdown_to_html(md: str) -> str:
    import re
    html = md
    # 헤더
    html = re.sub(r"^### (.+)$", r"<h3>\1</h3>", html, flags=re.MULTILINE)
    html = re.sub(r"^## (.+)$", r"<h2>\1</h2>", html, flags=re.MULTILINE)
    html = re.sub(r"^# (.+)$", r"<h1>\1</h1>", html, flags=re.MULTILINE)
    # 링크
    html = re.sub(r"\[([^\]]+)\]\(([^\)]+)\)", r'<a href="\2">\1</a>', html)
    # 볼드
    html = re.sub(r"\*\*([^\*]+)\*\*", r"<b>\1</b>", html)
    # 리스트
    html = re.sub(r"^- (.+)$", r"<li>\1</li>", html, flags=re.MULTILINE)
    html = html.replace("\n<li>", "\n<ul><li>").replace("</li>\n\n", "</li></ul>\n\n")
    # 줄바꿈
    html = html.replace("\n", "<br>")
    return f"<html><body style='font-family:sans-serif;max-width:800px;margin:auto'>{html}</body></html>"


def send_email(report_path: str, subject: str = None) -> bool:
    if not all([SMTP_USER, SMTP_PASSWORD, MAIL_TO]):
        print("[WARN] SMTP 설정 미완료, 스킵")
        return False

    md_text = Path(report_path).read_text(encoding="utf-8")
    subject = subject or Path(report_path).stem
    recipients = [r.strip() for r in MAIL_TO.split(",") if r.strip()]

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = SMTP_USER
    msg["To"] = ", ".join(recipients)
    msg.attach(MIMEText(md_text, "plain", "utf-8"))
    msg.attach(MIMEText(markdown_to_html(md_text), "html", "utf-8"))

    for attempt in range(3):
        try:
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls()
                server.login(SMTP_USER, SMTP_PASSWORD)
                server.sendmail(SMTP_USER, recipients, msg.as_string())
            print(f"[OK] 이메일 발송 완료 → {recipients}")
            return True
        except Exception as e:
            if attempt == 2:
                print(f"[ERROR] 이메일 발송 실패: {e}")
    return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", required=True)
    parser.add_argument("--subject", default=None)
    args = parser.parse_args()
    success = send_email(args.report, args.subject)
    exit(0 if success else 1)


if __name__ == "__main__":
    main()

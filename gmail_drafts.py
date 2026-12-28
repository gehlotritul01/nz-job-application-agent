"""Create Gmail drafts. This module has no send function, on purpose."""
import base64
from email.message import EmailMessage
from pathlib import Path

SCOPES = ["https://www.googleapis.com/auth/gmail.compose"]


def create_draft(to, subject, body, attachment=None, secrets="credentials.json"):
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    creds = InstalledAppFlow.from_client_secrets_file(secrets, SCOPES).run_local_server(port=0)
    msg = EmailMessage()
    msg["To"], msg["Subject"] = to, subject
    msg.set_content(body)
    if attachment:
        msg.add_attachment(Path(attachment).read_bytes(), maintype="application",
                           subtype="pdf", filename=Path(attachment).name)
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    service = build("gmail", "v1", credentials=creds)
    return service.users().drafts().create(userId="me", body={"message": {"raw": raw}}).execute()["id"]

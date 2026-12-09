from email.message import EmailMessage
import aiosmtplib
from app.core.config import MAIL_USERNAME,MAIL_PASSWORD
async def send_email(recipient: str,subject: str,body: str) -> None:
    message =EmailMessage()
    message["From"]=MAIL_USERNAME
    message["To"]=recipient
    message["Subject"]=subject
    message.set_content(body)
    if not MAIL_USERNAME or not MAIL_PASSWORD:
        raise RuntimeError("Email credentials are missing")
    await aiosmtplib.send(message,hostname="smtp.gmail.com",port=587,start_tls=True,username=MAIL_USERNAME,password=MAIL_PASSWORD)

import os
import smtplib
import ssl
import socket
from email.message import EmailMessage
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# 1 .env dosyasındaki gizli bilgileri hafızaya yükler
load_dotenv()

GONDEREN_MAIL = os.getenv("GONDEREN_MAIL")
UYGULAMA_SIFRESI = os.getenv("UYGULAMA_SIFRESI")

if not GONDEREN_MAIL or not UYGULAMA_SIFRESI:
    raise ValueError("Hata: .env dosyasında mail veya şifre bulunamadı!")

# 2 Ağ kesilmelerini önlemek için yalnızca IPv4 kullanılmasını sağlar
eski_getaddrinfo = socket.getaddrinfo
def sadece_ipv4(*args, **kwargs):
    return [bilgi for bilgi in eski_getaddrinfo(*args, **kwargs) if bilgi[0] == socket.AF_INET]
socket.getaddrinfo = sadece_ipv4

# 3 FastAPI uygulamasını başlatır
app = FastAPI(title="Python Mail API")

# 4. Dışarıdan gelecek verinin formatını belirler (Veri doğrulama)
class MailIstegi(BaseModel):
    alici_mail: str
    konu: str
    icerik: str

# 5 Ana sayfa (Sunucunun ayakta olduğunu kontrol etmek için)
@app.get("/")
def ana_sayfa():
    return {"durum": "aktif", "mesaj": "Mail API çalışıyor. Test için /docs adresine gidin."}

# 6 Mail gönderme adresi (Dışarıdan POST isteği ile veri kabul eder)
@app.post("/mail-gonder")
def mail_gonder(istek: MailIstegi):
    mesaj = EmailMessage()
    mesaj["From"] = GONDEREN_MAIL
    mesaj["To"] = istek.alici_mail
    mesaj["Subject"] = istek.konu
    mesaj.set_content(istek.icerik)

    smtp_sunucu = "smtp.gmail.com"
    port = 587
    context = ssl.create_default_context()

    try:
        with smtplib.SMTP(smtp_sunucu, port) as sunucu:
            sunucu.starttls(context=context)
            sunucu.login(GONDEREN_MAIL, UYGULAMA_SIFRESI)
            sunucu.send_message(mesaj)
        return {
            "durum": "başarılı",
            "alici": istek.alici_mail,
            "mesaj": "E-posta güvenli şekilde gönderildi."
        }
    except smtplib.SMTPAuthenticationError:
        raise HTTPException(status_code=401, detail="E-posta adresi veya uygulama şifresi hatalı.")
    except Exception as hata:
        raise HTTPException(status_code=500, detail=f"Mail gönderilemedi: {str(hata)}")


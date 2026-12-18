import os                                          # İşletim sistemindeki ortam değişkenlerini okumak için eklenir.
import smtplib                                # E-posta gönderme protokolü (SMTP) ile sunucuya bağlanmak için eklenir.
import ssl                                        # Bağlantıyı şifreleyerek güvenli (SSL/TLS) hale getirmek için eklenir.
from email.message import EmailMessage                  # E-posta başlıklarını ve içeriğini oluşturacak sınıfı ekler.
from dotenv import load_dotenv                              # .env dosyasındaki gizli bilgileri okuyup sisteme yükleyen fonksiyonu ekler.

load_dotenv()              # Proje klasöründeki .env dosyasını bulur ve içindeki değişkenleri hafızaya yükler.

GONDEREN_MAIL = os.getenv("GONDEREN_MAIL")                      # .env dosyasındaki 'GONDEREN_MAIL' değerini güvenli şekilde çeker.
UYGULAMA_SIFRESI = os.getenv("UYGULAMA_SIFRESI")        # .env dosyasındaki 'UYGULAMA_SIFRESI' değerini güvenli şekilde çeker.

if not GONDEREN_MAIL or not UYGULAMA_SIFRESI:        # Eğer .env dosyası eksikse veya değişkenler okunamadıysa kontrol yapar.
    raise ValueError("Hata: .env dosyasında mail veya şifre bulunamadı!") # Programı durdurup eksik yapılandırma uyarısı verir.

print("---  Python Mail İstemcisi ---")                        
alici_mail = input("Alıcı E-posta Adresi: ")                            
konu = input("Konu: ")                                                  
icerik = input("Mesajınız: ")                                           
mesaj = EmailMessage()                                                  # Boş bir e-posta nesnesi (dijital zarf) oluşturur.
mesaj["From"] = GONDEREN_MAIL                                           
mesaj["To"] = alici_mail                                                
mesaj["Subject"] = konu                                                 
mesaj.set_content(icerik)                                               
import socket                                                           # Ağ bağlantı protokollerini (IPv4/IPv6) yönetmek için eklenir.

eski_getaddrinfo = socket.getaddrinfo                                   # Varsayılan DNS çözümleme fonksiyonunu yedekler.
def sadece_ipv4(*args, **kwargs):                                       # Yalnızca IPv4 adreslerini filtreleyen yardımcı fonksiyon tanımlar.
    return [bilgi for bilgi in eski_getaddrinfo(*args, **kwargs) if bilgi[0] == socket.AF_INET]
socket.getaddrinfo = sadece_ipv4                                        # Python'ın tüm bağlantılarda sorunsuz IPv4 hattını kullanmasını sağlar.

smtp_sunucu = "smtp.gmail.com"                # Gmail'in giden posta sunucu adresini tanımlar.
port = 587                                 # Şifreli SSL bağlantısı için standart port numarasını tanımlar.
context = ssl.create_default_context()              # Sertifika doğrulamalı güvenli SSL ayarlarını hazırlar.

try:
    print("\nSunucuya bağlanılıyor...")
    with smtplib.SMTP(smtp_sunucu, port) as sunucu:
        sunucu.set_debuglevel(1)
        sunucu.starttls(context=context)
        sunucu.login(GONDEREN_MAIL, UYGULAMA_SIFRESI)
        sunucu.send_message(mesaj)
    print("Başarılı! E-posta güvenli şekilde gönderildi.")  

except smtplib.SMTPAuthenticationError:                                 # Kimlik bilgileri yanlışsa bu blok çalışır
    print("Hata: E-posta adresi veya uygulama şifresi hatalı.")         
except Exception as hata:                                               # Diğer tüm beklenmedik hataları yakalar
    print(f"Bir hata oluştu: {hata}")                                   # Hata detayını ekrana yazdırır
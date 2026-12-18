import os                                                               
import smtplib                                                          
import ssl                                                             
import socket                                                           
from email.message import EmailMessage                                  # E-posta başlıklarını ve içeriğini oluşturacak sınıfı ekler.
from dotenv import load_dotenv                                          # .env dosyasındaki gizli bilgileri okuyup sisteme yükleyen fonksiyonu ekler.


class MailIstemcisi:                            # Tüm mail ayarlarını ve işlemlerini tek çatıda toplayan sınıf
    def __init__(self):                   # Sınıftan yeni bir nesne üretildiğinde otomatik çalışan kurucu metot
        load_dotenv()               # Proje klasöründeki .env dosyasını bulur ve değişkenleri hafızaya yükler
        self.gonderen_mail = os.getenv("GONDEREN_MAIL")          # .env dosyasındaki gönderici mail adresini nesnenin hafızasına kaydeder
        self.uygulama_sifresi = os.getenv("UYGULAMA_SIFRESI")   # .env dosyasındaki uygulama şifresini nesnenin hafızasına kaydeder

        if not self.gonderen_mail or not self.uygulama_sifresi:    # Mail adresi veya şifre eksik mi diye güvenlik kontrolü yapar
            raise ValueError("Hata: .env dosyasında mail veya şifre bulunamadı!") # Eksik bilgi varsa programı durdurup hata fırlatır

        self.smtp_sunucu = "smtp.gmail.com"                      # Gmailin giden posta sunucu adresini nesneye tanımlar
        self.port = 587                                                 # Ağ engellerine takılmayan standart TLS mail portunu tanımlar
        self.context = ssl.create_default_context()             # Sertifika doğrulamalı güvenli SSL/TLS ayarlarını hazırlar
        self._ipv4_zorla()                                  # Bağlantının kopmaması için IPv4 ağ ayarını devreye sokar

    def _ipv4_zorla(self):                              # Yalnızca sınıf içinde kullanılan (yardımcı) IPv4 zorlama metodu
        eski_getaddrinfo = socket.getaddrinfo               # Python'ın varsayılan DNS adres çözümleme fonksiyonunu yedekler

        def sadece_ipv4(*args, **kwargs):                               # Yalnızca IPv4 adreslerini filtreleyen iç fonksiyon tanımlar
            return [bilgi for bilgi in eski_getaddrinfo(*args, **kwargs) if bilgi[0] == socket.AF_INET] # Sadece IPv4 (AF_INET) sonuçlarını döndürür

        socket.getaddrinfo = sadece_ipv4                                # Sistemin DNS çözümleyicisini bizim IPv4 filtremizle değiştirir

    def _mesaj_olustur(self, alici_mail: str, konu: str, icerik: str) -> EmailMessage: # E-posta zarfını hazırlayan yardımcı metot
        mesaj = EmailMessage()                                          # Boş bir e-posta nesnesi (dijital zarf) oluşturur
        mesaj["From"] = self.gonderen_mail                       # Zarfın gönderici kısmına kendi mail adresimizi yazar
        mesaj["To"] = alici_mail                                        # Zarfın alıcı kısmına hedef e-posta adresini yazar
        mesaj["Subject"] = konu                                  # E-postanın konu başlığını belirler
        mesaj.set_content(icerik)                              # E-postanın gövdesine (içeriğine) mesaj metnini yerleştirir
        return mesaj                                                    # Hazırlanan e-posta zarfını çağıran metoda geri teslim eder

    def mail_gonder(self, alici_mail: str, konu: str, icerik: str) -> bool: # Dışarıdan çağrılan asıl e-posta gönderme metodu
        mesaj = self._mesaj_olustur(alici_mail, konu, icerik)           # Yardımcı metodu kullanarak gönderilecek mail zarfını hazırlar

        try:                                                            # Ağ ve giriş işlemlerini hata yakalama bloğu içinde başlatır
            print("\nSunucuya bağlanılıyor...")                         # Kullanıcıya bağlantı sürecinin başladığını bildirir
            with smtplib.SMTP(self.smtp_sunucu, self.port) as sunucu:   # 587 portundan sunucuya bağlantı açar ve işlem bitince otomatik kapatır    
                sunucu.starttls(context=self.context)                   # Açılan düz bağlantıyı TLS şifrelemesiyle güvenli tünele yükseltir
                sunucu.login(self.gonderen_mail, self.uygulama_sifresi) # Şifreli hat üzerinden Gmail hesabına giriş yapar  
                sunucu.send_message(mesaj)                              # Hazırlanan e-posta paketini sunucuya teslim eder
            print("Başarılı! E-posta güvenli şekilde gönderildi.")      # Gönderim sorunsuz biterse ekrana onay mesajı yazar
            return True                                          # İşlemin başarılı olduğunu çağıran koda True olarak bildirir
        except smtplib.SMTPAuthenticationError:                 # E-posta adresi veya uygulama şifresi yanlışsa bu blok çalışır
            print("Hata: E-posta adresi veya uygulama şifresi hatalı.") # Kullanıcıya kimlik doğrulama hatası olduğunu bildirir
            return False                                               # İşlemin başarısız olduğunu False olarak döndürür
        except Exception as hata:                 # Yakalanan hatanın teknik detayını ekrana yazdırır
            return False                                   # İşlemin başarısız olduğunu False olarak döndürür

if __name__ == "__main__":                         # Bu dosya doğrudan çalıştırıldığında devreye giren ana blok.
    print("--- Python Mail İstemcisi ---")                        # Terminal ekranına program başlığını yazdırır
    alici = input("Alıcı E-posta Adresi: ")         # Kullanıcıdan hedef e-posta adresini girmesini ister.
    konu = input("Konu: ")                                  # Kullanıcıdan mail konusunu girmesini ister.
    icerik = input("Mesajınız: ")                                       # Kullanıcıdan gönderilecek mesaj metnini girmesini ister.

    istemci = MailIstemcisi()                             # MailIstemcisi sınıfından canlı bir nesne (örnek) üretir.
    istemci.mail_gonder(alici, konu, icerik)       # Üretilen nesnenin mail_gonder metodunu çalıştırıp maili yollar.


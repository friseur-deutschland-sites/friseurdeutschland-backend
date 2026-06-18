# RestaurantAI — Güvenlik ve Veri Koruma (DSGVO/KVKK)

Kişisel veri sakladığımız için (restoran sahiplerinin isim, telefon, e-posta
bilgileri + müşteri rezervasyon/sipariş verileri) aşağıdaki önlemler uygulanır.

---

## 1. API Anahtarları ve Gizli Bilgiler

- Tüm anahtarlar **yalnızca `.env` dosyasında** tutulur. `.env` asla:
  - Git'e commit edilmez (`.gitignore` içinde),
  - kimseyle paylaşılmaz, ekran görüntüsünde gösterilmez.
- `SUPABASE_SERVICE_ROLE_KEY` **sadece backend'de** (Python tarafı) kullanılır.
  Bu anahtar tüm veritabanına tam erişim sağlar — web sitelerine ASLA konmaz.
- Web sitelerine yalnızca `anon` key gider (`NEXT_PUBLIC_SUPABASE_ANON_KEY`).
  Bu anahtarın yetkileri RLS politikalarıyla kısıtlıdır (bkz. madde 2).
- GitHub token, Vercel token, Namecheap API key → hepsi aynı kural: sadece `.env`.

## 2. Veritabanı Güvenliği (Supabase RLS)

`config/supabase_schema.sql` içinde tanımlı:

- **Tüm tablolarda Row Level Security (RLS) aktif.**
- Web sitelerindeki public `anon` key:
  - `reservations` ve `orders` tablolarına **yalnızca INSERT** yapabilir
    (müşteri rezervasyon/sipariş gönderebilir),
  - hiçbir tabloyu **OKUYAMAZ** — bir restoranın müşteri verileri sızamaz.
- `restaurant_projects`, `restaurant_admins`, `partners` tablolarına
  `anon` key hiç erişemez; yalnızca backend (service_role) erişir.

> Şemayı güncelledikten sonra Supabase SQL Editor'da dosyayı yeniden çalıştır.

## 3. Kişisel Verilerin Toplanması (DSGVO Madde 6 — Açık Rıza)

- İletişim bilgileri istenirken kullanıcıya **kullanım amacı** açıkça söylenir
  (destek, yenileme, kampanyalar) ve üçüncü kişilerle paylaşılmayacağı belirtilir.
- Rıza zamanı `contact_consent_at` kolonunda saklanır (ispat yükümlülüğü).
- **Veri minimizasyonu:** Yalnızca gereken bilgiler istenir (isim, telefon, e-posta).

## 4. Silme Hakkı (DSGVO Madde 17)

- Kullanıcı verilerinin silinmesini talep ederse: Supabase'de ilgili
  `restaurant_projects` satırından `contact_*` alanları temizlenir.
- İleride eklenecek: `/verilerimi_sil` Telegram komutu ile self-servis silme.

## 5. Ödeme Bilgileri

- **Kredi kartı bilgisi hiçbir zaman bizde tutulmaz** — ödemeler PayPal üzerinden.
- `restaurant_admins.paypal_secret` alanı düz metin BIRAKILMAMALI:
  admin panel geliştirilirken uygulama seviyesinde şifreleme
  (ör. Python `cryptography.fernet`) veya Supabase Vault kullanılacak.

## 6. Erişim Kontrolü

- Partner yönetim komutları (`/partner_ekle`, `/partnerler`) yalnızca
  `TELEGRAM_ADMIN_CHAT_ID` ile eşleşen hesaptan çalışır.
- Partner olmayan herkes bot'u kullanabilir ama komisyon ataması yalnızca
  `partners` tablosundaki kayıtlı kişilere yapılır.

## 7. Altyapı

- Tüm siteler Vercel üzerinden otomatik **HTTPS/SSL** ile yayınlanır.
- Supabase otomatik yedekleme yapar (Free tier: 7 gün).
- Telegram Bot API trafiği uçtan uca TLS ile şifrelidir.

## 8. Yapılacaklar (güvenlik yol haritası)

- [ ] `paypal_secret` için uygulama seviyesi şifreleme
- [ ] `/verilerimi_sil` komutu (DSGVO self-servis silme)
- [ ] Admin panelde oturum yönetimi (Supabase Auth)
- [ ] Hız sınırlama (bot'a spam koruması)
- [ ] Veri saklama süresi politikası (ör. iptal edilen projeler 90 gün sonra silinir)

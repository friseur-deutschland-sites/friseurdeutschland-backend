# RestaurantAI — Hesap Kurulum Rehberi

## Adım 1 — GitHub

1. **github.com** → Sign up (ücretsiz)
2. Yeni bir **Organization** oluştur: `restaurant-ai-sites` (veya istediğin isim)
   - Her restoran sitesi bu organizasyon altında ayrı bir private repo olarak oluşturulacak
3. **Kişisel hesabın** → Settings → Developer settings
   → **Personal access tokens → Tokens (classic)** → Generate new token
4. **Şunları işaretle:**
   - `repo` → tüm alt seçenekler (repo oluşturma + push için)
   - `admin:org` → `write:org` (organizasyon altında repo açmak için)
5. **Expiration:** No expiration (veya 1 yıl — hatırlatıcı koy)
6. Token'ı kopyala → `.env` dosyasına `GITHUB_TOKEN=` olarak ekle
7. `.env` içinde `GITHUB_ORG=restaurant-ai-sites` olarak ayarla

> **Not:** Bu token kişisel hesabına bağlı ama organizasyon üzerinde tam yetkisi var.
> İleride sistem büyürse GitHub App'e geçilebilir (daha güvenli, kurumsal).

> **Önemli:** Token'ı kimseyle paylaşma — tüm repo'larına tam erişim sağlar.

---

## Adım 2 — Vercel

1. **vercel.com** → Sign up (GitHub ile giriş yap — kolay bağlantı)
2. **Settings → Tokens → Create Token**
3. Token'ı kopyala → `VERCEL_TOKEN=`
4. Eğer ekip kullanıyorsan **Settings → General → Team ID** → `VERCEL_TEAM_ID=`

---

## Adım 3 — Namecheap

1. **namecheap.com** → Sign up
2. Hesaba para yükle (her domain için ~$10-15/yıl)
3. **Profile → Tools → API Access → Enable**
4. API Key oluştur
5. **Whitelist IP**: Sunucunun IP adresini ekle
6. **Sandbox test için**: sandbox.namecheap.com hesabı aç → `.env` içinde `NAMECHEAP_SANDBOX=true`

---

## Adım 3.5 — Subdomain Altyapısı (Ücretsiz Siteler İçin)

"Domaine ihtiyacı olmayan" restoranlar için kendi domain'in altında ücretsiz
subdomain veriyoruz (örn: `pizzaroma.restaurantdeutschland.de`).

1. ✅ Domain satın alındı: **`restaurantdeutschland.de`** (Namecheap)
2. Bu domain'in nameserver'larını **bir kerelik** Vercel'e yönlendir:
   - Namecheap → Domain List → Manage → Nameservers → Custom DNS
   - `ns1.vercel-dns.com` ve `ns2.vercel-dns.com` ekle
3. Vercel Dashboard → bir projeye bu domain'i (apex) ekle ve doğrula
4. `.env` dosyasına ekle:
   ```
   BASE_DOMAIN=restaurantdeutschland.de
   ```

Bundan sonra Telegram'da kullanıcı **"Ücretsiz subdomain"** seçerse, sistem
Namecheap'e hiç gitmeden otomatik olarak `{restoran-adi}.restaurantdeutschland.de`
adresini Vercel projesine bağlar — ek maliyet yok, anında yayında.

> Bu adım ilk site oluşturulmadan önce **bir kez** yapılır.

---

## Adım 4 — OpenAI

1. **platform.openai.com** → Sign up
2. **API Keys → Create new secret key**
3. `OPENAI_API_KEY=`
4. Ödeme yöntemi ekle (kredi kartı gerekli)
5. Önerilen limit: $50/ay (başlangıç için yeterli)

---

## Adım 5 — Supabase

1. **supabase.com** → Sign up (GitHub ile)
2. **New Project** → Organization seç → İsim ver → Şifre oluştur (kaydet!)
3. **Project Settings → API Keys** (yeni anahtar sistemi):
   - `Project URL` → `SUPABASE_URL=`
   - **Secret key** (`sb_secret_...`) → `SUPABASE_SERVICE_ROLE_KEY=`
     (göz simgesiyle göster, kopyala — SADECE backend'de kullanılır)
   - **Publishable key** (`sb_publishable_...`) → `SUPABASE_PUBLISHABLE_KEY=`
     (web sitelerine gömülecek public anahtar)
4. **SQL Editor** → `config/supabase_schema.sql` dosyasını yapıştır → Run

---

## Adım 6 — Telegram Bot

1. Telegram'da **@BotFather**'ı aç
2. `/newbot` yaz → İsim ver → Username ver (sonu `bot` ile bitmeli)
3. Token'ı kopyala → `TELEGRAM_BOT_TOKEN=`
4. Kendi Telegram ID'ni öğrenmek için **@userinfobot**'u aç → `TELEGRAM_ADMIN_CHAT_ID=`

---

## Adım 7 — Resend (E-posta)

1. **resend.com** → Sign up
2. **API Keys → Create API Key**
3. `RESEND_API_KEY=`
4. Domain doğrulama (opsiyonel başlangıçta, `resend.dev` subdomain kullanılabilir)

---

## Adım 8 — Kurulum

```bash
# Proje klasörüne git
cd RestaurantAI

# Python virtual environment
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate  # Linux/Mac

# Bağımlılıkları yükle
pip install -r requirements.txt

# .env dosyası oluştur
copy .env.example .env
# .env dosyasını düzenle — tüm API anahtarlarını ekle

# Supabase şemasını kur
# supabase.com → SQL Editor → config/supabase_schema.sql içeriğini yapıştır

# Testi çalıştır
pytest tests/ -v

# Botu başlat
python main.py
```

---

## Tahmini Aylık Maliyet

| Servis | Ücretsiz Tier | Ücretli |
|--------|--------------|---------|
| Vercel | 100 deployment/ay | $20/ay (Pro) |
| Supabase | 500MB, 50K istek | $25/ay |
| OpenAI | - | $15-50/ay (kullanıma göre) |
| Resend | 3.000 e-posta/ay | $20/ay |
| Namecheap | - | $10-15/domain/yıl |
| GitHub | Ücretsiz | - |
| Telegram | Ücretsiz | - |

**Başlangıç maliyeti:** Vercel ücretsiz + Supabase ücretsiz + OpenAI ~$20 = **~$20-30/ay**

---

## Site Başına Tahmini AI Maliyeti

| Site Tipi | Tahmini Maliyet |
|-----------|----------------|
| Basic | ~$3-5 |
| Rezervasyon | ~$5-10 |
| Online Sipariş | ~$8-15 |

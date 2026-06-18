const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  HeadingLevel, AlignmentType, BorderStyle, WidthType, ShadingType,
  VerticalAlign, PageNumber, Header, Footer, ExternalHyperlink,
  LevelFormat, PageBreak,
} = require("docx");
const fs = require("fs");

const ACCENT = "E84C1E";
const ACCENT_LIGHT = "FDE8DF";
const HEADER_BG = "1E2D3D";
const GRAY = "F5F5F5";
const BORDER_COLOR = "DDDDDD";
const TEXT_DARK = "1A1A1A";
const TEXT_GRAY = "666666";

const border = { style: BorderStyle.SINGLE, size: 1, color: BORDER_COLOR };
const borders = { top: border, bottom: border, left: border, right: border };
const noBorder = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const noBorders = { top: noBorder, bottom: noBorder, left: noBorder, right: noBorder };

function h1(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    spacing: { before: 360, after: 160 },
    children: [new TextRun({ text, bold: true, size: 36, color: HEADER_BG, font: "Arial" })],
    border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: ACCENT } },
  });
}

function h2(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    spacing: { before: 280, after: 120 },
    children: [new TextRun({ text, bold: true, size: 28, color: HEADER_BG, font: "Arial" })],
  });
}

function h3(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_3,
    spacing: { before: 200, after: 80 },
    children: [new TextRun({ text, bold: true, size: 24, color: ACCENT, font: "Arial" })],
  });
}

function p(text, options = {}) {
  return new Paragraph({
    spacing: { before: 60, after: 60 },
    children: [new TextRun({ text, size: 22, color: TEXT_DARK, font: "Arial", ...options })],
  });
}

function bold(text) {
  return new TextRun({ text, bold: true, size: 22, color: TEXT_DARK, font: "Arial" });
}

function code(text) {
  return new TextRun({ text, font: "Courier New", size: 20, color: "C0392B", shading: { fill: "F8F8F8", type: ShadingType.CLEAR } });
}

function bullet(text, level = 0) {
  return new Paragraph({
    numbering: { reference: "bullets", level },
    spacing: { before: 40, after: 40 },
    children: [new TextRun({ text, size: 22, color: TEXT_DARK, font: "Arial" })],
  });
}

function codeBlock(lines) {
  return new Table({
    width: { size: 9200, type: WidthType.DXA },
    columnWidths: [9200],
    rows: [
      new TableRow({
        children: [
          new TableCell({
            borders: { top: border, bottom: border, left: { style: BorderStyle.SINGLE, size: 12, color: ACCENT }, right: noBorder },
            shading: { fill: "1E2D3D", type: ShadingType.CLEAR },
            margins: { top: 120, bottom: 120, left: 200, right: 120 },
            width: { size: 9200, type: WidthType.DXA },
            children: lines.map(l => new Paragraph({
              spacing: { before: 20, after: 20 },
              children: [new TextRun({ text: l, font: "Courier New", size: 18, color: "E8E8E8" })],
            })),
          }),
        ],
      }),
    ],
  });
}

function infoBox(text, color = ACCENT_LIGHT, borderColor = ACCENT) {
  return new Table({
    width: { size: 9200, type: WidthType.DXA },
    columnWidths: [9200],
    rows: [new TableRow({ children: [new TableCell({
      borders: { top: noBorder, bottom: noBorder, left: { style: BorderStyle.SINGLE, size: 16, color: borderColor }, right: noBorder },
      shading: { fill: color, type: ShadingType.CLEAR },
      margins: { top: 100, bottom: 100, left: 180, right: 120 },
      width: { size: 9200, type: WidthType.DXA },
      children: [new Paragraph({ children: [new TextRun({ text, size: 22, color: TEXT_DARK, font: "Arial" })] })],
    })] })],
  });
}

function tableHeader(cells) {
  return new TableRow({
    tableHeader: true,
    children: cells.map((c, i) => new TableCell({
      borders,
      shading: { fill: HEADER_BG, type: ShadingType.CLEAR },
      margins: { top: 80, bottom: 80, left: 120, right: 120 },
      children: [new Paragraph({ children: [new TextRun({ text: c, bold: true, size: 20, color: "FFFFFF", font: "Arial" })] })],
    })),
  });
}

function tableRow(cells, shade = false) {
  return new TableRow({
    children: cells.map(c => new TableCell({
      borders,
      shading: { fill: shade ? GRAY : "FFFFFF", type: ShadingType.CLEAR },
      margins: { top: 60, bottom: 60, left: 120, right: 120 },
      children: [new Paragraph({ children: typeof c === "string"
        ? [new TextRun({ text: c, size: 20, color: TEXT_DARK, font: "Arial" })]
        : c
      })],
    })),
  });
}

function twoColTable(rows, widths = [3000, 6200]) {
  return new Table({
    width: { size: 9200, type: WidthType.DXA },
    columnWidths: widths,
    rows,
  });
}

function space() {
  return new Paragraph({ spacing: { before: 0, after: 120 }, children: [new TextRun("")] });
}

function pageBreak() {
  return new Paragraph({ children: [new PageBreak()] });
}

// ─── DOCUMENT ─────────────────────────────────────────────────────────────────

const doc = new Document({
  numbering: {
    config: [
      { reference: "bullets", levels: [
        { level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 560, hanging: 280 } } } },
        { level: 1, format: LevelFormat.BULLET, text: "◦", alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 1000, hanging: 280 } } } },
      ]},
      { reference: "numbers", levels: [
        { level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 560, hanging: 280 } } } },
      ]},
    ],
  },
  styles: {
    default: { document: { run: { font: "Arial", size: 22, color: TEXT_DARK } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 36, bold: true, font: "Arial", color: HEADER_BG },
        paragraph: { spacing: { before: 360, after: 160 }, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 28, bold: true, font: "Arial", color: HEADER_BG },
        paragraph: { spacing: { before: 280, after: 120 }, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 24, bold: true, font: "Arial", color: ACCENT },
        paragraph: { spacing: { before: 200, after: 80 }, outlineLevel: 2 } },
    ],
  },
  sections: [{
    properties: {
      page: {
        size: { width: 11906, height: 16838 },
        margin: { top: 1200, right: 1100, bottom: 1200, left: 1100 },
      },
    },
    headers: {
      default: new Header({ children: [new Paragraph({
        alignment: AlignmentType.RIGHT,
        border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: ACCENT } },
        children: [new TextRun({ text: "RestaurantAI & RestaurantDeutschland — Sistem Dokümantasyonu", size: 18, color: TEXT_GRAY, font: "Arial" })],
      })]}),
    },
    footers: {
      default: new Footer({ children: [new Paragraph({
        alignment: AlignmentType.CENTER,
        border: { top: { style: BorderStyle.SINGLE, size: 4, color: BORDER_COLOR } },
        children: [
          new TextRun({ text: "Sayfa ", size: 18, color: TEXT_GRAY, font: "Arial" }),
          new TextRun({ children: [PageNumber.CURRENT], size: 18, color: TEXT_GRAY, font: "Arial" }),
          new TextRun({ text: " / ", size: 18, color: TEXT_GRAY, font: "Arial" }),
          new TextRun({ children: [PageNumber.TOTAL_PAGES], size: 18, color: TEXT_GRAY, font: "Arial" }),
        ],
      })]}),
    },
    children: [

      // ══ KAPAK ══════════════════════════════════════════════════════════════
      new Paragraph({ spacing: { before: 1800 }, children: [] }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 0, after: 120 },
        children: [new TextRun({ text: "🍽", size: 96, font: "Segoe UI Emoji" })],
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 0, after: 80 },
        children: [new TextRun({ text: "RestaurantAI & RestaurantDeutschland", bold: true, size: 52, color: HEADER_BG, font: "Arial" })],
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 0, after: 400 },
        children: [new TextRun({ text: "Sistem Dokümantasyonu", size: 32, color: ACCENT, font: "Arial" })],
      }),
      new Table({
        width: { size: 5000, type: WidthType.DXA },
        columnWidths: [2400, 2600],
        rows: [
          new TableRow({ children: [
            new TableCell({ borders: noBorders, shading: { fill: "FFFFFF", type: ShadingType.CLEAR },
              children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: "Hazırlayan:", size: 20, color: TEXT_GRAY, font: "Arial" })] })] }),
            new TableCell({ borders: noBorders, shading: { fill: "FFFFFF", type: ShadingType.CLEAR },
              children: [new Paragraph({ children: [new TextRun({ text: "Claude (Anthropic)", size: 20, bold: true, color: TEXT_DARK, font: "Arial" })] })] }),
          ]}),
          new TableRow({ children: [
            new TableCell({ borders: noBorders, shading: { fill: "FFFFFF", type: ShadingType.CLEAR },
              children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: "Versiyon:", size: 20, color: TEXT_GRAY, font: "Arial" })] })] }),
            new TableCell({ borders: noBorders, shading: { fill: "FFFFFF", type: ShadingType.CLEAR },
              children: [new Paragraph({ children: [new TextRun({ text: "Faz 1-2-3 (Haziran 2026)", size: 20, bold: true, color: TEXT_DARK, font: "Arial" })] })] }),
          ]}),
          new TableRow({ children: [
            new TableCell({ borders: noBorders, shading: { fill: "FFFFFF", type: ShadingType.CLEAR },
              children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: "Domain:", size: 20, color: TEXT_GRAY, font: "Arial" })] })] }),
            new TableCell({ borders: noBorders, shading: { fill: "FFFFFF", type: ShadingType.CLEAR },
              children: [new Paragraph({ children: [new TextRun({ text: "restaurantdeutschland.de", size: 20, bold: true, color: ACCENT, font: "Arial" })] })] }),
          ]}),
        ],
      }),
      pageBreak(),

      // ══ 1. SİSTEM MİMARİSİ ════════════════════════════════════════════════
      h1("1. Sistem Mimarisi & Genel Bakış"),
      p("RestaurantAI, Almanya'daki restoranlar için tam otomatik web sitesi oluşturma sistemidir. İki ana bileşenden oluşur:"),
      space(),

      twoColTable([
        tableHeader(["Bileşen", "Açıklama"]),
        tableRow(["🌐 RestaurantDeutschland Portal", "Next.js 14 web uygulaması — müşteri kayıt, ödeme (PayPal), bilgi formu, admin paneli. Vercel'de çalışır."], false),
        tableRow(["🤖 Python Pipeline", "Otomasyon motoru — içerik üretimi, şablon seçimi, site derleme, domain & deploy. Yerel PC veya Hetzner VPS'de çalışır."], true),
      ]),
      space(),

      h2("1.1 Akış Diyagramı"),
      infoBox("Müşteri → Portal'a kayıt → PayPal ödeme → Domain seçimi → Bilgi formu → Admin 'Pipeline Başlat' → Python Webhook Server → Orchestrator → ContentAgent → AssemblyAgent → DomainAgent → DeployAgent → Site yayında → Yıllık yenileme", ACCENT_LIGHT, ACCENT),
      space(),

      h2("1.2 Teknoloji Yığını"),
      twoColTable([
        tableHeader(["Katman", "Teknoloji"]),
        tableRow(["Frontend / Portal", "Next.js 14 (App Router), React, Tailwind CSS"], false),
        tableRow(["Veritabanı", "Supabase (PostgreSQL + REST API)"], true),
        tableRow(["Ödeme", "PayPal Orders API v2 (Sandbox / Live)"], false),
        tableRow(["Python Ajanlar", "OpenAI GPT-4o-mini, Anthropic Claude, Whisper"], true),
        tableRow(["Telegram", "python-telegram-bot v21"], false),
        tableRow(["Deploy (Siteler)", "Vercel API (her restoran için ayrı proje)"], true),
        tableRow(["Webhook Server", "FastAPI + uvicorn"], false),
        tableRow(["Hosting (Portal)", "Vercel"], true),
        tableRow(["Hosting (Python)", "Yerel PC veya Hetzner CX22"], false),
        tableRow(["Auth (Portal)", "HMAC-SHA256 imzalı session cookie (Edge-safe)"], true),
      ]),
      space(),
      pageBreak(),

      // ══ 2. PROJE YAPISI ════════════════════════════════════════════════════
      h1("2. Proje Klasör Yapısı"),

      h2("2.1 Portal (Next.js)"),
      codeBlock([
        "portal/",
        "├── src/",
        "│   ├── app/",
        "│   │   ├── page.js                    # Ana sayfa (server component)",
        "│   │   ├── HomePageClient.js           # Ana sayfa (client component)",
        "│   │   ├── layout.js                  # Root layout + LangProvider",
        "│   │   ├── login/page.js              # Giriş sayfası",
        "│   │   ├── register/page.js           # Kayıt sayfası",
        "│   │   ├── dashboard/",
        "│   │   │   ├── page.js                # Dashboard (server, veri çeker)",
        "│   │   │   ├── DashboardFull.js       # Dashboard (client component)",
        "│   │   │   ├── NewSiteFlow.js         # Yeni site modal (tip+domain+PayPal)",
        "│   │   │   ├── SiteInfoForm.js        # Restoran bilgi formu modal",
        "│   │   │   └── RenewalBanner.js       # Yıllık yenileme banner",
        "│   │   ├── admin/",
        "│   │   │   ├── layout.js              # Admin layout (sidebar)",
        "│   │   │   ├── page.js                # Admin ana sayfa (istatistikler)",
        "│   │   │   ├── users/page.js          # Kullanıcı yönetimi",
        "│   │   │   ├── projects/page.js       # Site/proje listesi + Pipeline Başlat",
        "│   │   │   ├── billing/page.js        # Fatura/ödeme yönetimi",
        "│   │   │   ├── listings/page.js       # Vitrin yönetimi",
        "│   │   │   ├── pricing/page.js        # Fiyat planları editörü",
        "│   │   │   └── settings/page.js       # Self-registration toggle",
        "│   │   └── api/",
        "│   │       ├── auth/login/route.js",
        "│   │       ├── auth/register/route.js",
        "│   │       ├── auth/logout/route.js",
        "│   │       ├── pricing/route.js",
        "│   │       ├── paypal/create-order/route.js",
        "│   │       ├── paypal/capture-order/route.js",
        "│   │       ├── paypal/create-renewal/route.js",
        "│   │       ├── paypal/capture-renewal/route.js",
        "│   │       ├── projects/[id]/submit-info/route.js",
        "│   │       ├── projects/[id]/cancel/route.js",
        "│   │       └── admin/",
        "│   │           ├── users/route.js",
        "│   │           ├── projects/route.js",
        "│   │           ├── billing/route.js",
        "│   │           ├── listings/route.js",
        "│   │           ├── pricing/route.js",
        "│   │           ├── settings/route.js",
        "│   │           └── trigger-pipeline/route.js",
        "│   ├── components/",
        "│   │   ├── Logo.js                    # SVG logo (sector/size props)",
        "│   │   ├── LanguageSwitcher.js        # DE/EN/TR dil değiştirici",
        "│   │   └── LogoutButton.js",
        "│   └── lib/",
        "│       ├── auth.js                    # Session okuma (Edge-safe)",
        "│       ├── session.js                 # getSession, requireAdmin",
        "│       ├── password.js                # bcryptjs (Node-only)",
        "│       ├── db.js                      # Supabase REST helper (sb())",
        "│       ├── paypal.js                  # PayPal API helper",
        "│       └── i18n.js                    # LangProvider + çeviriler (DE/EN/TR)",
        "├── .env.local                         # Gizli ortam değişkenleri",
        "├── next.config.js",
        "└── tailwind.config.js",
      ]),
      space(),

      h2("2.2 Python Pipeline"),
      codeBlock([
        "RestaurantAI/",
        "├── webhook_server.py              # FastAPI webhook server (pipeline tetikleyici)",
        "├── main.py                        # Telegram bot başlatıcı",
        "├── requirements.txt",
        "├── .env                           # Python ortam değişkenleri",
        "├── models/",
        "│   ├── state.py                   # RestaurantProject (Pydantic modeli)",
        "│   └── template_catalog.py        # 15 template tanımı",
        "├── agents/",
        "│   ├── orchestrator.py            # Ana koordinatör + run_from_portal()",
        "│   ├── input_agent.py             # Ses→metin + bilgi çıkarma",
        "│   ├── image_agent.py             # Görsel işleme + kategorizasyon",
        "│   ├── content_agent.py           # GPT ile içerik üretimi",
        "│   ├── assembly_agent.py          # Site derleme (HTML/CSS)",
        "│   ├── domain_agent.py            # Domain kontrolü",
        "│   └── deploy_agent.py            # Vercel deploy",
        "├── telegram_bot/",
        "│   └── bot.py                     # Telegram bot handler'ları",
        "└── utils/",
        "    ├── supabase_client.py         # DB okuma/yazma",
        "    └── notifications.py           # Telegram + e-posta bildirimleri",
      ]),
      space(),
      pageBreak(),

      // ══ 3. VERİTABANI ══════════════════════════════════════════════════════
      h1("3. Veritabanı Şeması (Supabase)"),

      h2("3.1 portal_users"),
      p("Portal kullanıcılarını tutar (müşteriler ve adminler)."),
      twoColTable([
        tableHeader(["Kolon", "Tip", "Açıklama"]),
        tableRow(["id", "uuid (PK)", "Otomatik oluşur"], false),
        tableRow(["email", "text UNIQUE", "Giriş e-postası"], true),
        tableRow(["password_hash", "text", "bcrypt hash"], false),
        tableRow(["role", "text", "'customer' veya 'admin'"], true),
        tableRow(["is_active", "boolean", "Hesap aktif mi?"], false),
        tableRow(["can_self_create", "boolean", "PayPal ile site oluşturabilir mi?"], true),
        tableRow(["can_use_telegram", "boolean", "Telegram bot kullanabilir mi?"], false),
        tableRow(["telegram_user_id", "text", "Telegram Numeric ID (opsiyonel)"], true),
        tableRow(["created_at", "timestamptz", "Kayıt tarihi"], false),
      ], [2000, 2500, 4700]),
      space(),

      h2("3.2 restaurant_projects"),
      p("Her web sitesi projesi için bir kayıt. Portal ödemesinden sonra oluşur."),
      twoColTable([
        tableHeader(["Kolon", "Tip", "Açıklama"]),
        tableRow(["project_id", "text (PK)", "proj_TIMESTAMP_RANDOM formatı"], false),
        tableRow(["portal_user_id", "uuid (FK)", "portal_users.id"], true),
        tableRow(["telegram_user_id", "text", "Telegram üzerinden geldiyse"], false),
        tableRow(["website_type", "text", "'basic', 'reservation', 'ordering'"], true),
        tableRow(["status", "text", "'pending', 'in_progress', 'waiting_user', 'completed', 'failed', 'cancelled'"], false),
        tableRow(["current_step", "text", "Pipeline adımı (aşağıda açıklandı)"], true),
        tableRow(["restaurant_name", "text", "Restoran adı (formdan gelir)"], false),
        tableRow(["address", "text", "Adres"], true),
        tableRow(["phone", "text", "Telefon"], false),
        tableRow(["cuisine_type", "text", "Mutfak türü"], true),
        tableRow(["description", "text", "Kısa açıklama"], false),
        tableRow(["opening_hours", "jsonb", "{monday:'09:00-22:00', ...}"], true),
        tableRow(["domain_type", "text", "'own', 'new', 'subdomain'"], false),
        tableRow(["desired_domain", "text", "Müşteri istediği domain adı"], true),
        tableRow(["live_url", "text", "Yayına alınan site adresi"], false),
        tableRow(["contact_email", "text", "Müşteri e-postası (bildirimler için)"], true),
        tableRow(["created_at", "timestamptz", "Oluşturma tarihi"], false),
        tableRow(["updated_at", "timestamptz", "Son güncelleme"], true),
      ], [2500, 2000, 4700]),
      space(),

      h3("current_step Değerleri"),
      twoColTable([
        tableHeader(["Değer", "Anlam"]),
        tableRow(["payment_confirmed", "Ödeme alındı, bilgi formu bekleniyor"], false),
        tableRow(["form_submitted", "Bilgiler dolduruldu, pipeline bekleniyor"], true),
        tableRow(["pipeline_queued", "Admin pipeline başlattı, işleniyor"], false),
        tableRow(["content_generation", "ContentAgent çalışıyor"], true),
        tableRow(["template_confirmation", "Template onayı bekleniyor (Telegram akışı)"], false),
        tableRow(["assembling", "AssemblyAgent çalışıyor"], true),
        tableRow(["domain_check", "DomainAgent çalışıyor"], false),
        tableRow(["deploying", "DeployAgent çalışıyor"], true),
        tableRow(["done", "Site yayında, tamamlandı"], false),
        tableRow(["cancelled", "Müşteri veya admin tarafından iptal edildi"], true),
      ], [3000, 6200]),
      space(),

      h2("3.3 billing_records"),
      p("Kurulum ve yıllık fatura kayıtları."),
      twoColTable([
        tableHeader(["Kolon", "Tip", "Açıklama"]),
        tableRow(["id", "uuid (PK)", "Otomatik oluşur"], false),
        tableRow(["entity_type", "text", "'project' veya 'portal_user'"], true),
        tableRow(["project_id", "text (FK)", "restaurant_projects.project_id"], false),
        tableRow(["portal_user_id", "uuid (FK)", "portal_users.id"], true),
        tableRow(["billing_type", "text", "'setup' veya 'annual'"], false),
        tableRow(["website_type", "text", "Site tipi"], true),
        tableRow(["amount", "numeric", "Tutar (EUR)"], false),
        tableRow(["currency", "text", "'EUR'"], true),
        tableRow(["status", "text", "'pending', 'paid', 'cancelled'"], false),
        tableRow(["paid_at", "timestamptz", "Ödeme tarihi (ödendiyse)"], true),
        tableRow(["due_date", "date", "Vade tarihi (yıllık için)"], false),
        tableRow(["notes", "text", "PayPal order ID veya notlar"], true),
        tableRow(["created_at", "timestamptz", "Oluşturma tarihi"], false),
      ], [2500, 2000, 4700]),
      space(),

      h2("3.4 Diğer Tablolar"),
      twoColTable([
        tableHeader(["Tablo", "Amaç"]),
        tableRow(["pricing_plans", "Website tipi başına kurulum + yıllık ücret tanımları"], false),
        tableRow(["reservation_settings", "Rezervasyon projeleri için e-posta/SMS tercihi"], true),
        tableRow(["showcase_listings", "Ana sayfada 'Yeni Partnerler' ve 'Reklamlar' içerikleri"], false),
        tableRow(["portal_settings", "Global ayarlar (self_registration_enabled)"], true),
        tableRow(["bot_users", "Telegram bot'a şifre ile giriş yapan kullanıcılar"], false),
      ]),
      space(),

      h2("3.5 Supabase SQL — Kolon Eklemeleri"),
      p("Sistemi ilk kuruyorsanız aşağıdaki SQL komutlarını Supabase SQL Editor'da çalıştırın:"),
      codeBlock([
        "-- restaurant_projects ekstra kolonlar",
        "ALTER TABLE restaurant_projects",
        "  ADD COLUMN IF NOT EXISTS address        TEXT DEFAULT '',",
        "  ADD COLUMN IF NOT EXISTS phone          TEXT DEFAULT '',",
        "  ADD COLUMN IF NOT EXISTS cuisine_type   TEXT DEFAULT '',",
        "  ADD COLUMN IF NOT EXISTS description    TEXT DEFAULT '',",
        "  ADD COLUMN IF NOT EXISTS opening_hours  JSONB DEFAULT '{}',",
        "  ADD COLUMN IF NOT EXISTS domain_type    TEXT DEFAULT 'subdomain',",
        "  ADD COLUMN IF NOT EXISTS desired_domain TEXT DEFAULT '',",
        "  ADD COLUMN IF NOT EXISTS updated_at     TIMESTAMPTZ DEFAULT NOW();",
        "",
        "-- portal_users Telegram izni",
        "ALTER TABLE portal_users",
        "  ADD COLUMN IF NOT EXISTS can_use_telegram BOOLEAN DEFAULT FALSE;",
        "",
        "-- portal_settings tablosu",
        "CREATE TABLE IF NOT EXISTS portal_settings (",
        "  key TEXT PRIMARY KEY,",
        "  value TEXT NOT NULL,",
        "  updated_at TIMESTAMPTZ DEFAULT NOW()",
        ");",
        "ALTER TABLE portal_settings ENABLE ROW LEVEL SECURITY;",
        "GRANT ALL PRIVILEGES ON portal_settings TO service_role;",
        "INSERT INTO portal_settings (key, value)",
        "  VALUES ('self_registration_enabled', 'false') ON CONFLICT DO NOTHING;",
      ]),
      space(),
      pageBreak(),

      // ══ 4. ORTAM DEĞİŞKENLERİ ═════════════════════════════════════════════
      h1("4. Ortam Değişkenleri"),

      h2("4.1 Portal — .env.local"),
      twoColTable([
        tableHeader(["Değişken", "Açıklama", "Örnek"]),
        tableRow(["SUPABASE_URL", "Supabase proje URL'si", "https://xxx.supabase.co"], false),
        tableRow(["SUPABASE_SERVICE_ROLE_KEY", "Service role key (gizli!)", "eyJh..."], true),
        tableRow(["SESSION_SECRET", "Cookie imzalama gizli anahtarı (min 32 karakter)", "uzun-gizli-anahtar"], false),
        tableRow(["PAYPAL_CLIENT_ID", "PayPal uygulama Client ID", "AaB..."], true),
        tableRow(["PAYPAL_SECRET", "PayPal uygulama Secret", "EKx..."], false),
        tableRow(["PAYPAL_MODE", "'sandbox' veya 'live'", "sandbox"], true),
        tableRow(["NEXT_PUBLIC_PAYPAL_CLIENT_ID", "PayPal Client ID (tarayıcı tarafı)", "AaB... (aynı)"], false),
        tableRow(["TELEGRAM_BOT_TOKEN", "Telegram bot token (bildirimler için)", "123456:ABC..."], true),
        tableRow(["ADMIN_TELEGRAM_CHAT_ID", "Admin Telegram ID (bildirim alacak)", "987654321"], false),
        tableRow(["PIPELINE_WEBHOOK_URL", "Python webhook server adresi", "http://localhost:8090"], true),
        tableRow(["PIPELINE_WEBHOOK_SECRET", "Webhook güvenlik anahtarı", "gizli-webhook-sifre"], false),
      ], [3000, 3700, 2500]),
      space(),

      infoBox("ÖNEMLİ: Vercel'de de aynı değişkenleri tanımlayın. NEXT_PUBLIC_ ile başlayanlar tarayıcıya gönderilir — gizli bilgi koyMayın.", ACCENT_LIGHT, ACCENT),
      space(),

      h2("4.2 Python — .env"),
      twoColTable([
        tableHeader(["Değişken", "Açıklama"]),
        tableRow(["SUPABASE_URL", "Supabase proje URL'si"], false),
        tableRow(["SUPABASE_SERVICE_ROLE_KEY", "Service role key"], true),
        tableRow(["SUPABASE_ANON_KEY", "Anon key (deploy agent için)"], false),
        tableRow(["OPENAI_API_KEY", "OpenAI API key (Whisper + GPT)"], true),
        tableRow(["ANTHROPIC_API_KEY", "Claude API key (opsiyonel, content agent)"], false),
        tableRow(["TELEGRAM_BOT_TOKEN", "Telegram bot token"], true),
        tableRow(["ADMIN_TELEGRAM_CHAT_ID", "Admin Telegram ID"], false),
        tableRow(["VERCEL_TOKEN", "Vercel API token (site deploy için)"], true),
        tableRow(["GITHUB_TOKEN", "GitHub token (repo oluşturma için)"], false),
        tableRow(["PIPELINE_WEBHOOK_SECRET", "Portal ile aynı secret olmalı"], true),
        tableRow(["PORT", "Webhook server portu (varsayılan: 8090)"], false),
      ]),
      space(),
      pageBreak(),

      // ══ 5. PORTAL AKIŞLARI ══════════════════════════════════════════════════
      h1("5. Portal Sayfaları & API Akışları"),

      h2("5.1 Müşteri Akışı (Adım Adım)"),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [bold("Kayıt: "), new TextRun({ text: "/register → POST /api/auth/register → portal_users'a kayıt → /login'e yönlendir", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [bold("Giriş: "), new TextRun({ text: "/login → POST /api/auth/login → HMAC session cookie → /dashboard'a yönlendir", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [bold("Yeni Site: "), new TextRun({ text: "Dashboard → 'Yeni Site' → Tip seç → Domain seç → PayPal öde → restaurant_projects kaydı (payment_confirmed)", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [bold("Bilgi Formu: "), new TextRun({ text: "Dashboard'da 'Bilgileri Doldur' butonu → SiteInfoForm modal → POST /api/projects/[id]/submit-info → current_step = form_submitted", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [bold("Düzenle: "), new TextRun({ text: "form_submitted sonrası 'Düzenle' butonu → aynı form, mevcut veriler dolu → tekrar gönder → form_submitted kalır", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [bold("İptal: "), new TextRun({ text: "Formda 'İptal Et' → onay kutusu → POST /api/projects/[id]/cancel → status = cancelled", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [bold("Yenileme: "), new TextRun({ text: "Vade 60 gün yaklaşınca dashboard'da RenewalBanner → PayPal → billing_record ödendi + bir yıl uzatıldı", size: 22, font: "Arial" })] }),
      space(),

      h2("5.2 Admin Akışı"),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [bold("Kullanıcı Yönetimi: "), new TextRun({ text: "/admin/users → Kullanıcı ekle/sil, rol ata, PayPal izni (can_self_create), Telegram izni (can_use_telegram) tikle", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [bold("Pipeline Başlatma: "), new TextRun({ text: "/admin/projects → form_submitted projede '▶ Pipeline Başlat' → POST /api/admin/trigger-pipeline → Python webhook server'a bildirim", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [bold("Fatura Yönetimi: "), new TextRun({ text: "/admin/billing → Fatura listesi, 'Ödendi işaretle', 'İptal et', manuel kayıt ekle", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [bold("Fiyatlar: "), new TextRun({ text: "/admin/pricing → Basic/Rezervasyon/Sipariş için kurulum ve yıllık ücret düzenle", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [bold("Ayarlar: "), new TextRun({ text: "/admin/settings → Self-registration açık/kapalı (portal_settings tablosu)", size: 22, font: "Arial" })] }),
      space(),

      h2("5.3 Domain Seçimi (NewSiteFlow)"),
      twoColTable([
        tableHeader(["Seçenek", "Açıklama", "Ek Ücret"]),
        tableRow(["Kendi domainim var", "Müşteri mevcut .de adresini yazar", "Yok"], false),
        tableRow(["Yeni domain istiyorum", "Restoran adına göre 5 öneri üretilir (client-side), müşteri seçer veya yazar", "+25 EUR/yıl"], true),
        tableRow(["Subdomain (ücretsiz)", "ad.restaurantdeutschland.de formatında", "Yok"], false),
      ], [3000, 4200, 2000]),
      space(),

      h2("5.4 Çok Dil Desteği"),
      p("i18n.js dosyasında DE/EN/TR çevirileri bulunur. LangProvider tüm sayfayı sarar. localStorage'da 'rd_lang' anahtarıyla saklanır. Yeni anahtar eklemek için:"),
      codeBlock([
        "// src/lib/i18n.js içinde t nesnesine ekleyin:",
        "de: { yeni_anahtar: 'Almanca metin' }",
        "en: { yeni_anahtar: 'English text' }",
        "tr: { yeni_anahtar: 'Türkçe metin' }",
        "",
        "// Kullanım (client component'te):",
        "const { tx } = useLang();",
        "<p>{tx.yeni_anahtar}</p>",
      ]),
      space(),
      pageBreak(),

      // ══ 6. PYTHON PİPELİNE ══════════════════════════════════════════════════
      h1("6. Python Pipeline"),

      h2("6.1 Orchestrator"),
      p("agents/orchestrator.py dosyası tüm ajanları koordine eder. İki ana çalışma modu vardır:"),
      twoColTable([
        tableHeader(["Metod", "Kullanım"]),
        tableRow(["run(project)", "Telegram akışı: InputAgent'tan başlar, template onayı ister"], false),
        tableRow(["run_from_portal(project_id)", "Portal akışı: InputAgent atlanır, form verisiyle ContentAgent'tan başlar"], true),
        tableRow(["continue_after_template(project)", "Telegram: Template seçildikten sonra devam"], false),
        tableRow(["resume_after_domain_selection()", "Telegram: Domain seçildikten sonra devam"], true),
        tableRow(["run_update(project_id, change_request)", "Yayındaki site için değişiklik uygular"], false),
      ]),
      space(),

      h2("6.2 Agent'lar"),
      twoColTable([
        tableHeader(["Agent", "Görev", "Model"]),
        tableRow(["InputAgent", "Ses→metin (Whisper), JSON bilgi çıkarma, template seçimi", "Whisper + GPT-4o-mini"], false),
        tableRow(["ImageAgent", "Görselleri kategorize eder (hero/food/interior...), optimizasyon", "GPT-4o Vision"], true),
        tableRow(["ContentAgent", "Tagline, about text, SEO başlığı, Impressum, DSGVO metinleri üretir", "Claude veya GPT-4o"], false),
        tableRow(["AssemblyAgent", "HTML/CSS/JS şablon dosyalarını doldurur, GitHub'a push eder", "-"], true),
        tableRow(["DomainAgent", "Domain müsaitlik kontrolü, subdomain çakışma yönetimi", "-"], false),
        tableRow(["DeployAgent", "Vercel projesi oluşturur, GitHub reposunu bağlar, deploy eder", "Vercel API"], true),
      ], [2200, 4300, 2700]),
      space(),

      h2("6.3 Portal Akışı (run_from_portal)"),
      p("Admin 'Pipeline Başlat' butonuna bastığında şu sıra çalışır:"),
      bullet("Supabase'den proje çekilir (form_submitted kontrolü yapılır)"),
      bullet("Form verileri (ad, adres, telefon, saat, açıklama) RestaurantProject.content'e kopyalanır"),
      bullet("Website tipine göre varsayılan template seçilir: basic→basic_01, reservation→reservation_01, ordering→ordering_01"),
      bullet("ContentAgent: GPT ile tagline, about text, SEO üretir"),
      bullet("AssemblyAgent: Şablon dosyalarını doldurur, GitHub'a push eder"),
      bullet("DomainAgent: Domain müsaitliğini kontrol eder (subdomain veya kendi domain)"),
      bullet("DeployAgent: Vercel'e deploy eder, live_url'yi kaydeder"),
      bullet("Tamamlandığında admin'e Telegram bildirimi, müşteriye de (telegram_user_id varsa) bildirim"),
      space(),

      h2("6.4 Webhook Server (webhook_server.py)"),
      p("Python pipeline'ını uzaktan tetiklemek için FastAPI server. Başlatma:"),
      codeBlock([
        "python webhook_server.py",
        "# Varsayılan port: 8090",
        "# PORT env değişkeni ile değiştirilebilir",
      ]),
      space(),
      twoColTable([
        tableHeader(["Endpoint", "Açıklama"]),
        tableRow(["POST /trigger-pipeline", "Pipeline'ı başlatır. Body: {project_id}. Header: x-pipeline-secret"], false),
        tableRow(["GET /health", "Server sağlık kontrolü. {status: 'ok'} döner"], true),
      ]),
      space(),

      infoBox("GÜVENLİK: x-pipeline-secret header'ı PIPELINE_WEBHOOK_SECRET env değişkeniyle eşleşmeli. Portal ve Python'da aynı değer olmalı.", "FFF3CD", "FFC107"),
      space(),
      pageBreak(),

      // ══ 7. TELEGRAM BOT ══════════════════════════════════════════════════════
      h1("7. Telegram Bot"),

      h2("7.1 Yetkilendirme Akışı"),
      p("Bot iki farklı kullanıcı türünü destekler:"),
      twoColTable([
        tableHeader(["Kullanıcı Türü", "Giriş Yöntemi", "Gereksinim"]),
        tableRow(["Bot Kullanıcısı", "Kullanıcı adı + şifre (bot_users tablosu)", "Admin tarafından bot_users'a eklenmiş olmalı"], false),
        tableRow(["Portal Kullanıcısı", "Otomatik (Telegram ID eşleşmesi)", "Admin panelinde can_use_telegram=true ve telegram_user_id dolu olmalı"], true),
      ]),
      space(),

      h2("7.2 Portal Kullanıcısını Telegram'a Bağlama"),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [new TextRun({ text: "Müşteri Telegram'da @BotAdınız'a mesaj atar ve kendi Telegram ID'sini öğrenir (userinfobot ile)", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [new TextRun({ text: "Admin paneli → Kullanıcılar → 'Telegram ID' alanına bu numarayı gir", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [new TextRun({ text: "'Telegram Bot kullanabilir' tikini işaretle", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [new TextRun({ text: "Müşteri /start yazdığında otomatik tanınır, şifre sorulmaz", size: 22, font: "Arial" })] }),
      space(),

      h2("7.3 Telegram Conversation States"),
      twoColTable([
        tableHeader(["State", "Açıklama"]),
        tableRow(["AUTH_USERNAME", "Kullanıcı adı bekleniyor (bot_users akışı)"], false),
        tableRow(["AUTH_PASSWORD", "Şifre bekleniyor (bot_users akışı)"], true),
        tableRow(["COLLECTING", "Fotoğraf/ses/metin bekleniyor"], false),
        tableRow(["ASKING_DOMAIN_PREF", "Domain tercihi bekleniyor"], true),
        tableRow(["CHANGE_SELECT_PROJECT", "Değişiklik için proje seçimi"], false),
        tableRow(["CHANGE_DESCRIBE", "Değişiklik açıklaması bekleniyor"], true),
      ]),
      space(),
      pageBreak(),

      // ══ 8. DEPLOY ═══════════════════════════════════════════════════════════
      h1("8. Deployment Kılavuzu"),

      h2("8.1 Portal (Vercel)"),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [new TextRun({ text: "GitHub reposunu Vercel'e bağlayın (Root Directory: portal)", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [new TextRun({ text: "Vercel → Settings → Environment Variables → Tüm değişkenleri ekleyin (Bölüm 4.1)", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [new TextRun({ text: "Domain: restaurantdeutschland.de'yi Vercel projesine ekleyin", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [new TextRun({ text: "Admin hesabı oluşturun: node scripts/create-admin.mjs", size: 22, font: "Arial" })] }),
      space(),

      h2("8.2 Python (Yerel PC veya Hetzner VPS)"),
      codeBlock([
        "# 1. Bağımlılıkları yükle",
        "pip install -r requirements.txt",
        "",
        "# 2. .env dosyasını oluştur (Bölüm 4.2'deki değişkenleri ekle)",
        "",
        "# 3. Telegram botu başlat",
        "python main.py",
        "",
        "# 4. Webhook server'ı başlat (ayrı terminal)",
        "python webhook_server.py",
        "",
        "# Hetzner'de arka planda çalıştırma (screen veya systemd)",
        "screen -S bot     → python main.py",
        "screen -S webhook → python webhook_server.py",
      ]),
      space(),

      h2("8.3 Hetzner'e Taşıma"),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [new TextRun({ text: "Hetzner Cloud → Yeni Sunucu → CX22 (4 EUR/ay, Berlin, Ubuntu 24.04)", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [new TextRun({ text: "SSH ile bağlan → Python 3.12 + pip kur", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [new TextRun({ text: "GitHub reposunu klonla veya SCP ile dosyaları aktar", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [new TextRun({ text: "Vercel'deki PIPELINE_WEBHOOK_URL'yi sunucu IP'siyle güncelle: http://SUNUCU_IP:8090", size: 22, font: "Arial" })] }),
      new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { before: 40, after: 40 }, children: [new TextRun({ text: "Güvenlik duvarı: 8090 portunu açık bırakın (veya Nginx reverse proxy kullanın)", size: 22, font: "Arial" })] }),
      space(),
      pageBreak(),

      // ══ 9. SIK YAPILAN İŞLEMLER ════════════════════════════════════════════
      h1("9. Sık Yapılan İşlemler"),

      h2("9.1 Yeni Müşteri Ekleme"),
      bullet("Yöntem A (Kendi kaydı): Admin → Ayarlar → 'Kullanıcı kaydına izin ver'i aç → Müşteri /register'dan kayıt olur → Admin 'PayPal ile Site' tikini açar"),
      bullet("Yöntem B (Admin oluşturur): Admin → Kullanıcılar → + Kullanıcı ekle → E-posta + şifre + 'PayPal ile Site' işaretle"),
      space(),

      h2("9.2 Müşteri Site Oluşturdu, Pipeline Nasıl Başlatılır?"),
      bullet("Admin → Siteler sayfasına git"),
      bullet("Durum sütununda 'form_submitted' olan projeyi bul"),
      bullet("'▶ Pipeline Başlat' butonuna tıkla → webhook_server.py çalışıyorsa otomatik başlar"),
      bullet("Proje durumu 'pipeline_queued' → 'in_progress' → 'done' şeklinde güncellenir"),
      space(),

      h2("9.3 Yeni Fiyat Planı Ekleme/Değiştirme"),
      bullet("Admin → Fiyatlar → Mevcut planı düzenle veya + ekle"),
      bullet("Supabase pricing_plans tablosunu doğrudan güncelleme de mümkün"),
      bullet("Domain ek ücreti (+25 EUR/yıl) hardcoded: portal/src/app/dashboard/NewSiteFlow.js → const DOMAIN_FEE = 25"),
      space(),

      h2("9.4 Yeni Template Ekleme"),
      bullet("models/template_catalog.py → TEMPLATE_CATALOG ve TEMPLATE_ORDER'a ekle"),
      bullet("templates/ klasörüne ilgili HTML/CSS dosyalarını ekle"),
      bullet("run_from_portal() metodundaki type_default mapping'ini güncelle (gerekirse)"),
      space(),

      h2("9.5 Yıllık Yenileme İzleme"),
      bullet("Admin → Faturalar → Durum filtresi 'Bekliyor'a getir → Vade tarihi geçen kayıtları gör"),
      bullet("Müşteri 60 gün içinde dashboard'ında otomatik uyarı banner görür"),
      bullet("Ödeme yapılmazsa site devre dışı bırakma şu an manuel: Admin → Siteler → projeyi güncelle"),
      space(),

      h2("9.6 Portalı Yeniden Deploy Etme"),
      codeBlock([
        "cd portal",
        "git add -A",
        "git commit -m 'Degisiklik açiklamasi'",
        "git push",
        "# Vercel otomatik deploy eder (~1-2 dk)",
        "",
        "# Deploy olmazsa boş commit:",
        "git commit --allow-empty -m 'force redeploy'",
        "git push",
      ]),
      space(),
      pageBreak(),

      // ══ 10. SORUN GİDERME ═══════════════════════════════════════════════════
      h1("10. Sorun Giderme"),

      h2("10.1 Sık Karşılaşılan Hatalar"),
      twoColTable([
        tableHeader(["Hata", "Neden", "Çözüm"]),
        tableRow(["'PayPal yüklenemedi'", "NEXT_PUBLIC_PAYPAL_CLIENT_ID eksik", "Vercel → Env Variables'a NEXT_PUBLIC_PAYPAL_CLIENT_ID ekle, redeploy"], false),
        tableRow(["'Unexpected end of JSON input' (PayPal)", "PAYPAL_CLIENT_ID veya PAYPAL_SECRET eksik", "Vercel'e server-side değişkenleri ekle"], true),
        tableRow(["Dashboard dil seçeneği yok", "Server component useLang() kullanamaz", "Sayfanın DashboardFull.js (client) kullandığından emin ol"], false),
        tableRow(["Pipeline Başlat → 502 Hata", "Python webhook server kapalı veya PIPELINE_WEBHOOK_URL yanlış", "Python'da webhook_server.py'nin çalıştığını kontrol et, URL'yi kontrol et"], true),
        tableRow(["Supabase 'column does not exist'", "Yeni kolon eklenmemiş", "Bölüm 3.5'teki SQL komutlarını Supabase'de çalıştır"], false),
        tableRow(["Edge Runtime bcryptjs uyarısı", "bcryptjs middleware'de kullanılamaz", "Şifre işlemleri sadece src/lib/password.js'de olmalı (Node runtime)"], true),
        tableRow(["'Site Oluşturma izniniz yok'", "can_self_create=false", "Admin → Kullanıcılar → kullanıcının 'PayPal ile Site' tikini aç"], false),
        tableRow(["Telegram bot tanımıyor", "telegram_user_id eksik veya can_use_telegram=false", "Admin → Kullanıcılar → Telegram ID gir + 'Telegram Bot' tikini aç"], true),
      ], [2800, 2800, 3600]),
      space(),

      h2("10.2 Log Kontrol"),
      codeBlock([
        "# Vercel logs (portal)",
        "Vercel Dashboard → Proje → Functions → Logs",
        "",
        "# Python webhook server logs",
        "python webhook_server.py   # Terminalde direkt görüntülenir",
        "",
        "# Telegram bot logs",
        "python main.py   # Terminalde direkt görüntülenir",
        "",
        "# Supabase logs",
        "Supabase → Logs → API / PostgreSQL",
      ]),
      space(),

      h2("10.3 Veritabanı Hızlı Kontrol"),
      codeBlock([
        "-- Bekleyen projeleri göster",
        "SELECT project_id, restaurant_name, status, current_step, created_at",
        "FROM restaurant_projects",
        "WHERE current_step IN ('payment_confirmed','form_submitted','pipeline_queued')",
        "ORDER BY created_at DESC;",
        "",
        "-- Vadesi geçmiş faturalar",
        "SELECT br.id, rp.restaurant_name, br.amount, br.due_date",
        "FROM billing_records br",
        "LEFT JOIN restaurant_projects rp ON rp.project_id = br.project_id",
        "WHERE br.status = 'pending' AND br.billing_type = 'annual'",
        "  AND br.due_date < NOW()",
        "ORDER BY br.due_date;",
        "",
        "-- Pipeline'ı manuel olarak form_submitted'a al (acil durum)",
        "UPDATE restaurant_projects",
        "SET current_step = 'form_submitted'",
        "WHERE project_id = 'proj_XXX';",
      ]),
      space(),
      pageBreak(),

      // ══ 11. LOGO & MARKA ════════════════════════════════════════════════════
      h1("11. Logo & Marka Sistemi"),

      h2("11.1 Logo Kullanımı"),
      p("Logo, src/components/Logo.js dosyasında SVG olarak tanımlıdır. Üç prop alır:"),
      twoColTable([
        tableHeader(["Prop", "Tip", "Varsayılan", "Açıklama"]),
        tableRow(["size", "number", "40", "Pixel boyutu (hem genişlik hem yükseklik)"], false),
        tableRow(["showText", "boolean", "true", "Sektör etiketi ve 'Deutschland' yazısını göster/gizle"], true),
        tableRow(["sector", "string", "'RESTAURANT'", "Sektör etiketi: RESTAURANT, FRISEUR, vb."], false),
      ], [1800, 1500, 2000, 3900]),
      space(),

      codeBlock([
        "// Kullanım örnekleri:",
        "<Logo size={32} showText={true} />          // Tam logo, header",
        "<Logo size={44} showText={true} />          // Büyük, login sayfası",
        "<Logo size={24} showText={false} />         // Sadece ikon",
        "<Logo size={40} sector='FRISEUR' />         // Farklı sektör",
      ]),
      space(),

      h2("11.2 Renk Paleti"),
      twoColTable([
        tableHeader(["İsim", "Tailwind Sınıfı", "Hex", "Kullanım"]),
        tableRow(["Accent (Turuncu)", "bg-accent / text-accent", "#E84C1E", "Butonlar, vurgular, logo"], false),
        tableRow(["Accent Dark", "bg-accentdark", "#C73D14", "Hover durumu"], true),
        tableRow(["Ink (Koyu)", "text-ink", "#1A1A1A", "Ana metin"], false),
        tableRow(["Slate (Gri)", "text-slate", "#666666", "İkincil metin, placeholders"], true),
        tableRow(["Cream (Krem)", "bg-cream", "#F9F6F1", "Sayfa arka planı"], false),
      ]),
      space(),
      pageBreak(),

      // ══ 12. GELİŞTİRME NOTLARI ══════════════════════════════════════════════
      h1("12. Geliştirme Notları"),

      h2("12.1 Mimari Kararlar"),
      bullet("Session cookie'si bcryptjs içermez — Edge Runtime uyumluluğu için HMAC-SHA256 kullanılır"),
      bullet("Supabase erişimi service_role key ile PostgREST REST API üzerinden yapılır (Supabase JS SDK portal'da kullanılmaz — Edge uyumu için)"),
      bullet("LangProvider client component'dir, server component'lerde useLang() kullanılamaz — bu nedenle dashboard server+client wrapper pattern'i vardır"),
      bullet("PayPal SDK browser'a NEXT_PUBLIC_ değişkeniyle, API işlemleri server-side gizli key'le yapılır"),
      bullet("Domain önerisi client-side üretilir (5 .de pattern) — API çağrısı gerekmez, hızlı UX"),
      space(),

      h2("12.2 Yeni API Route Eklerken"),
      codeBlock([
        "// Genel yapı:",
        "import { getSession } from '@/lib/session';",
        "import { sb } from '@/lib/db';",
        "",
        "export async function POST(req) {",
        "  const session = await getSession();",
        "  if (!session) return Response.json({ error: 'Giriş yapın.' }, { status: 401 });",
        "",
        "  // Admin kontrolü gerekiyorsa:",
        "  if (session.role !== 'admin') return Response.json({ error: 'Yetkisiz.' }, { status: 403 });",
        "",
        "  const body = await req.json();",
        "  // ... işlem ...",
        "  return Response.json({ ok: true });",
        "}",
      ]),
      space(),

      h2("12.3 Yeni Sayfa Eklerken (Çok Dil)"),
      codeBlock([
        "// Client component:",
        "'use client';",
        "import { useLang } from '@/lib/i18n';",
        "",
        "export default function YeniSayfa() {",
        "  const { tx, lang } = useLang();",
        "  return <h1>{tx.yeni_anahtar}</h1>;",
        "}",
        "",
        "// Server component'ten client'a geçiş gerekirse:",
        "// page.js → server (veri çeker)",
        "// PageClient.js → client (tx kullanır)",
      ]),
      space(),

      infoBox("ÖNEMLİ HATIRLATMA: Yeni Supabase kolonları ekledikten sonra, o kolonları kullanan API route'larının select sorgularını da güncellemeyi unutmayın.", ACCENT_LIGHT, ACCENT),
      space(),

      h2("12.4 Faz 3 Sonrası Yapılabilecekler"),
      bullet("Fotoğraf yükleme: Supabase Storage bucket + portal form'a upload alanı"),
      bullet("Otomatik yenileme hatırlatması: Cron job ile vadesi yaklaşan faturalar için e-posta/Telegram"),
      bullet("Müşteri site önizleme: Pipeline tamamlanmadan önce şablon önizlemesi"),
      bullet("Partner sistemi: Alt bayiler, komisyon yönetimi (models/state.py'de partner_telegram_id alanı mevcut)"),
      bullet("SMS bildirimleri: Twilio veya Vonage entegrasyonu"),
      bullet("Çoklu dil site desteği: DE/TR/EN site üretimi (ContentAgent'ta language parametresi)"),

      space(),
      space(),

      // Son satır
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 400 },
        border: { top: { style: BorderStyle.SINGLE, size: 4, color: BORDER_COLOR } },
        children: [new TextRun({ text: "Bu doküman RestaurantAI projesinin canlı durumunu yansıtmaktadır. Haziran 2026.", size: 18, color: TEXT_GRAY, font: "Arial", italics: true })],
      }),
    ],
  }],
});

Packer.toBuffer(doc).then((buffer) => {
  fs.writeFileSync("RestaurantAI_Dokumantasyon.docx", buffer);
  console.log("✅ Doküman oluşturuldu: RestaurantAI_Dokumantasyon.docx");
});

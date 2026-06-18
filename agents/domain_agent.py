"""
Agent 5 — Domain Agent
Görev: Namecheap API ile domain müsaitliği kontrol, satın alma, DNS yapılandırma.
Müsait değilse alternatifler üret ve kullanıcıdan seçim iste.
"""

import logging
import re
import xml.etree.ElementTree as ET
from urllib.parse import quote

import httpx

from models.state import RestaurantProject, DomainOption
from utils.slug import slugify

logger = logging.getLogger(__name__)

VERCEL_NAMESERVERS = ["ns1.vercel-dns.com", "ns2.vercel-dns.com"]

# Kullanıcının önerilen subdomain'i kabul ettiğini belirten cevaplar
SUBDOMAIN_ACCEPT_WORDS = {"evet", "ok", "okay", "tamam", "olur", "kabul", "yes"}


class DomainAgent:
    def __init__(self, api_user: str, api_key: str, client_ip: str, api_url: str, base_domain: str = ""):
        self.api_user = api_user
        self.api_key = api_key
        self.client_ip = client_ip
        self.api_url = api_url
        self.base_domain = base_domain

    def _base_params(self) -> dict:
        return {
            "ApiUser": self.api_user,
            "ApiKey": self.api_key,
            "UserName": self.api_user,
            "ClientIp": self.client_ip,
        }

    async def _get_public_ip(self) -> str:
        """Şu anki genel (public) IP adresini öğrenir.

        Ev internetlerinde IP değişebilir; Namecheap whitelist'i ile
        uyuşmazsa API çağrıları reddedilir. Servis ulaşılamazsa boş
        string döner ve kontrol atlanır.
        """
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get("https://api.ipify.org")
                response.raise_for_status()
                return response.text.strip()
        except Exception:
            return ""

    def _slugify(self, restaurant_name: str) -> str:
        """Restoran adını ASCII, DNS-uyumlu bir slug'a çevirir (utils.slug)."""
        return slugify(restaurant_name, max_length=30)

    def _generate_subdomain(self, restaurant_name: str) -> str:
        """Restoran adından, kendi base domain'in altında ücretsiz subdomain üretir."""
        slug = self._slugify(restaurant_name)
        return f"{slug}.{self.base_domain}"

    def _next_slug_suffix(self, slug: str) -> str:
        """'pizza-roma' -> 'pizza-roma-2', 'pizza-roma-2' -> 'pizza-roma-3'."""
        match = re.match(r"^(.*)-(\d+)$", slug)
        if match:
            base, num = match.group(1), int(match.group(2))
            return f"{base}-{num + 1}"
        return f"{slug}-2"

    def _slug_from_subdomain(self, subdomain: str) -> str:
        """`{slug}.{base_domain}` adresinden slug kısmını çıkarır."""
        suffix = f".{self.base_domain}"
        if self.base_domain and subdomain.endswith(suffix):
            return subdomain[: -len(suffix)]
        return subdomain.rsplit(".", 1)[0]

    def _generate_domain_candidates(self, restaurant_name: str) -> list[str]:
        """Restoran adından domain adayları üretir."""
        clean = self._slugify(restaurant_name)

        candidates = []
        for ext in [".de", ".com", ".restaurant", ".berlin", ".eu"]:
            candidates.append(f"{clean}{ext}")

        # Kısa versiyonlar
        words = clean.split("-")
        if len(words) > 1:
            short = "-".join(words[:2])
            candidates.append(f"{short}.de")
            candidates.append(f"{short}.com")

        return candidates[:8]

    async def check_availability(self, domains: list[str]) -> list[DomainOption]:
        """Namecheap API ile domain müsaitliğini kontrol eder."""
        domain_list = ",".join(domains)
        params = {**self._base_params(), "Command": "namecheap.domains.check", "DomainList": domain_list}

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(self.api_url, params=params)
            response.raise_for_status()

        root = ET.fromstring(response.text)
        ns = {"nc": "http://api.namecheap.com/xml.response"}
        results = []

        for domain_el in root.findall(".//nc:DomainCheckResult", ns):
            name = domain_el.get("Domain", "")
            available = domain_el.get("Available", "false").lower() == "true"
            price = 0.0
            results.append(DomainOption(name=name, available=available, price_usd=price))

        return results

    async def purchase_domain(self, domain: str, contact_info: dict) -> bool:
        """Namecheap API ile domain satın alır."""
        parts = domain.rsplit(".", 1)
        sld, tld = parts[0], parts[1] if len(parts) == 2 else "de"

        params = {
            **self._base_params(),
            "Command": "namecheap.domains.create",
            "DomainName": domain,
            "Years": "1",
            "RegistrantFirstName": contact_info.get("first_name", "Owner"),
            "RegistrantLastName": contact_info.get("last_name", "Restaurant"),
            "RegistrantAddress1": contact_info.get("address", ""),
            "RegistrantCity": contact_info.get("city", "Berlin"),
            "RegistrantStateProvince": contact_info.get("state", "Berlin"),
            "RegistrantPostalCode": contact_info.get("zip", "10115"),
            "RegistrantCountry": "DE",
            "RegistrantPhone": contact_info.get("phone", "+49.3012345678"),
            "RegistrantEmailAddress": contact_info.get("email", ""),
            "TechFirstName": contact_info.get("first_name", "Owner"),
            "TechLastName": contact_info.get("last_name", "Restaurant"),
            "TechAddress1": contact_info.get("address", ""),
            "TechCity": contact_info.get("city", "Berlin"),
            "TechStateProvince": contact_info.get("state", "Berlin"),
            "TechPostalCode": contact_info.get("zip", "10115"),
            "TechCountry": "DE",
            "TechPhone": contact_info.get("phone", "+49.3012345678"),
            "TechEmailAddress": contact_info.get("email", ""),
            "AdminFirstName": contact_info.get("first_name", "Owner"),
            "AdminLastName": contact_info.get("last_name", "Restaurant"),
            "AdminAddress1": contact_info.get("address", ""),
            "AdminCity": contact_info.get("city", "Berlin"),
            "AdminStateProvince": contact_info.get("state", "Berlin"),
            "AdminPostalCode": contact_info.get("zip", "10115"),
            "AdminCountry": "DE",
            "AdminPhone": contact_info.get("phone", "+49.3012345678"),
            "AdminEmailAddress": contact_info.get("email", ""),
            "Nameservers": ",".join(VERCEL_NAMESERVERS),
        }

        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(self.api_url, data=params)
            response.raise_for_status()

        root = ET.fromstring(response.text)
        status = root.find(".//{http://api.namecheap.com/xml.response}CommandResponse")
        errors = root.findall(".//{http://api.namecheap.com/xml.response}Error")

        if errors:
            for err in errors:
                logger.error(f"Namecheap hatası: {err.text}")
            return False

        logger.info(f"Domain satın alındı: {domain}")
        return True

    async def set_nameservers(self, domain: str) -> bool:
        """Domain'in nameserver'larını Vercel'e yönlendirir."""
        parts = domain.rsplit(".", 1)
        if len(parts) != 2:
            return False
        sld, tld = parts

        params = {
            **self._base_params(),
            "Command": "namecheap.domains.dns.setCustom",
            "SLD": sld,
            "TLD": tld,
            "Nameservers": ",".join(VERCEL_NAMESERVERS),
        }

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(self.api_url, params=params)
            response.raise_for_status()

        logger.info(f"Nameservers ayarlandı: {domain} → Vercel")
        return True

    async def process(self, project: RestaurantProject, db=None) -> RestaurantProject:
        """Ana işlem akışı.

        domain_preference == "subdomain" ise: Namecheap'e hiç gidilmez,
        kendi base domain'in altında ücretsiz bir subdomain atanır.
        `db` verilirse, bu subdomain'in daha önce başka bir restorana
        verilip verilmediği kontrol edilir. Çakışma varsa otomatik bir
        alternatif ATANMAZ — bunun yerine bir alternatif önerilir ve
        proje "waiting_user" durumuna geçer; kullanıcının cevabı
        `process_subdomain_response()` ile işlenir.

        domain_preference == "own_domain" ise: Eğer domain alınmamışsa
        alternatifler sunar ve waiting_user durumuna geçer.
        Kullanıcı seçim yaptıktan sonra process() tekrar çağrılır (purchased_domain dolu).
        """
        project.mark_step("domain_check")

        try:
            # Ücretsiz subdomain tercihi
            if project.domain_preference == "subdomain":
                if not self.base_domain:
                    project.fail("BASE_DOMAIN ayarlanmamış (.env dosyasını kontrol edin).")
                    return project

                candidate = self._generate_subdomain(project.restaurant_name)

                if db is not None and await db.is_domain_taken(candidate, exclude_project_id=project.project_id):
                    slug = self._slug_from_subdomain(candidate)
                    project.desired_domain = f"{self._next_slug_suffix(slug)}.{self.base_domain}"
                    project.status = "waiting_user"
                    project.mark_step("subdomain_conflict")
                    logger.info(f"Subdomain çakışması: {candidate} kullanımda, alternatif önerildi: {project.desired_domain}")
                    return project

                project.purchased_domain = candidate
                project.mark_step("domain_done")
                logger.info(f"Subdomain atandı: {project.purchased_domain}")
                return project

            # Namecheap'e gitmeden önce IP kontrolü — ev internetinde
            # genel IP değişmiş olabilir, whitelist uyuşmazsa API reddeder.
            current_ip = await self._get_public_ip()
            if current_ip and current_ip != self.client_ip:
                project.fail(
                    f"⚠️ Genel IP adresiniz değişmiş: şu an {current_ip}, kayıtlı olan {self.client_ip}. "
                    f"Çözüm: 1) Namecheap → Profile → Tools → API Access → Whitelisted IPs'e "
                    f"{current_ip} adresini ekleyin, 2) .env dosyasında NAMECHEAP_CLIENT_IP={current_ip} "
                    f"yapın ve botu yeniden başlatın."
                )
                return project

            # Kullanıcı zaten seçim yaptıysa direkt satın al
            if project.purchased_domain:
                success = await self.purchase_domain(project.purchased_domain, project.extracted_info)
                if success:
                    await self.set_nameservers(project.purchased_domain)
                    project.mark_step("domain_done")
                else:
                    project.fail(f"Domain satın alınamadı: {project.purchased_domain}")
                return project

            # Domain adaylarını kontrol et
            candidates = self._generate_domain_candidates(project.restaurant_name)
            if project.desired_domain:
                candidates.insert(0, project.desired_domain)

            options = await self.check_availability(candidates)
            project.domain_alternatives = options

            available = [o for o in options if o.available]
            if available:
                # İlk müsait domaini otomatik öner, kullanıcı onayı bekle
                project.desired_domain = available[0].name
                project.status = "waiting_user"
                project.mark_step("domain_awaiting_selection")
            else:
                project.fail("Hiç müsait domain bulunamadı.")

        except Exception as e:
            logger.error(f"Domain Agent hatası: {e}")
            project.fail(str(e))

        return project

    async def process_subdomain_response(self, project: RestaurantProject, user_input: str, db=None) -> RestaurantProject:
        """Subdomain çakışması sonrası kullanıcının cevabını işler.

        Kullanıcı önerilen alternatifi kabul ederse (`SUBDOMAIN_ACCEPT_WORDS`)
        o adres atanır. Aksi halde girdiği metin yeni bir isim olarak kabul
        edilip slugify edilir ve tekrar kontrol edilir. Yeni öneri de
        kullanımdaysa proje tekrar "waiting_user" durumuna döner ve yeni bir
        alternatif önerilir.
        """
        text = user_input.strip()

        if text.lower() in SUBDOMAIN_ACCEPT_WORDS and project.desired_domain:
            candidate = project.desired_domain
        else:
            slug = self._slugify(text)
            candidate = f"{slug}.{self.base_domain}"

        if db is not None and await db.is_domain_taken(candidate, exclude_project_id=project.project_id):
            slug = self._slug_from_subdomain(candidate)
            project.desired_domain = f"{self._next_slug_suffix(slug)}.{self.base_domain}"
            project.status = "waiting_user"
            project.mark_step("subdomain_conflict")
            logger.info(f"Subdomain çakışması (tekrar): {candidate} kullanımda, alternatif önerildi: {project.desired_domain}")
            return project

        project.purchased_domain = candidate
        project.desired_domain = ""
        project.status = "in_progress"
        project.mark_step("domain_done")
        logger.info(f"Subdomain atandı: {project.purchased_domain}")
        return project

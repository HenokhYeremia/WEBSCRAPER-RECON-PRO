import re
from urllib.parse import urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from bs4 import BeautifulSoup

from scraper_network import (
    whois_lookup, dns_records, scan_ports, ssl_audit, PORT_SERVICES
)


COMMON_DIRS = [
    "admin","administrator","login","wp-admin","dashboard","panel",
    "cms","manager","backend","controlpanel","cp",
    "api","api/v1","api/v2","api/v3","v1","v2","graphql",
    "rest","swagger","docs","documentation","openapi.json",
    ".env",".git/config",".git/HEAD",".svn",".hg",".DS_Store",
    "backup","backups","db_backup","database","dump","sql",
    "config","configuration","config.php","settings","conf",
    "robots.txt","sitemap.xml","sitemap","crossdomain.xml",
    "phpinfo.php","info.php","test.php",
    "readme.html","readme","license.txt","changelog","CHANGELOG",
    "wp-content","wp-includes","wp-json","wp-login.php",
    "install","setup","wizard","upgrade","migration",
    "uploads","download","downloads","files","assets",
    "css","js","javascript","scripts","img","images",
    "static","public","private","secure","hidden",
    "temp","tmp","cache","logs","log","error_log",
    "debug","dev","development","staging","test","testing",
    "server-status","server-info","status",
    ".well-known","vendor","node_modules","bower_components",
    "proxy","cgi-bin","cgi","htbin",
    "webdav","owa","exchange","autodiscover",
    "actuator","actuator/health","actuator/info","actuator/env",
    "health","healthcheck","ping","heartbeat",
    "graph","metrics","prometheus","monitoring",
    "webconsole","console","shell","terminal",
    "phpMyAdmin","phpmyadmin","pma","adminer",
    "mail","webmail","roundcube","squirrelmail",
    "forum","community","chat","support","helpdesk",
    "blog","news","media","gallery","portfolio",
    "shop","store","cart","checkout","products","catalog",
    "page","about","contact","team","careers","jobs",
]


SOCIAL_DOMAINS = {
    "facebook.com":"Facebook","twitter.com":"Twitter","x.com":"X (Twitter)",
    "linkedin.com":"LinkedIn","instagram.com":"Instagram",
    "youtube.com":"YouTube","tiktok.com":"TikTok","github.com":"GitHub",
    "wa.me":"WhatsApp","telegram.me":"Telegram","t.me":"Telegram",
    "discord.gg":"Discord","discord.com":"Discord",
    "medium.com":"Medium","reddit.com":"Reddit",
    "pinterest.com":"Pinterest","snapchat.com":"Snapchat",
    "whatsapp.com":"WhatsApp","line.me":"Line",
}


DOC_EXTS = (".pdf",".doc",".docx",".xls",".xlsx",".ppt",".pptx",
            ".zip",".rar",".7z",".tar",".gz",".csv",".xml",".json",
            ".sql",".bak",".env",".log",".conf",".yaml",".yml",
            ".key",".pem",".crt",".cer",".pfx",".p12",".ppk",
            ".rdp",".vnc",".ova",".ovf",".vmdk",".vhdx",
            ".gitignore","Dockerfile","docker-compose.yml",
            ".htaccess","htaccess",".htpasswd",".user.ini",
            "composer.json","package.json","yarn.lock",
            "Gemfile","Gemfile.lock","Podfile","Cartfile",
            "Makefile","CMakeLists.txt","build.gradle",
            "pom.xml","settings.gradle","gradle.properties",
            ".npmrc",".yarnrc",".bowerrc",
            "web.config","app.config","database.yml",
            ".aws","azure","gcp","credentials",
            ".pgpass","my.cnf","my.ini",
)

PHONE_PATTERNS = [
    re.compile(r'(?:\+?62[\s-]?|0)(?:\d[\s-]?){8,15}'),
    re.compile(r'\+?1[\s-]?\d{3}[\s-]?\d{3}[\s-]?\d{4}'),
    re.compile(r'\+\d{1,3}[\s-]?\d{1,4}[\s-]?\d{3,4}[\s-]?\d{3,4}'),
    re.compile(r'\(\d{3}\)\s*\d{3}[\s-]?\d{4}'),
    re.compile(r'\d{3}[\s-]\d{4}[\s-]\d{4,5}'),
]

EMAIL_PATTERN = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')

CVE_MAP = {
    "WordPress": ["CVE-2024-XXXX (check version)", "Known plugin vulnerabilities"],
    "jQuery": ["CVE-2020-11023 (XSS in versions <3.5.0)", "CVE-2020-11022 (XSS)"],
    "Laravel": ["CVE-2024-XXXX (check version)", "Debug mode info disclosure"],
    "Apache": ["CVE-2023-25690 (HTTP request smuggling)", "CVE-2023-27522"],
    "nginx": ["CVE-2023-44487 (HTTP/2 rapid reset)", "CVE-2024-24989 (HTTP/2)"],
    "IIS": ["CVE-2023-36434 (RCE)", "CVE-2023-38182 (EoP)"],
    "PHP": ["CVE-2023-3824 (SQLi via PDO)", "CVE-2023-3247 (XXE)"],
    "OpenSSL": ["CVE-2023-38182 (buffer overread)", "CVE-2024-0727 (DoS)"],
    "MySQL": ["CVE-2023-22102 (DoS)", "CVE-2023-22084 (PrivEsc)"],
    "PostgreSQL": ["CVE-2024-XXXX (check version)"],
    "Redis": ["CVE-2023-41056 (ACL bypass)", "CVE-2022-35951 (code exec)"],
    "Drupal": ["CVE-2024-XXXX (check version)", "Known plugin vulnerabilities"],
    "Joomla": ["CVE-2024-XXXX (check version)"],
}


def _full_text(el):
    """Get ALL text including child elements, no stripping."""
    return el.get_text(strip=False)


# The recon phases are designed to be attached to WebScraper instances.
# They expect `self` to have: _add(d, cat, typ, val, extra) and session, timeout, etc.

class ReconMixin:
    """Mixin that provides scrape_auto and all _phase_* methods."""

    def scrape_auto(self, url: str):
        d = []
        self._seen_phones = set()
        self._seen_emails = set()
        self._tech_stack = []

        parsed = urlparse(url)
        domain = parsed.netloc.replace("www.", "")
        host = parsed.netloc
        base = f"{parsed.scheme}://{parsed.netloc}"

        # Fetch
        try:
            resp = self.session.get(url, timeout=self.timeout)
            resp.raise_for_status()
            resp.encoding = resp.apparent_encoding
            html = resp.text
            soup = BeautifulSoup(html, "html.parser")
            headers = dict(resp.headers)
        except Exception as e:
            result = self._make_result(url)
            result.error = f"Request failed: {e}"
            self._run_offline(d, domain, host, base)
            result.data = d
            result.total_items = len(d)
            return result

        all_links = self._gather_links(soup, url)
        _ = all_links  # used by phases

        # Run 14 phases
        self._p1_page(d, soup)
        self._p2_tech(d, soup, html, headers)
        self._p3_content(d, soup)
        self._p4_links(d, soup, url, base, all_links)
        self._p5_contacts(d, soup)
        self._p6_social(d, soup, html, all_links)
        self._p7_forms(d, soup)
        self._p8_api(d, soup, html, all_links, base)
        self._p9_hidden(d, html, soup, base)
        self._p10_network(d, host, domain, base, headers)
        self._p11_dirs(d, base)
        self._p12_ssl(d, host)
        self._p13_vuln(d, headers, url)
        self._p14_dork(d, domain, url)

        # Summary
        cats = {}
        for item in d:
            cats[item["category"]] = cats.get(item["category"], 0) + 1
        summary = " | ".join(f"{k}: {v}" for k, v in sorted(cats.items()))
        self._add(d, "Summary", "Phases", summary)

        result = self._make_result(url)
        result.data = d
        result.total_items = len([x for x in d if x["category"] != "Summary"])
        return result

    def _make_result(self, url):
        from scraper_core import ScrapeResult
        return ScrapeResult(url=url)

    def _gather_links(self, soup, url):
        links = []
        seen = set()
        for el in soup.select("a[href]"):
            href = el.get("href", "").strip()
            if href and not href.startswith("#") and not href.startswith("javascript:"):
                abs_ = urljoin(url, href)
                if abs_ not in seen:
                    seen.add(abs_)
                    links.append(abs_)
        return links

    # ────────────── PHASE 1: Page Intelligence ──────────────
    def _p1_page(self, d, soup):
        if soup.title and soup.title.get_text(strip=True):
            self._add(d, "Page Intelligence", "Title", soup.title.get_text(strip=True))
        for name in ("description","keywords","author","robots","viewport"):
            m = soup.select_one(f"meta[name='{name}']")
            if m and m.get("content"):
                self._add(d, "Page Intelligence", f"Meta:{name}", m["content"].strip())
        for prop in ("title","description","site_name","type","url","image","locale"):
            m = soup.select_one(f"meta[property='og:{prop}']")
            if m and m.get("content"):
                self._add(d, "Page Intelligence", f"OG:{prop}", m["content"].strip())
        for name in ("twitter:card","twitter:site","twitter:title","twitter:description","twitter:image"):
            m = soup.select_one(f"meta[name='{name}']")
            if m and m.get("content"):
                self._add(d, "Page Intelligence", name, m["content"].strip())
        for m in soup.select("meta[charset]"):
            self._add(d, "Page Intelligence", "Charset", m.get("charset",""))
        for link in soup.select("link[rel='canonical']"):
            if link.get("href"):
                self._add(d, "Page Intelligence", "Canonical", link["href"])
        for link in soup.select("link[rel='icon'], link[rel='shortcut icon'], link[rel='apple-touch-icon']"):
            if link.get("href"):
                self._add(d, "Page Intelligence", "Icon", link["href"])
        if soup.html and soup.html.get("lang"):
            self._add(d, "Page Intelligence", "Language", soup.html["lang"])
        # JSON-LD structured data
        for script in soup.select("script[type='application/ld+json']"):
            if script.string:
                self._add(d, "Page Intelligence", "JSON-LD", script.string.strip()[:500])

    # ────────────── PHASE 2: Technology Stack ──────────────
    def _p2_tech(self, d, soup, html, headers):
        gen = soup.select_one("meta[name='generator']")
        if gen and gen.get("content"):
            self._add(d, "Technology Stack", "CMS/Generator", gen["content"].strip())
            self._tech_stack.append(gen["content"].strip())

        for h in ("Server","X-Powered-By","X-AspNet-Version","X-AspNetMvc-Version"):
            if h in headers:
                self._add(d, "Technology Stack", h, headers[h])
                self._tech_stack.append(f"{h}: {headers[h]}")

        checks = {
            "WordPress":["wp-content","wp-includes","wp-json"],
            "Joomla":["com_content","com_modules","/joomla/"],
            "Drupal":["drupal.js","/sites/default/","Drupal.settings"],
            "Shopify":["myshopify.com","/cdn/shop/","shopify"],
            "Laravel":["laravel_session","XSRF-TOKEN","Laravel"],
            "React":["__NEXT_DATA__","react-root","react-dom","create-react-app"],
            "Vue.js":["vuejs","vue.js","vue-router","nuxt"],
            "Angular":["ng-app","ng-controller","angular.js"],
            "jQuery":["jquery","jQuery"],
            "Bootstrap":["bootstrap","bootstrap.min"],
            "Tailwind CSS":["tailwindcss","tailwind"],
            "FontAwesome":["fontawesome","font-awesome","fa-"],
            "Google Analytics":["gtag","google-analytics","ga("],
            "Cloudflare":["cloudflare","__cfduid"],
        }
        hl = html.lower()
        for tech, indicators in checks.items():
            for ind in indicators:
                if ind.lower() in hl:
                    self._add(d, "Technology Stack", "Detected", tech, f"via: {ind}")
                    self._tech_stack.append(tech)
                    break

        for set_cookie in headers.get("Set-Cookie","").split("\n"):
            for name in ("PHPSESSID","JSESSIONID","ASP.NET_SessionId","laravel_session","XSRF-TOKEN"):
                if name in set_cookie:
                    self._add(d, "Technology Stack", "Cookie", name)

        for script in soup.select("script[src]"):
            src = script["src"].lower()
            for lib in ("jquery","vue","react","angular","bootstrap","moment","lodash","chart","d3."):
                if lib in src:
                    ver_match = re.search(r'(?:' + lib + r'[.-]?)(\d+\.\d+\.\d+)', src)
                    ver = f" v{ver_match.group(1)}" if ver_match else ""
                    self._add(d, "Technology Stack", f"JS Lib", f"{lib}{ver}", src)
                    break

    # ────────────── PHASE 3: Content Extraction (NO FILTERS) ──────────────
    def _p3_content(self, d, soup):
        """Extract ALL text content — no length filters, no element removal."""
        for h_tag in ("h1","h2","h3","h4","h5","h6"):
            for el in soup.select(h_tag):
                t = el.get_text(strip=False).strip()
                if t:
                    self._add(d, "Content Extraction", h_tag, t)

        for el in soup.select("p"):
            t = el.get_text(strip=False).strip()
            if t:
                self._add(d, "Content Extraction", "p", t)

        for el in soup.select("li"):
            t = el.get_text(strip=False).strip()
            if t:
                self._add(d, "Content Extraction", "li", t)

        for el in soup.select("div > span, div > strong, div > b, div > em, div > i"):
            t = el.get_text(strip=False).strip()
            if t and len(t) > 2:
                self._add(d, "Content Extraction", el.name, t)

        for el in soup.select("blockquote"):
            t = el.get_text(strip=False).strip()
            if t:
                self._add(d, "Content Extraction", "blockquote", t)

        for el in soup.select("pre, code"):
            t = el.get_text(strip=False).strip()
            if t:
                self._add(d, "Content Extraction", el.name, t[:500])

        # th/td content from all tables
        for el in soup.select("th, td"):
            t = el.get_text(strip=False).strip()
            if t:
                self._add(d, "Content Extraction", el.name, t)

        # Section/article summaries
        for el in soup.select("section, article"):
            t = el.get_text(strip=False).strip()
            if t and len(t) > 20:
                self._add(d, "Content Extraction", el.name, t[:500])

        # Div content that's substantial
        for el in soup.select("div"):
            t = el.get_text(strip=False).strip()
            if t and len(t) > 50 and t not in [x["value"] for x in d if x["category"]=="Content Extraction"]:
                self._add(d, "Content Extraction", "div", t[:500])

        # Table structure detection
        for i, table in enumerate(soup.select("table")):
            rows = table.select("tr")
            if rows:
                cols = len(rows[0].select("td,th"))
                self._add(d, "Content Extraction", f"table#{i}", f"{len(rows)} rows x {cols} cols")

    # ────────────── PHASE 4: Link & Asset Discovery ──────────────
    def _p4_links(self, d, soup, url, base, all_links):
        self._add(d, "Link Discovery", "Total Links", str(len(all_links)))

        for el in soup.select("a[href]"):
            href = el.get("href", "").strip()
            if href and not href.startswith("#") and not href.startswith("javascript:"):
                abs_ = urljoin(url, href)
                text = el.get_text(strip=False).strip()[:300] or "(link)"
                rel = el.get("rel", "")
                target = el.get("target", "")
                extra = abs_
                if rel:
                    extra += f" [rel:{rel}]"
                if target:
                    extra += f" [target:{target}]"
                self._add(d, "Link Discovery", "a", text, extra)

        # All images
        for el in soup.select("img[src]"):
            src = urljoin(url, el.get("src", "").strip())
            alt = el.get("alt", "").strip() or "(no alt)"
            title = el.get("title", "")
            self._add(d, "Asset Discovery", "Image", f"{alt} {title}".strip(), src)

        # All scripts
        for el in soup.select("script[src]"):
            src = urljoin(url, el.get("src", "").strip())
            self._add(d, "Asset Discovery", "JavaScript", src.rsplit("/",1)[-1], src)

        # All stylesheets
        for el in soup.select("link[rel='stylesheet']"):
            href = urljoin(url, el.get("href", "").strip())
            self._add(d, "Asset Discovery", "CSS", href.rsplit("/",1)[-1], href)

        # Media (video, audio)
        for el in soup.select("video source[src], audio source[src], video[src], audio[src]"):
            src = urljoin(url, el.get("src","").strip() or el.parent.get("src","").strip())
            self._add(d, "Asset Discovery", "Media", src.rsplit("/",1)[-1], src)

        # Iframes
        for el in soup.select("iframe[src]"):
            src = urljoin(url, el.get("src","").strip())
            self._add(d, "Asset Discovery", "IFrame", el.get("title","") or "(no title)", src)

        # Embeds
        for el in soup.select("embed[src], object[data]"):
            src = urljoin(url, el.get("src","") or el.get("data",""))
            self._add(d, "Asset Discovery", "Embed", src.rsplit("/",1)[-1], src)

        # Documents
        seen_files = set()
        for link in all_links:
            for ext in DOC_EXTS:
                if link.lower().endswith(ext):
                    if link not in seen_files:
                        seen_files.add(link)
                        self._add(d, "Asset Discovery", f"File:{ext[1:]}", link.rsplit("/",1)[-1], link)
                    break

    # ────────────── PHASE 5: Contact Intelligence ──────────────
    def _p5_contacts(self, d, soup):
        # Phone from tel: links
        for el in soup.select("a[href^='tel:'], a[href*='callto'], a[href*='phone']"):
            href = el.get("href","")
            num = href.replace("tel:","").replace("callto:","").split("?")[0].strip()
            if num and num not in self._seen_phones:
                self._seen_phones.add(num)
                self._add(d, "Contact Intelligence", "Phone (tel:)", num)

        # Phone from text in any element
        for el in soup.find_all(string=True):
            text = el.strip()
            for pat in PHONE_PATTERNS:
                for m in pat.finditer(text):
                    num = m.group().strip()
                    if num not in self._seen_phones:
                        self._seen_phones.add(num)
                        self._add(d, "Contact Intelligence", "Phone (text)", num)

        # Email from mailto:
        for el in soup.select("a[href^='mailto:']"):
            href = el.get("href","")
            email = href.replace("mailto:","").split("?")[0].strip()
            if email and email not in self._seen_emails:
                self._seen_emails.add(email)
                self._add(d, "Contact Intelligence", "Email (mailto)", email)

        # Email from text anywhere
        for el in soup.find_all(string=True):
            text = el.strip()
            for m in EMAIL_PATTERN.finditer(text):
                email = m.group().strip()
                if email not in self._seen_emails:
                    self._seen_emails.add(email)
                    self._add(d, "Contact Intelligence", "Email (text)", email)

        # Physical addresses (basic pattern)
        addr_pat = re.compile(r'(?:Jl\.|Jalan|JL|Gang|Komplek|Perum|Perumahan)\s[^\n]{10,100}', re.IGNORECASE)
        for el in soup.find_all(string=True):
            text = el.strip()
            for m in addr_pat.finditer(text):
                addr = m.group().strip()
                if len(addr) > 10:
                    self._add(d, "Contact Intelligence", "Address", addr[:200])

        # Social media in contact context
        for link in soup.select("a[href]"):
            href = link.get("href","").lower()
            for domain, platform in SOCIAL_DOMAINS.items():
                if domain in href:
                    text = link.get_text(strip=True) or href
                    self._add(d, "Social Media Intelligence", platform, text, href)
                    break

    # ────────────── PHASE 6: Username Harvesting ──────────────
    def _p6_social(self, d, soup, html, all_links):
        usernames = set()
        for m in re.finditer(r'@(\w{3,40})', html):
            u = m.group(1)
            if not u.isdigit() and u not in ("com","id","go","or","ac","sch","web","net","org","co"):
                usernames.add(u)

        for sel in (".username",".user",".profile-name",".author","[class*='user']",
                    "[id*='user']","[class*='author']","[id*='author']",
                    "[class*='profile']","[class*='account']"):
            for el in soup.select(sel):
                t = el.get_text(strip=True)
                if t and len(t) > 2:
                    usernames.add(t)

        for u in sorted(usernames)[:100]:
            self._add(d, "Username Harvesting", "Username", u)

    # ────────────── PHASE 7: Form & Auth Analysis ──────────────
    def _p7_forms(self, d, soup):
        for i, form in enumerate(soup.select("form")):
            action = form.get("action","").strip() or "(current page)"
            method = form.get("method","get").upper()
            inputs = form.select("input,select,textarea")
            input_names = [inp.get("name","") for inp in inputs if inp.get("name")]
            has_password = any(inp.get("type")=="password" for inp in inputs)
            has_csrf = any(inp.get("name","").lower() in ("csrf","_token","csrf_token","__csrf","token","authenticity_token","_csrf") for inp in inputs)
            has_file = any(inp.get("type")=="file" for inp in inputs)
            has_email_type = any(inp.get("type")=="email" for inp in inputs)
            hidden = [inp.get("name","") for inp in inputs if inp.get("type")=="hidden" and inp.get("name")]

            self._add(d, "Form Analysis", f"Form #{i}", f"action={action} method={method} {len(inputs)} inputs")

            for inp in inputs:
                name = inp.get("name","")
                typ = inp.get("type","text")
                if name:
                    self._add(d, "Form Analysis", f"input:{typ}", name)

            if has_password:
                self._add(d, "Credential Attack Surface", "Login Form",
                          f"Action: {action} | Method: {method}")
                if has_email_type:
                    self._add(d, "Credential Attack Surface", "Email Login",
                              "Login uses email (password spraying target)")
                if not has_csrf:
                    self._add(d, "Credential Attack Surface", "No CSRF Token",
                              f"Form #{i} → CSRF vulnerability")
                if hidden:
                    self._add(d, "Credential Attack Surface", "Hidden Fields",
                              f"{hidden} (check for manipulation)")

            if has_file:
                self._add(d, "Credential Attack Surface", "File Upload",
                          f"Action: {action} → potential RCE/LFI")

            if any("forgot" in inp.get("name","").lower() or "forgot" in action.lower() for inp in inputs):
                self._add(d, "Credential Attack Surface", "Forgot Password",
                          f"Action: {action} → user enumeration")

            if any(inp.get("name","").lower() in ("password_confirmation","password2","confirm_password") for inp in inputs):
                self._add(d, "Credential Attack Surface", "Registration Form",
                          f"Action: {action} → potential user enumeration")

    # ────────────── PHASE 8: API & Endpoint Discovery ──────────────
    def _p8_api(self, d, soup, html, all_links, base):
        api_pats = [r'/api/',r'/v\d+/',r'/graphql',r'/rest/',r'/endpoint',r'/webhook',
                    r'\.json',r'\.xml',r'/rpc',r'/soap',r'/odata',r'/swagger',
                    r'/openapi',r'/docs/',r'/callback',r'/webhook']
        seen = set()
        for link in all_links:
            for pat in api_pats:
                if re.search(pat, link) and link not in seen:
                    seen.add(link)
                    self._add(d, "API Endpoint Discovery", "Endpoint", link)
                    break

        for script in soup.select("script"):
            if script.string:
                for m in re.finditer(r'["\'](/[a-zA-Z0-9_/.-]*(?:api|v\d|rest|graphql|rpc|soap|swagger|openapi|webhook|callback)[a-zA-Z0-9_/.-]*)["\']', script.string):
                    api_url = urljoin(base, m.group(1))
                    if api_url not in seen:
                        seen.add(api_url)
                        self._add(d, "API Endpoint Discovery", "JS Route", m.group(1), "inline script")

        for m in re.finditer(r'"endpoint"\s*:\s*"([^"]+)"', html):
            self._add(d, "API Endpoint Discovery", "JSON Endpoint", m.group(1))

        # Detect RESTful patterns in links
        rest_pat = re.compile(r'/(?:users|posts|products|items|orders|customers|articles|pages|api)/(\d+|[\w-]+)')
        for link in all_links:
            m = rest_pat.search(link)
            if m:
                self._add(d, "API Endpoint Discovery", "REST Pattern", link)

    # ────────────── PHASE 9: Hidden Data Mining ──────────────
    def _p9_hidden(self, d, html, soup, base):
        for c in re.findall(r'<!--(.*?)-->', html, re.DOTALL):
            s = c.strip()
            if s and len(s) > 3:
                self._add(d, "Hidden Data Mining", "HTML Comment", s[:500])

        for el in soup.find_all(lambda tag: any(a.startswith("data-") for a in tag.attrs)):
            for attr in el.attrs:
                if attr.startswith("data-"):
                    val = str(el[attr])[:200]
                    self._add(d, "Hidden Data Mining", "Data Attribute", f"{attr}={val}")

        for m in re.finditer(r'\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|169\.254\.\d{1,3}\.\d{1,3}|127\.\d{1,3}\.\d{1,3}\.\d{1,3})\b', html):
            self._add(d, "Hidden Data Mining", "Internal IP Leaked", m.group())

        for m in re.finditer(r'(?:api[_-]?key|apikey|api[_-]?secret|secret|token|password|passwd|credential|access[_-]?key)\s*[:=]\s*["\']?([a-zA-Z0-9_\-]{16,})["\']?', html, re.IGNORECASE):
            self._add(d, "Hidden Data Mining", "Potential Secret Leak",
                      f"{m.group(1)[:20]}...", "CHECK MANUALLY")

        for m in re.finditer(r'(?:\$\{|\{\{)\s*([A-Za-z_][A-Za-z0-9_.\[\]\'"]+)\s*(?:\}\}|\})', html):
            self._add(d, "Hidden Data Mining", "Template Variable", m.group(1))

        # base64-encoded strings that look like they might be interesting
        for m in re.finditer(r'[A-Za-z0-9+/]{40,}={0,2}', html):
            if not re.match(r'[A-Za-z0-9+/]{40,}={0,2}', m.group()):
                continue
            try:
                import base64
                decoded = base64.b64decode(m.group()).decode("utf-8", errors="ignore")
                if any(k in decoded.lower() for k in ("pass","user","key","token","secret")):
                    self._add(d, "Hidden Data Mining", "Base64 Secret", decoded[:200])
            except Exception:
                pass

    # ────────────── PHASE 10: Network Infrastructure ──────────────
    def _p10_network(self, d, host, domain, base, headers):
        # WHOIS
        try:
            whois_text = whois_lookup(domain)
            for line in whois_text.splitlines():
                line = line.strip()
                if ":" in line and not line.startswith("%") and not line.startswith("#"):
                    k, v = line.split(":", 1)
                    key = k.strip().lower()
                    val = v.strip()
                    if key in ("registrar","creation date","updated date","expiry date",
                               "registrant name","registrant organization","admin email",
                               "tech email","name server","nserver","dnssec","status"):
                        self._add(d, "WHOIS Intelligence", key.title(), val)
        except Exception as e:
            self._add(d, "WHOIS Intelligence", "Error", str(e)[:100])

        # DNS
        try:
            records = dns_records(domain)
            for qtype, values in records.items():
                for val in values:
                    if val and "error" not in val.lower() and "unknow" not in val.lower():
                        self._add(d, "DNS Enumeration", qtype, val)
        except Exception as e:
            self._add(d, "DNS Enumeration", "Error", str(e)[:100])

        # OS Fingerprinting
        server = headers.get("Server","")
        if "Win" in server or "IIS" in server:
            self._add(d, "OS Fingerprinting", "Windows", f"Server: {server}")
        elif "nginx" in server:
            self._add(d, "OS Fingerprinting", "Linux (likely)", f"Server: {server}")
        elif "Apache" in server:
            self._add(d, "OS Fingerprinting", "Linux/Unix", f"Server: {server}")
        elif "cloudflare" in server.lower():
            self._add(d, "OS Fingerprinting", "Cloudflare Proxy", server)
        elif server:
            self._add(d, "OS Fingerprinting", "Detected", server)

        # Security Headers
        sec = {
            "Strict-Transport-Security":"HSTS",
            "Content-Security-Policy":"CSP",
            "X-Content-Type-Options":"MIME-sniffing protection",
            "X-Frame-Options":"Clickjacking protection",
            "X-XSS-Protection":"XSS filter",
            "Referrer-Policy":"Referrer Policy",
            "Permissions-Policy":"Permissions Policy",
            "Access-Control-Allow-Origin":"CORS",
        }
        for hdr, desc in sec.items():
            if hdr in headers:
                self._add(d, "Security Headers", f"✓ {hdr}", headers[hdr])
            else:
                self._add(d, "Security Headers", f"✗ MISSING: {hdr}", desc)

        if "Access-Control-Allow-Origin" in headers and headers["Access-Control-Allow-Origin"] == "*":
            self._add(d, "Security Headers", "CORS Misconfig",
                      "Access-Control-Allow-Origin: * (any site can read data)")

        # Cookie analysis
        for cookie in headers.get("Set-Cookie","").split("\n"):
            c = cookie.strip()
            if not c:
                continue
            if "HttpOnly" not in c:
                self._add(d, "Security Headers", "Cookie no HttpOnly", c[:100])
            if "Secure" not in c:
                self._add(d, "Security Headers", "Cookie no Secure", c[:100])
            if "SameSite" not in c:
                self._add(d, "Security Headers", "Cookie no SameSite", c[:100])

        # Port Scan (top ports only, fast)
        try:
            ports = scan_ports(host, timeout=1, max_workers=30)
            for p in ports:
                self._add(d, "Port Scanning", "open",
                          f"Port {p['port']}/{p['service']}", p.get("banner","")[:200])
            if ports:
                self._add(d, "Port Scanning", "Total Open", str(len(ports)))
        except Exception as e:
            self._add(d, "Port Scanning", "Error", str(e)[:100])

    # ────────────── PHASE 11: Directory Discovery ──────────────
    def _p11_dirs(self, d, base):
        found = []
        def check(path):
            url_ = f"{base}/{path}"
            try:
                r = self.session.get(url_, timeout=4, allow_redirects=False)
                if r.status_code in (200, 401, 403, 500, 301, 302):
                    return (path, r.status_code, len(r.content), url_)
            except Exception:
                pass
            return None

        with ThreadPoolExecutor(max_workers=15) as pool:
            futures = [pool.submit(check, p) for p in COMMON_DIRS]
            for future in as_completed(futures, timeout=40):
                result = future.result()
                if result:
                    found.append(result)

        for path, code, size, url_ in sorted(found, key=lambda x: x[0]):
            cat = "Misconfiguration" if any(x in path for x in (".env",".git","phpinfo","backup","sql","dump","config.")) else "Directory Discovery"
            if code == 200:
                self._add(d, cat, f"Found [{code}]", path, url_)
            elif code in (401, 403):
                self._add(d, cat, f"Restricted [{code}]", path, url_)
            elif code == 500:
                self._add(d, "Directory Discovery", f"Error [{code}]", path, url_)
            else:
                self._add(d, "Directory Discovery", f"Redirect [{code}]", path, url_)

        if found:
            self._add(d, "Directory Discovery", "Total Found", str(len(found)))

    # ────────────── PHASE 12: SSL/TLS Audit ──────────────
    def _p12_ssl(self, d, host):
        try:
            results = ssl_audit(host)
            for typ, val in results:
                self._add(d, "SSL/TLS Audit", typ, val)
        except Exception as e:
            self._add(d, "SSL/TLS Audit", "Error", str(e)[:100])

    # ────────────── PHASE 13: Vulnerability Intelligence ──────────────
    def _p13_vuln(self, d, headers, url):
        for tech in self._tech_stack:
            for key, cves in CVE_MAP.items():
                if key.lower() in tech.lower():
                    for cve in cves:
                        self._add(d, "CVE Intelligence", f"Potential: {key}", cve)

        # Missing security controls
        checks = {
            "Strict-Transport-Security": "Missing HSTS → MITM risk",
            "Content-Security-Policy": "Missing CSP → XSS risk",
            "X-Frame-Options": "Missing XFO → Clickjacking risk",
        }
        for hdr, msg in checks.items():
            if hdr not in headers:
                self._add(d, "Vulnerability Assessment", f"Missing {hdr}", msg)

        # phpinfo check
        php_url = f"{url.rstrip('/')}/phpinfo.php"
        try:
            r = self.session.get(php_url, timeout=3)
            if r.status_code == 200 and "PHP License" in r.text:
                self._add(d, "Vulnerability Assessment", "⚠ phpinfo() Exposed",
                          php_url, "Discloses PHP config, env vars, credentials")
        except Exception:
            pass

        # Directory listing
        for test_dir in ("/", "/images", "/uploads", "/assets", "/backup"):
            try:
                test_url = f"{url.rstrip('/')}{test_dir}"
                r = self.session.get(test_url, timeout=3)
                if r.status_code == 200 and ("<title>Index of" in r.text or "Parent Directory" in r.text):
                    self._add(d, "Vulnerability Assessment", "⚠ Directory Listing",
                              test_url, "Allows browsing directory contents")
            except Exception:
                pass

    # ────────────── PHASE 14: Dork & Summary ──────────────
    def _p14_dork(self, d, domain, url):
        dorks = [
            f"site:{domain} filetype:pdf",
            f"site:{domain} inurl:admin",
            f"site:{domain} inurl:login",
            f"site:{domain} intitle:\"index of\"",
            f"site:{domain} ext:sql | ext:bak | ext:env",
            f"site:{domain} \"password\" | \"username\"",
            f"site:{domain} inurl:php?",
            f"site:{domain} inurl:api | inurl:rest | inurl:graphql",
            f"inurl:\"{domain}\" filetype:xls | filetype:xlsx | filetype:csv",
            f"site:github.com \"{domain}\" \"password\" | \"api key\" | \"secret\"",
            f"site:linkedin.com \"{domain}\" employee",
        ]
        for dork in dorks:
            self._add(d, "Search Engine Dorking", "Google Dork", dork)

        self._add(d, "Search Engine Dorking", "Shodan", f"hostname:{domain}")
        self._add(d, "Search Engine Dorking", "Censys",
                  f"https://search.censys.io/search?resource=hosts&q={domain}")
        self._add(d, "Search Engine Dorking", "Google Search",
                  f"https://www.google.com/search?q=site:{domain}")

        # Attack Surface Summary
        danger = [x for x in d if any(w in str(x.get("type","")).lower() for w in ("danger","exposed","missing csrf","phpinfo","dir listing"))]
        missing = [x for x in d if "MISSING" in str(x.get("type",""))]
        login_forms = [x for x in d if x.get("category") == "Credential Attack Surface"]
        open_ports = [x for x in d if x.get("category") == "Port Scanning" and x.get("type") == "open"]
        api_endpoints = [x for x in d if x.get("category") == "API Endpoint Discovery"]
        emails = [x for x in d if x.get("category") == "Contact Intelligence" and "Email" in str(x.get("type",""))]
        phones = [x for x in d if x.get("category") == "Contact Intelligence" and "Phone" in str(x.get("type",""))]
        usernames = [x for x in d if x.get("category") == "Username Harvesting"]

        if danger: self._add(d, "Attack Surface Summary", "Critical Findings", f"{len(danger)} items")
        if missing: self._add(d, "Attack Surface Summary", "Missing Security Headers", f"{len(missing)} headers")
        if login_forms: self._add(d, "Attack Surface Summary", "Credential Attack Surface", f"{len(login_forms)} findings — Password Spraying / Brute Force")
        if open_ports: self._add(d, "Attack Surface Summary", "Exposed Services", f"{len(open_ports)} open ports")
        if api_endpoints: self._add(d, "Attack Surface Summary", "API Endpoints", f"{len(api_endpoints)} endpoints — potential injection")
        if emails: self._add(d, "Attack Surface Summary", "Email Harvesting", f"{len(emails)} emails — phishing targets")
        if phones: self._add(d, "Attack Surface Summary", "Phone Numbers", f"{len(phones)} numbers")
        if usernames: self._add(d, "Attack Surface Summary", "Usernames Found", f"{len(usernames)} usernames")

    def _run_offline(self, d, domain, host, base):
        """Run domain-only phases when page fetch fails."""
        try:
            whois_text = whois_lookup(domain)
            for line in whois_text.splitlines():
                line = line.strip()
                if ":" in line and not line.startswith("%") and not line.startswith("#"):
                    k, v = line.split(":", 1)
                    key = k.strip().lower()
                    val = v.strip()
                    if key in ("registrar","creation date","updated date","expiry date",
                               "registrant name","registrant organization","admin email","tech email",
                               "name server","nserver"):
                        self._add(d, "WHOIS Intelligence", key.title(), val)
        except Exception:
            pass

        try:
            records = dns_records(domain)
            for qtype, values in records.items():
                for val in values:
                    if val and "error" not in val.lower() and "unknow" not in val.lower():
                        self._add(d, "DNS Enumeration", qtype, val)
        except Exception:
            pass

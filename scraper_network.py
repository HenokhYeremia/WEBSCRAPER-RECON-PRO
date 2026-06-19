import socket
import ssl as ssl_module
import subprocess
import re
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed


PORT_SERVICES = {
    21:"FTP", 22:"SSH", 23:"Telnet", 25:"SMTP", 53:"DNS", 80:"HTTP",
    110:"POP3", 111:"RPC", 135:"RPC", 139:"NetBIOS", 143:"IMAP",
    389:"LDAP", 443:"HTTPS", 445:"SMB", 465:"SMTPS", 514:"Syslog",
    587:"SMTP", 593:"RPC", 636:"LDAPS", 993:"IMAPS", 995:"POP3S",
    1080:"SOCKS", 1194:"OpenVPN", 1352:"Lotus Notes", 1433:"MSSQL",
    1521:"Oracle DB", 2049:"NFS", 2082:"cPanel", 2083:"cPanel SSL",
    2181:"ZooKeeper", 2375:"Docker", 2376:"Docker SSL", 3000:"Dev App",
    3128:"Squid Proxy", 3306:"MySQL", 3389:"RDP", 3690:"SVN",
    4000:"Dev App", 4333:"mSQL", 4444:"Metasploit", 4848:"GlassFish",
    5000:"Dev App", 5432:"PostgreSQL", 5555:"Freeciv", 5601:"Kibana",
    5800:"VNC", 5900:"VNC", 5984:"CouchDB", 6000:"X11", 6379:"Redis",
    6660:"IRC", 6661:"IRC", 6662:"IRC", 6663:"IRC", 6664:"IRC",
    6665:"IRC", 6666:"IRC", 6667:"IRC", 6668:"IRC", 6669:"IRC",
    7001:"WebLogic", 7002:"WebLogic SSL", 7070:"WebLogic",
    7777:"cba", 8000:"HTTP-Alt", 8008:"HTTP-Alt", 8009:"AJP13",
    8080:"HTTP-Proxy", 8081:"HTTP-Alt", 8082:"HTTP-Alt", 8083:"HTTP-Alt",
    8084:"HTTP-Alt", 8085:"HTTP-Alt", 8086:"HTTP-Alt", 8087:"HTTP-Alt",
    8088:"HTTP-Alt", 8089:"HTTP-Alt", 8090:"HTTP-Alt", 8181:"HTTP-Alt",
    8332:"Bitcoin", 8333:"Bitcoin", 8443:"HTTPS-Alt", 8444:"Bitcoin",
    8686:"JMX", 8787:"JRudy", 8834:"Nessus", 9000:"Dev App",
    9001:"Dev App", 9042:"Cassandra", 9060:"WebLogic", 9080:"WebSphere",
    9090:"WebSphere", 9092:"Kafka", 9100:"JetDirect", 9200:"Elasticsearch",
    9300:"Elasticsearch", 9418:"Git", 9999:"Dev App", 10000:"Webmin",
    11211:"Memcached", 15672:"RabbitMQ", 16010:"HBase", 16379:"Redis",
    17017:"MongoDB", 18080:"HTTP-Alt", 25565:"Minecraft",
    27017:"MongoDB", 27018:"MongoDB", 28017:"MongoDB-Web", 30704:"MongoDB",
    50000:"SAP", 50070:"Hadoop", 50075:"Hadoop", 50090:"Hadoop NameNode",
}

TOP_PORTS = [21,22,23,25,53,80,110,135,139,143,389,443,445,465,514,587,593,
    636,993,995,1080,1194,1433,1521,2049,2082,2083,2181,2375,2376,3000,
    3128,3306,3389,3690,4000,4333,4444,4848,5000,5432,5555,5601,5800,5900,
    5984,6000,6379,6660,6661,6662,6663,6664,6665,6666,6667,6668,6669,7001,
    7002,7070,7777,8000,8008,8009,8080,8081,8082,8083,8084,8085,8086,8087,
    8088,8089,8090,8181,8332,8333,8443,8444,8686,8787,8834,9000,9001,9042,
    9060,9080,9090,9092,9100,9200,9300,9418,9999,10000,11211,15672,16379,
    17017,18080,25565,27017,27018,28017,30704,50000,50070,50075,50090]


def whois_lookup(domain: str, timeout: int = 10) -> str:
    tld = domain.rsplit(".", 1)[-1] if "." in domain else "com"
    servers = {
        "com": "whois.verisign-grs.com", "net": "whois.verisign-grs.com",
        "org": "whois.pir.org", "io": "whois.nic.io", "id": "whois.id",
        "co": "whois.nic.co", "me": "whois.nic.me", "info": "whois.afilias.net",
        "biz": "whois.biz", "xyz": "whois.nic.xyz", "online": "whois.nic.online",
        "site": "whois.nic.site", "tech": "whois.nic.tech", "space": "whois.nic.space",
        "store": "whois.nic.store", "cloud": "whois.nic.cloud",
        "app": "whois.nic.google", "dev": "whois.nic.google",
        "go.id": "whois.id", "ac.id": "whois.id", "or.id": "whois.id",
        "sch.id": "whois.id", "web.id": "whois.id",
    }
    server = servers.get(tld, servers.get(f"nic.{tld}", f"whois.nic.{tld}"))
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect((server, 43))
        sock.send(f"{domain}\r\n".encode())
        data = b""
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            data += chunk
        sock.close()
        return data.decode("utf-8", errors="ignore")[:4000]
    except Exception as e:
        return f"WHOIS error: {e}"


def dns_records(domain: str) -> dict[str, list[str]]:
    results: dict[str, list[str]] = {}
    try:
        ip = socket.gethostbyname(domain)
        results["A"] = [ip]
    except Exception as e:
        results["A"] = [f"error: {e}"]

    try:
        for info in socket.getaddrinfo(domain, 0, socket.AF_INET6, socket.SOCK_STREAM):
            addr = info[4][0]
            if addr not in results.setdefault("AAAA", []):
                results["AAAA"].append(addr)
    except Exception:
        results["AAAA"] = ["not available"]

    # nslookup for other record types
    for qtype in ("MX", "NS", "TXT", "CNAME", "SOA"):
        try:
            proc = subprocess.run(
                ["nslookup", f"-type={qtype}", domain],
                capture_output=True, text=True, timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            output = proc.stdout + proc.stderr
            records = []
            for line in output.splitlines():
                line = line.strip()
                if qtype == "TXT":
                    if '"' in line:
                        for part in line.split('"'):
                            p = part.strip()
                            if p and p not in ("", " ", "\t"):
                                records.append(p[:200])
                elif ":" in line:
                    parts = line.split(":", 1)
                    if len(parts) > 1:
                        v = parts[1].strip()
                        if v and v not in ("UnKnown", ""):
                            records.append(v)
            if records:
                # Deduplicate
                seen = set()
                unique = []
                for r in records:
                    if r not in seen:
                        seen.add(r)
                        unique.append(r)
                results[qtype] = unique[:10]
        except Exception:
            pass
    return results


def scan_ports(host: str, timeout: float = 1.5, max_workers: int = 20) -> list[dict]:
    open_ports = []

    def check(port: int) -> dict | None:
        try:
            ip = socket.getaddrinfo(host, port, socket.AF_INET, socket.SOCK_STREAM)
            if not ip:
                return None
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((ip[0][4][0], port))
            if result == 0:
                banner = ""
                try:
                    sock.send(b"HEAD / HTTP/1.0\r\n\r\n")
                    banner = sock.recv(256).decode("utf-8", errors="ignore").strip()[:200]
                except Exception:
                    try:
                        sock.send(b"\r\n")
                        banner = sock.recv(128).decode("utf-8", errors="ignore").strip()[:200]
                    except Exception:
                        pass
                sock.close()
                svc = PORT_SERVICES.get(port, "unknown")
                return {"port": port, "service": svc, "banner": banner}
            sock.close()
        except Exception:
            pass
        return None

    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = [pool.submit(check, p) for p in TOP_PORTS]
        for future in as_completed(futures, timeout=45):
            result = future.result()
            if result:
                open_ports.append(result)

    return sorted(open_ports, key=lambda x: x["port"])


def ssl_audit(host: str, port: int = 443) -> list[dict]:
    result = []
    try:
        ctx = ssl_module.create_default_context()
        ctx.check_hostname = True
        ctx.verify_mode = ssl_module.CERT_REQUIRED
        with socket.create_connection((host, port), timeout=8) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                cert = ssock.getpeercert()
                issuer = dict(x[0] for x in cert.get("issuer", []))
                result.append(("Issuer", issuer.get("organizationName", issuer.get("commonName", "unknown"))))
                subject = dict(x[0] for x in cert.get("subject", []))
                result.append(("Subject", subject.get("commonName", "unknown")))
                not_after = cert.get("notAfter", "")
                result.append(("Expires", not_after))
                try:
                    exp_date = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z")
                    days = (exp_date - datetime.now()).days
                    result.append(("Expiry Status", f"{days} days left" if days > 0 else "EXPIRED!"))
                except Exception:
                    pass
                for t, v in cert.get("subjectAltName", []):
                    result.append(("SAN", f"{t}: {v}"))
                result.append(("Protocol", ssock.version() or "unknown"))
                cipher = ssock.cipher()
                if cipher:
                    result.append(("Cipher Suite", f"{cipher[0]} ({cipher[1]} bits)"))
    except ssl_module.CertificateError as e:
        result.append(("Certificate Error", str(e)[:200]))
    except ConnectionRefusedError:
        result.append(("No HTTPS", "Port 443 not open"))
    except Exception as e:
        result.append(("Error", str(e)[:200]))
    return result

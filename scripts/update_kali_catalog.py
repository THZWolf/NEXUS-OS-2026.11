#!/usr/bin/env python3
"""Generate an offline Nexus catalog from Kali's official all-tools index."""

from __future__ import annotations

import argparse
import json
import re
import urllib.request
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

SOURCE_URL = "https://www.kali.org/tools/all-tools/"


class ToolIndexParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.anchor: dict[str, str] | None = None
        self.anchor_text: list[str] = []
        self.links: list[tuple[dict[str, str], str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "a":
            self.anchor = {key: value or "" for key, value in attrs}
            self.anchor_text = []

    def handle_data(self, data: str) -> None:
        if self.anchor is not None:
            self.anchor_text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self.anchor is not None:
            text = " ".join("".join(self.anchor_text).split()).replace("$", "").strip()
            self.links.append((self.anchor, text))
            self.anchor = None
            self.anchor_text = []


CURATED: dict[str, tuple[str, str, list[str]]] = {
    "aircrack-ng": ("Wi-Fi e rádio", "Auditoria autorizada de redes sem fio.", ["wi-fi", "wifi", "wireless", "rede sem fio", "auditoria wifi"]),
    "amass": ("Descoberta e OSINT", "Mapeamento de ativos e superfície pública autorizada.", ["mapear domínio", "reconhecimento", "recon", "subdomínio"]),
    "autopsy": ("Forense", "Análise forense de mídia e evidências.", ["perícia digital", "investigação digital", "disco", "evidência"]),
    "bettercap": ("Auditoria de rede", "Auditoria e observabilidade de redes em laboratório.", ["rede", "tráfego", "farejar rede", "sniffing"]),
    "binwalk": ("Forense", "Inspeção de firmware e recuperação de arquivos.", ["firmware", "extrair arquivo", "recuperação"]),
    "burpsuite": ("Web", "Inspeção de segurança de aplicações web autorizadas.", ["site", "web", "aplicação web", "teste de site"]),
    "burp-suite": ("Web", "Inspeção de segurança de aplicações web autorizadas.", ["site", "web", "aplicação web", "teste de site"]),
    "crunch": ("Senhas e autenticação", "Geração de listas para testes controlados de senha.", ["senha", "palavra-passe", "password", "lista de senhas"]),
    "dirb": ("Web", "Auditoria de conteúdo web em aplicações autorizadas.", ["site", "web", "diretórios", "pastas escondidas"]),
    "dirbuster": ("Web", "Auditoria de conteúdo web em aplicações autorizadas.", ["site", "web", "diretórios", "pastas escondidas"]),
    "ffuf": ("Web", "Fuzzing web para aplicações autorizadas.", ["site", "web", "api", "testar parâmetros"]),
    "foremost": ("Forense", "Recuperação de arquivos em cópias de mídia autorizadas.", ["perícia digital", "recuperar arquivos", "carving"]),
    "gobuster": ("Web", "Enumeração de conteúdo em serviços autorizados.", ["site", "web", "diretórios", "enumeração"]),
    "gophish": ("Engenharia social e treinamento", "Simulação de campanhas internas autorizadas.", ["treinamento", "phishing simulado", "conscientização"]),
    "gpg": ("Criptografia", "Criptografia e assinatura de arquivos.", ["cifrar", "encriptar", "criptografia"]),
    "hashcat": ("Senhas e autenticação", "Auditoria de hashes próprios ou autorizados.", ["senha", "palavra-passe", "hash", "recuperar senha"]),
    "hydra": ("Senhas e autenticação", "Teste de autenticação em ambientes autorizados.", ["senha", "palavra-passe", "login", "credenciais"]),
    "john": ("Senhas e autenticação", "Auditoria de hashes em laboratório autorizado.", ["senha", "palavra-passe", "hash", "recuperar senha"]),
    "john-the-ripper": ("Senhas e autenticação", "Auditoria de hashes em laboratório autorizado.", ["senha", "palavra-passe", "hash", "recuperar senha"]),
    "masscan": ("Descoberta e OSINT", "Inventário rápido de portas em redes próprias.", ["varrer portas", "dar uma varrida", "sondar portas", "scan"]),
    "metasploit-framework": ("Exploração em laboratório", "Validação de vulnerabilidades em laboratório autorizado.", ["exploit", "laboratório", "prova de conceito"]),
    "msf": ("Exploração em laboratório", "Validação de vulnerabilidades em laboratório autorizado.", ["exploit", "laboratório", "prova de conceito"]),
    "nmap": ("Descoberta e OSINT", "Inventário de serviços em redes próprias ou autorizadas.", ["varrer portas", "dar uma varrida", "sondar portas", "scan", "mapear rede"]),
    "nikto": ("Web", "Verificação de configuração de servidores web autorizados.", ["site", "web", "servidor", "teste de site"]),
    "recon-ng": ("Descoberta e OSINT", "Organização de pesquisa de fontes abertas autorizadas.", ["osint", "investigar domínio", "pesquisa pública"]),
    "sqlmap": ("Web", "Teste de segurança SQL em aplicações autorizadas.", ["site", "web", "banco de dados", "sql"]),
    "tcpdump": ("Auditoria de rede", "Captura de tráfego em interfaces próprias ou autorizadas.", ["pacotes", "farejar rede", "tráfego", "sniffing"]),
    "testdisk": ("Forense", "Recuperação de partições em mídia própria.", ["perícia digital", "recuperar partição", "disco"]),
    "volatility3": ("Forense", "Análise forense de memória em evidências autorizadas.", ["memória", "dump", "perícia digital"]),
    "whatweb": ("Web", "Identificação passiva de tecnologias em sites autorizados.", ["site", "web", "tecnologias", "fingerprint"]),
    "wireshark": ("Auditoria de rede", "Análise de tráfego capturado com autorização.", ["pacotes", "farejar rede", "tráfego", "sniffing"]),
    "wpscan": ("Web", "Auditoria de WordPress em instalações autorizadas.", ["wordpress", "site", "web", "teste de site"]),
    "zaproxy": ("Web", "Teste de aplicações web em laboratório autorizado.", ["owasp zap", "site", "web", "aplicação web"]),
}


#: Ordered fallback rules tried when a slug has no curated entry.
CATEGORY_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Forense", ("forensic", "autopsy", "sleuth", "volatility", "foremost", "binwalk", "testdisk", "guymager", "dc3dd", "afflib")),
    ("Wi-Fi e rádio", ("wifi", "wireless", "aircrack", "wifite", "reaver", "kismet", "bluetooth", "rfid", "sdr", "radio")),
    ("Senhas e autenticação", ("password", "hash", "john", "hydra", "medusa", "crunch", "ophcrack", "patator")),
    ("Web", ("web", "http", "sqlmap", "dirb", "dirbuster", "gobuster", "ffuf", "wfuzz", "wapiti", "xsser", "burp", "zaproxy", "nikto", "wpscan")),
    ("Engenharia reversa", ("reverse", "radare", "ghidra", "gdb", "apktool", "dex2jar", "jadx", "disasm", "binutils")),
    ("Criptografia", ("crypto", "crypt", "stego", "cipher", "gpg", "hashid")),
    ("Descoberta e OSINT", ("recon", "osint", "amass", "nmap", "masscan", "dns", "whois", "theharvester", "subfinder", "enum", "assetfinder")),
    ("Exploração em laboratório", ("exploit", "metasploit", "beef", "armitage", "shellter", "setoolkit")),
    ("Auditoria de rede", ("network", "sniff", "spoof", "wireshark", "tcpdump", "ettercap", "bettercap", "responder", "mitm")),
    ("Engenharia social e treinamento", ("social", "phishing", "gophish", "setoolkit")),
    ("Fuzzing e automação", ("fuzz", "afl", "boofuzz", "radamsa", "w3af")),
    ("Identidade e Windows", ("windows", "smb", "active-directory", "bloodhound", "impacket", "mimikatz", "ldap")),
    ("Defesa e hardening", ("defense", "hardening", "lynis", "rkhunter", "chkrootkit", "clamav", "yara", "suricata")),
    ("Relatórios", ("report", "faraday", "dradis")),
)


def category_for(slug: str) -> str:
    """Return the curated category for *slug*, else the first matching rule, else the default."""
    if slug in CURATED:
        return CURATED[slug][0]
    lower = slug.lower()
    return next(
        (
            category
            for category, needles in CATEGORY_RULES
            if any(needle in lower for needle in needles)
        ),
        "Outras ferramentas",
    )


def build_catalog(html: str) -> list[dict[str, object]]:
    parser = ToolIndexParser()
    parser.feed(html)
    tools: dict[str, dict[str, object]] = {}
    details: dict[str, dict[str, set[str]]] = defaultdict(lambda: {"packages": set(), "commands": set()})

    for attrs, text in parser.links:
        url = attrs.get("href", "")
        parsed = urlparse(url)
        if parsed.netloc != "www.kali.org":
            continue
        parts = parsed.path.strip("/").split("/")
        if len(parts) != 2 or parts[0] != "tools":
            continue
        slug = parts[1]
        if slug in {"all-tools", "top-100"}:
            continue
        if not parsed.fragment:
            if not text:
                continue
            tools.setdefault(slug, {"id": slug, "name": text, "url": f"https://www.kali.org/tools/{slug}/"})
            continue
        title = attrs.get("title", "").lower()
        fragment = parsed.fragment.strip()
        if title.endswith(" package"):
            details[slug]["packages"].add(fragment)
        elif title.endswith(" command"):
            details[slug]["commands"].add(fragment)

    output: list[dict[str, object]] = []
    for slug, entry in tools.items():
        curated = CURATED.get(slug)
        category = curated[0] if curated else category_for(slug)
        packages = sorted(details[slug]["packages"])
        commands = sorted(details[slug]["commands"])
        searchable = sorted({slug, *packages, *commands})
        description = curated[1] if curated else "Ferramenta listada no catálogo oficial Kali; consulte a documentação da ferramenta para detalhes."
        extra_aliases = curated[2] if curated else []
        output.append({
            **entry,
            "package": packages[0] if packages else slug,
            "packages": packages or [slug],
            "commands": commands,
            "category": category,
            "description": description,
            "aliases": sorted({*searchable, *extra_aliases}),
            "initial": re.sub(r"[^a-z0-9]", "", slug.lower())[:1] or "#",
            "installState": "kali-required",
        })
    return sorted(output, key=lambda item: str(item["id"]).casefold())


def fetch_source(url: str = SOURCE_URL) -> str:
    """Download the official Kali tool index."""
    request = urllib.request.Request(url, headers={"User-Agent": "NexusDesktopOS-Kali-Catalog/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", errors="replace")


def render_payload(tools: list[dict[str, object]]) -> str:
    """Serialize *tools* as the JavaScript assignment consumed by kali-tools.html."""
    return (
        "window.NEXUS_KALI_TOOLS = "
        + json.dumps(tools, ensure_ascii=False, separators=(",", ":"))
        + ";\n"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-html", type=Path, help="Use a previously downloaded official index")
    parser.add_argument("--output", type=Path, default=Path("nexus-os/kali-tools-data.js"))
    args = parser.parse_args(argv)
    if args.input_html:
        html = args.input_html.read_text(encoding="utf-8")
    else:
        html = fetch_source()
    tools = build_catalog(html)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render_payload(tools), encoding="utf-8")
    print(f"Generated {len(tools)} Kali directory entries at {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

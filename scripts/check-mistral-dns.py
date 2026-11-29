#!/usr/bin/env python3
"""Verifica el registro TXT de Mistral en playlovetoys.com."""
import json
import urllib.request

DOMAIN = "playlovetoys.com"
EXPECTED = "mistral-domain-verification=7efaa9c9415ffd69fd1cb1a4ce5e5e185924fe34"
OLD = "mistral-domain-verification=bc75f86286396b277b3d28dbd49a894f87bcf824"


def fetch_mistral_txt(domain: str) -> list[str]:
    url = f"https://dns.google/resolve?name={domain}&type=TXT"
    with urllib.request.urlopen(url, timeout=10) as resp:
        payload = json.load(resp)
    return [
        a["data"]
        for a in payload.get("Answer", [])
        if a.get("type") == 16 and "mistral-domain-verification" in a["data"].lower()
    ]


def main() -> None:
    records = fetch_mistral_txt(DOMAIN)
    if any(EXPECTED in r for r in records):
        print(f"✓ Registro correcto en {DOMAIN}: {EXPECTED}")
    elif any(OLD in r for r in records):
        print(f"✗ Valor antiguo en {DOMAIN}: {OLD}")
    else:
        print(f"✗ No se encontró registro mistral-domain-verification en {DOMAIN}")


if __name__ == "__main__":
    main()

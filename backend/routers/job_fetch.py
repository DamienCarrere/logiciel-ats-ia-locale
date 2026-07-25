import ipaddress
import socket
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()

MAX_TEXT_CHARS = 8000
REQUEST_TIMEOUT = 10
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
}

UNSCRAPABLE_HOSTS = {"linkedin.com", "www.linkedin.com"}


class FetchUrlRequest(BaseModel):
    url: str


def _is_public_host(hostname: str) -> bool:
    try:
        infos = socket.getaddrinfo(hostname, None)
    except socket.gaierror:
        return False
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            return False
    return True


def _extract_main_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer", "noscript", "svg"]):
        tag.decompose()
    text = soup.get_text(separator="\n")
    lines = [line.strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    return "\n".join(lines)


@router.post("/api/fetch-job-url")
def fetch_job_url(payload: FetchUrlRequest):
    parsed = urlparse(payload.url.strip())

    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise HTTPException(400, "URL invalide. Utilisez un lien commençant par http:// ou https://.")

    hostname = parsed.hostname.lower()

    if any(hostname == h or hostname.endswith("." + h) for h in UNSCRAPABLE_HOSTS):
        raise HTTPException(
            422,
            "LinkedIn bloque la récupération automatique du texte des offres. "
            "Copiez-collez le texte de l'offre directement dans le champ ci-dessous.",
        )

    if not _is_public_host(hostname):
        raise HTTPException(400, "Cette adresse n'est pas autorisée.")

    try:
        response = requests.get(payload.url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise HTTPException(
            422,
            "Impossible de récupérer cette page automatiquement "
            "(page protégée, inaccessible ou nécessitant une connexion). "
            "Copiez-collez le texte de l'offre directement dans le champ ci-dessous.",
        ) from exc

    text = _extract_main_text(response.text)
    if len(text) < 100:
        raise HTTPException(
            422,
            "Le texte récupéré sur cette page est trop court ou vide (probablement une page "
            "générée en JavaScript). Copiez-collez le texte de l'offre directement dans le champ ci-dessous.",
        )

    return {"text": text[:MAX_TEXT_CHARS]}

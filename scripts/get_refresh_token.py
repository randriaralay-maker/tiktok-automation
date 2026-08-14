#!/usr/bin/env python3
"""
À exécuter UNE SEULE FOIS par compte TikTok, en local sur ton ordinateur,
pour obtenir le refresh_token à mettre dans les secrets GitHub.

Usage:
    python scripts/get_refresh_token.py

Il te demandera ton client_key, client_secret, puis t'affichera une URL
à ouvrir dans ton navigateur (connecté sur le compte TikTok concerné).
Après autorisation, TikTok te redirige vers ton redirect_uri avec un
paramètre ?code=XXXX dans l'URL. Copie ce code ici quand demandé.
"""

import json
import urllib.parse
import urllib.request

API_BASE = "https://open.tiktokapis.com/v2"


def main():
    client_key = input("Client key: ").strip()
    client_secret = input("Client secret: ").strip()
    redirect_uri = input("Redirect URI (celui configuré dans ton app TikTok Developer): ").strip()

    scopes = "video.publish,user.info.basic"
    params = {
        "client_key": client_key,
        "scope": scopes,
        "response_type": "code",
        "redirect_uri": redirect_uri,
        "state": "setup",
    }
    auth_url = "https://www.tiktok.com/v2/auth/authorize/?" + urllib.parse.urlencode(params)

    print("\n1. Ouvre cette URL dans ton navigateur, connecté sur le BON compte TikTok:")
    print(f"\n   {auth_url}\n")
    print("2. Autorise l'application.")
    print("3. Tu seras redirigé vers ton redirect_uri avec ?code=... dans l'URL.")
    code = input("\nColle ici le code reçu (paramètre 'code' de l'URL de redirection): ").strip()

    token_url = f"{API_BASE}/oauth/token/"
    data = {
        "client_key": client_key,
        "client_secret": client_secret,
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": redirect_uri,
    }
    encoded = urllib.parse.urlencode(data).encode("utf-8")
    req = urllib.request.Request(token_url, data=encoded, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    with urllib.request.urlopen(req, timeout=60) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    if "refresh_token" not in payload:
        print("\nÉchec:", payload)
        return

    print("\n--- À copier dans les secrets GitHub ---")
    print(f"refresh_token : {payload['refresh_token']}")
    print(f"(valide {payload.get('refresh_expires_in', '?')} secondes, se renouvelle automatiquement ensuite)")


if __name__ == "__main__":
    main()

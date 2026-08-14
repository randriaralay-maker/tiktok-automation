#!/usr/bin/env python3
"""
Poste automatiquement la prochaine vidéo en attente de chaque compte TikTok
via l'API officielle Content Posting API (Direct Post, PULL_FROM_URL).

Ce script s'attend à être lancé depuis un dépôt GitHub PUBLIC (pour que
TikTok puisse récupérer le fichier vidéo via une URL raw.githubusercontent.com).

Variables d'environnement attendues (définies en secrets GitHub) :
  TIKTOK_CLIENT_KEY
  TIKTOK_CLIENT_SECRET
  TIKTOK_REFRESH_TOKEN__LIONA2514
  TIKTOK_REFRESH_TOKEN__ANIMEENVRAI
  GITHUB_REPOSITORY (fourni automatiquement par GitHub Actions, format owner/repo)
  GITHUB_REF_NAME    (fourni automatiquement, ex: main)
"""

import json
import os
import sys
import time
import urllib.request
import urllib.error
from pathlib import Path

API_BASE = "https://open.tiktokapis.com/v2"
ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config" / "accounts.json"
QUEUE_ROOT = ROOT / "content-queue"

VIDEO_EXTS = {".mp4"}


def http_json(url, data=None, headers=None, method="POST"):
    body = json.dumps(data).encode("utf-8") if data is not None else None
    req = urllib.request.Request(url, data=body, method=method)
    req.add_header("Content-Type", "application/json; charset=UTF-8")
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print(f"Erreur HTTP {e.code} sur {url}: {e.read().decode('utf-8')}", file=sys.stderr)
        raise


def refresh_access_token(client_key, client_secret, refresh_token):
    url = f"{API_BASE}/oauth/token/"
    data = {
        "client_key": client_key,
        "client_secret": client_secret,
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
    }
    import urllib.parse
    encoded = urllib.parse.urlencode(data).encode("utf-8")
    req = urllib.request.Request(url, data=encoded, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    with urllib.request.urlopen(req, timeout=60) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if "access_token" not in payload:
        raise RuntimeError(f"Échec du refresh token: {payload}")
    return payload["access_token"]


def get_creator_info(access_token):
    url = f"{API_BASE}/post/publish/creator_info/query/"
    headers = {"Authorization": f"Bearer {access_token}"}
    return http_json(url, data={}, headers=headers)


def init_video_post(access_token, video_url, caption, privacy_level, is_aigc, is_branded_content):
    url = f"{API_BASE}/post/publish/video/init/"
    headers = {"Authorization": f"Bearer {access_token}"}
    post_info = {
        "title": caption[:2200],
        "privacy_level": privacy_level,
        "disable_duet": False,
        "disable_comment": False,
        "disable_stitch": False,
        "video_cover_timestamp_ms": 1000,
    }
    if is_aigc:
        post_info["is_aigc"] = True
    if is_branded_content:
        post_info["brand_content_toggle"] = True
        post_info["brand_organic_toggle"] = True
    data = {
        "post_info": post_info,
        "source_info": {
            "source": "PULL_FROM_URL",
            "video_url": video_url,
        },
    }
    return http_json(url, data=data, headers=headers)


def poll_status(access_token, publish_id, max_wait_s=240, interval_s=10):
    url = f"{API_BASE}/post/publish/status/fetch/"
    headers = {"Authorization": f"Bearer {access_token}"}
    waited = 0
    while waited < max_wait_s:
        result = http_json(url, data={"publish_id": publish_id}, headers=headers)
        status = result.get("data", {}).get("status")
        print(f"  Statut: {status}")
        if status in ("PUBLISH_COMPLETE", "FAILED"):
            return result
        time.sleep(interval_s)
        waited += interval_s
    return {"data": {"status": "TIMEOUT"}}


def raw_url_for(local_path: Path) -> str:
    repo = os.environ["GITHUB_REPOSITORY"]
    ref = os.environ.get("GITHUB_REF_NAME", "main")
    rel = local_path.relative_to(ROOT).as_posix()
    return f"https://raw.githubusercontent.com/{repo}/{ref}/{rel}"


def next_pending_video(account_slug: str):
    pending_dir = QUEUE_ROOT / account_slug / "pending"
    candidates = sorted(
        p for p in pending_dir.iterdir() if p.suffix.lower() in VIDEO_EXTS
    )
    return candidates[0] if candidates else None


def caption_for(video_path: Path) -> str:
    caption_path = video_path.with_suffix(".txt")
    if caption_path.exists():
        return caption_path.read_text(encoding="utf-8").strip()
    return video_path.stem.replace("-", " ").replace("_", " ")


def process_account(account: dict, client_key: str, client_secret: str):
    slug = account["slug"]
    print(f"\n=== Compte: {slug} ===")

    video_path = next_pending_video(slug)
    if video_path is None:
        print("Aucune vidéo en attente. On passe.")
        return

    refresh_token_env = account["refresh_token_env"]
    refresh_token = os.environ.get(refresh_token_env)
    if not refresh_token:
        print(f"Variable d'environnement manquante: {refresh_token_env}", file=sys.stderr)
        return

    access_token = refresh_access_token(client_key, client_secret, refresh_token)

    creator_info = get_creator_info(access_token)
    print("Infos créateur:", json.dumps(creator_info.get("data", {}), ensure_ascii=False))

    video_url = raw_url_for(video_path)
    caption = caption_for(video_path)
    print(f"Vidéo: {video_path.name}")
    print(f"URL publique: {video_url}")
    print(f"Légende: {caption[:80]}...")

    result = init_video_post(
        access_token,
        video_url,
        caption,
        privacy_level=account.get("privacy_level", "PUBLIC_TO_EVERYONE"),
        is_aigc=account.get("is_aigc", False),
        is_branded_content=account.get("is_branded_content", False),
    )
    publish_id = result.get("data", {}).get("publish_id")
    if not publish_id:
        print("Échec de l'initialisation:", result, file=sys.stderr)
        return

    final = poll_status(access_token, publish_id)
    status = final.get("data", {}).get("status")

    if status == "PUBLISH_COMPLETE":
        posted_dir = QUEUE_ROOT / slug / "posted"
        posted_dir.mkdir(parents=True, exist_ok=True)
        video_path.rename(posted_dir / video_path.name)
        caption_path = video_path.with_suffix(".txt")
        if caption_path.exists():
            caption_path.rename(posted_dir / caption_path.name)
        print(f"Publié avec succès. Vidéo déplacée vers {posted_dir}")
    else:
        print(f"Publication non confirmée (statut: {status}). Vidéo laissée en attente.")


def main():
    client_key = os.environ["TIKTOK_CLIENT_KEY"]
    client_secret = os.environ["TIKTOK_CLIENT_SECRET"]
    accounts = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))["accounts"]

    for account in accounts:
        try:
            process_account(account, client_key, client_secret)
        except Exception as exc:
            print(f"Erreur sur le compte {account.get('slug')}: {exc}", file=sys.stderr)


if __name__ == "__main__":
    main()

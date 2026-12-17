#!/usr/bin/env python3
"""Upload a ZIP to the Chrome Web Store using the CWS Publish API.

Uses only the Python standard library. Required environment variables:
  CWS_CLIENT_ID, CWS_CLIENT_SECRET, CWS_REFRESH_TOKEN
Optional:
  CWS_ITEM_ID       - set for updates; omit for the very first upload
  CWS_PUBLISH_TARGET - trustedTesters | default | none (default: none)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_BASE = "https://www.googleapis.com/upload/chromewebstore/v1.1/items"
PUBLISH_BASE = "https://www.googleapis.com/chromewebstore/v1.1/items"


def request(url: str, method: str = "GET", body: bytes | None = None,
            headers: dict[str, str] | None = None) -> dict:
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=120) as response:
            raw = response.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        sys.exit(f"{method} {url} failed with HTTP {exc.code}: {detail}")
    except urllib.error.URLError as exc:
        sys.exit(f"{method} {url} failed: {exc.reason}")

    if not raw:
        return {}
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        sys.exit(f"{method} {url} returned non-JSON response: {raw[:500]!r}")


def access_token() -> str:
    required = ("CWS_CLIENT_ID", "CWS_CLIENT_SECRET", "CWS_REFRESH_TOKEN")
    missing = [name for name in required if not os.environ.get(name)]
    if missing:
        sys.exit("missing environment variables: " + ", ".join(missing))

    body = urllib.parse.urlencode({
        "client_id": os.environ["CWS_CLIENT_ID"],
        "client_secret": os.environ["CWS_CLIENT_SECRET"],
        "refresh_token": os.environ["CWS_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }).encode()

    result = request(TOKEN_URL, "POST", body,
                     {"Content-Type": "application/x-www-form-urlencoded"})
    token = result.get("access_token")
    if not token:
        sys.exit(f"token exchange failed: {result}")
    return token


def upload(package: bytes, token: str, item_id: str | None) -> str:
    headers = {
        "Authorization": f"Bearer {token}",
        "x-goog-api-version": "2",
        "Content-Type": "application/zip",
        "Content-Length": str(len(package)),
    }
    if item_id:
        url = f"{UPLOAD_BASE}/{item_id}?uploadType=media"
        request(url, "PUT", package, headers)
        return item_id

    url = f"{UPLOAD_BASE}?uploadType=media"
    result = request(url, "POST", package, headers)
    new_id = result.get("id") or result.get("item_id")
    if not new_id:
        sys.exit(f"upload succeeded but no item ID was returned: {result}")
    return new_id


def publish(item_id: str, token: str, target: str) -> None:
    headers = {
        "Authorization": f"Bearer {token}",
        "x-goog-api-version": "2",
        "Content-Length": "0",
    }
    url = f"{PUBLISH_BASE}/{item_id}/publish?publishTarget={target}"
    result = request(url, "POST", b"", headers)
    statuses = result.get("status", [])
    details = result.get("statusDetail", [])
    print(f"publish status: {statuses}")
    for detail in details:
        print(f"  {detail}")
    if statuses and statuses != ["OK"]:
        sys.exit(f"publish did not succeed: {statuses}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", required=True, help="Extension ZIP to upload")
    args = parser.parse_args()

    package = open(args.zip, "rb").read()
    if not package.startswith(b"PK"):
        sys.exit(f"{args.zip} is not a ZIP archive")

    token = access_token()
    item_id = os.environ.get("CWS_ITEM_ID") or None
    item_id = upload(package, token, item_id)
    print(f"Chrome Web Store item ID: {item_id}")
    if not os.environ.get("CWS_ITEM_ID"):
        print("Save this ID as the CWS_ITEM_ID secret for future updates.")

    target = os.environ.get("CWS_PUBLISH_TARGET", "none").strip().lower()
    if target in ("trustedtesters", "trusted_testers"):
        target = "trustedTesters"
    if target not in ("none", "trustedTesters", "default"):
        sys.exit(f"invalid CWS_PUBLISH_TARGET: {target}")

    if target == "none":
        print("Upload only; set CWS_PUBLISH_TARGET to publish.")
    else:
        publish(item_id, token, target)


if __name__ == "__main__":
    main()

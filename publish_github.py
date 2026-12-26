"""Create the public GitHub repository if it does not already exist."""

from __future__ import annotations

import json
import subprocess
import urllib.error
import urllib.request


def token() -> str:
    filled = subprocess.check_output(
        ["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\n\n",
        text=True,
    )
    values = dict(line.split("=", 1) for line in filled.splitlines() if "=" in line)
    password = values.get("password")
    if not password:
        raise SystemExit("GitHub credential is missing")
    return password


def request(method: str, url: str, body: dict | None = None) -> tuple[int, dict | str]:
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token()}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "inspection-robots-publish",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8")
        try:
            parsed = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            parsed = raw
        return exc.code, parsed


def main() -> None:
    status, payload = request("GET", "https://api.github.com/repos/Punyajain-cmd/inspection-robots")
    if status == 200:
        print("exists", payload.get("html_url"))
        return
    if status != 404:
        raise SystemExit(f"lookup failed: {status}")
    status, payload = request(
        "POST",
        "https://api.github.com/user/repos",
        {
            "name": "inspection-robots",
            "description": "Design study of inspection robots for confined infrastructure: layout CAD, drawings, and a shop route.",
            "private": False,
            "has_issues": True,
            "has_wiki": False,
            "auto_init": False,
        },
    )
    if status not in (200, 201):
        raise SystemExit(f"create failed: {status} {payload}")
    print("created", payload.get("html_url"))


if __name__ == "__main__":
    main()

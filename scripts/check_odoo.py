"""Phase 0 gate: does an API key run as its own user on this Odoo server?

Usage:
    python scripts/check_odoo.py --url http://localhost:8069 --db kraken --key YOUR_KEY

Use the key of a normal user, not the administrator. Needs only Python itself.
"""

import argparse
import json
import urllib.error
import urllib.request


def call(url: str, db: str, key: str, model: str, method: str, **params):
    request = urllib.request.Request(
        f"{url.rstrip('/')}/json/2/{model}/{method}",
        data=json.dumps(params).encode(),
        headers={
            "Authorization": f"bearer {key}",
            "X-Odoo-Database": db,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        try:
            return error.code, json.load(error)
        except json.JSONDecodeError:
            return error.code, {"message": error.reason}
    except urllib.error.URLError as error:
        return 0, {"message": f"cannot reach {url}: {error.reason}"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--url", default="http://localhost:8069")
    parser.add_argument("--db", default="kraken")
    parser.add_argument("--key", required=True)
    args = parser.parse_args()

    status, who = call(args.url, args.db, args.key, "kraken.bridge", "whoami")
    if status != 200:
        print(f"FAILED ({status}): {who.get('message')}")
        print("Check the key, the database name and that kraken_bridge is installed.")
        return 1

    print(f"OK: this key runs as {who['name']} ({who['login']})")
    print("Groups:", ", ".join(who["groups"]) or "none")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""
Simple API client for the FastAPI service in this repository.

Usage examples (after running the API server at http://127.0.0.1:8000 and seeding DB):

  # Login using seeded admin user and print token
  python api_call/client.py login --email admin@example.com --password AdminPass123!

  # Get current user profile (uses provided creds to fetch a token, or --token)
  python api_call/client.py me --email admin@example.com --password AdminPass123!

  # List items (public)
  python api_call/client.py list-items

  # Create a new item (requires auth)
  python api_call/client.py create-item --title "New Title" --description "Desc" \
      --email alice@example.com --password AlicePass123!

  # Delete an item by id (requires owner or admin)
  python api_call/client.py delete-item --id 1 --email admin@example.com --password AdminPass123!

Environment variables:
  API_BASE_URL   Base URL of the API (default: http://127.0.0.1:8000)
  API_EMAIL      Default email to use for auth if not provided via CLI
  API_PASSWORD   Default password to use for auth if not provided via CLI

"""
import os
import sys
import argparse
from typing import Optional, Dict, Any

import requests

DEFAULT_BASE_URL = os.environ.get("API_BASE_URL", "http://127.0.0.1:8000")
DEFAULT_EMAIL = os.environ.get("API_EMAIL")
DEFAULT_PASSWORD = os.environ.get("API_PASSWORD")


def _req(method: str, url: str, **kwargs) -> requests.Response:
    try:
        resp = requests.request(method, url, timeout=15, **kwargs)
        return resp
    except requests.RequestException as e:
        print(f"Request error: {e}", file=sys.stderr)
        sys.exit(2)


def get_token(base_url: str, email: Optional[str], password: Optional[str]) -> str:
    if not email or not password:
        print("Email and password are required to obtain a token. Provide via CLI or environment.", file=sys.stderr)
        sys.exit(2)
    token_url = f"{base_url.rstrip('/')}/auth/token"
    data = {"username": email, "password": password}
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    resp = _req("POST", token_url, data=data, headers=headers)
    if resp.status_code != 200:
        print(f"Auth failed ({resp.status_code}): {resp.text}", file=sys.stderr)
        sys.exit(1)
    token = resp.json().get("access_token")
    if not token:
        print("Auth response did not include access_token", file=sys.stderr)
        sys.exit(1)
    return token


def auth_headers(token: str) -> Dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def cmd_login(args: argparse.Namespace) -> None:
    token = get_token(args.base_url, args.email or DEFAULT_EMAIL, args.password or DEFAULT_PASSWORD)
    print(token)


def cmd_me(args: argparse.Namespace) -> None:
    token = args.token or get_token(args.base_url, args.email or DEFAULT_EMAIL, args.password or DEFAULT_PASSWORD)
    url = f"{args.base_url.rstrip('/')}/users/me"
    resp = _req("GET", url, headers=auth_headers(token))
    if resp.status_code != 200:
        print(f"Error ({resp.status_code}): {resp.text}", file=sys.stderr)
        sys.exit(1)
    print(resp.json())


def cmd_list_items(args: argparse.Namespace) -> None:
    url = f"{args.base_url.rstrip('/')}/items/"
    params: Dict[str, Any] = {}
    if args.q:
        params["q"] = args.q
    if args.skip is not None:
        params["skip"] = args.skip
    if args.limit is not None:
        params["limit"] = args.limit
    resp = _req("GET", url, params=params)
    if resp.status_code != 200:
        print(f"Error ({resp.status_code}): {resp.text}", file=sys.stderr)
        sys.exit(1)
    print(resp.json())


def cmd_get_item(args: argparse.Namespace) -> None:
    url = f"{args.base_url.rstrip('/')}/items/{args.id}"
    resp = _req("GET", url)
    if resp.status_code != 200:
        print(f"Error ({resp.status_code}): {resp.text}", file=sys.stderr)
        sys.exit(1)
    print(resp.json())


def cmd_create_item(args: argparse.Namespace) -> None:
    token = args.token or get_token(args.base_url, args.email or DEFAULT_EMAIL, args.password or DEFAULT_PASSWORD)
    url = f"{args.base_url.rstrip('/')}/items/"
    payload = {"title": args.title, "description": args.description}
    resp = _req("POST", url, json=payload, headers=auth_headers(token))
    if resp.status_code not in (200, 201):
        print(f"Error ({resp.status_code}): {resp.text}", file=sys.stderr)
        sys.exit(1)
    print(resp.json())


def cmd_delete_item(args: argparse.Namespace) -> None:
    token = args.token or get_token(args.base_url, args.email or DEFAULT_EMAIL, args.password or DEFAULT_PASSWORD)
    url = f"{args.base_url.rstrip('/')}/items/{args.id}"
    resp = _req("DELETE", url, headers=auth_headers(token))
    if resp.status_code not in (200, 204):
        print(f"Error ({resp.status_code}): {resp.text}", file=sys.stderr)
        sys.exit(1)
    print({"status": "deleted", "id": args.id})


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="API client for the FastAPI service")
    p.add_argument("--base-url", default=DEFAULT_BASE_URL, help=f"API base URL (default: {DEFAULT_BASE_URL})")

    sub = p.add_subparsers(dest="cmd", required=True)

    # Shared auth options function
    def add_auth_options(sp):
        sp.add_argument("--email", help="Email (username) for auth; can also use API_EMAIL env")
        sp.add_argument("--password", help="Password for auth; can also use API_PASSWORD env")
        sp.add_argument("--token", help="Existing Bearer token to use instead of email/password")

    # login
    sp_login = sub.add_parser("login", help="Obtain and print JWT access token")
    add_auth_options(sp_login)
    sp_login.set_defaults(func=cmd_login)

    # me
    sp_me = sub.add_parser("me", help="Get current user profile")
    add_auth_options(sp_me)
    sp_me.set_defaults(func=cmd_me)

    # list-items
    sp_list = sub.add_parser("list-items", help="List items (supports search and pagination)")
    sp_list.add_argument("--q", help="Search query (title contains)")
    sp_list.add_argument("--skip", type=int, default=0)
    sp_list.add_argument("--limit", type=int, default=20)
    sp_list.set_defaults(func=cmd_list_items)

    # get-item
    sp_get = sub.add_parser("get-item", help="Get a single item by id")
    sp_get.add_argument("--id", type=int, required=True)
    sp_get.set_defaults(func=cmd_get_item)

    # create-item
    sp_create = sub.add_parser("create-item", help="Create a new item (requires auth)")
    add_auth_options(sp_create)
    sp_create.add_argument("--title", required=True)
    sp_create.add_argument("--description", default=None)
    sp_create.set_defaults(func=cmd_create_item)

    # delete-item
    sp_del = sub.add_parser("delete-item", help="Delete an item by id (owner or admin)")
    add_auth_options(sp_del)
    sp_del.add_argument("--id", type=int, required=True)
    sp_del.set_defaults(func=cmd_delete_item)

    return p


if __name__ == "__main__":
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)

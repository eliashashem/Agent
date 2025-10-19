import argparse
import json
from pathlib import Path
from .config import load_config
from .runner import run_agent
from .store import SecureStore


def main() -> None:
    parser = argparse.ArgumentParser(description="InboxCleanerAgent CLI")
    parser.add_argument(
        "--config",
        type=Path,
        required=True,
        help="Path to JSON/YAML config file",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Override config to perform a dry run",
    )

    subparsers = parser.add_subparsers(dest="command")

    auth_parser = subparsers.add_parser("auth", help="Store provider access token securely")
    auth_parser.add_argument("--provider", default="gmail", choices=["gmail"], help="Provider name")
    auth_parser.add_argument("--token", required=True, help="Access token to store (dev mode)")

    run_parser = subparsers.add_parser("run", help="Run the agent")
    run_parser.add_argument("--dry-run", action="store_true", help="Override config to perform a dry run")

    args = parser.parse_args()

    if args.command == "auth":
        store = SecureStore.default()
        if args.provider == "gmail":
            store.write_secret("gmail_token", args.token)
        print("Token stored.")
        return

    # default to run if no subcommand specified
    config = load_config(args.config)
    dry_run_flag = getattr(args, "dry_run", False)
    if dry_run_flag:
        config.preferences.dry_run = True

    report = run_agent(config)
    print(json.dumps(report, indent=2))

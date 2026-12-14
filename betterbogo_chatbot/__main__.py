import argparse
import logging
import sys

from betterbogo_chatbot.config import load_env_file
from betterbogo_chatbot.log import configure_logging


def main() -> None:
    load_env_file()
    parser = argparse.ArgumentParser(prog="betterbogo-chatbot")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("serve", help="Listen on 0.0.0.0:$PORT and serve GET /health")
    sub.add_parser("migrate", help="Apply migrations/0001_init.sql")
    sub.add_parser("ingest", help="City PDF ingest. Not in this session")
    args = parser.parse_args()

    configure_logging()
    if args.command == "serve":
        from betterbogo_chatbot.http import serve

        serve()
    elif args.command == "migrate":
        from betterbogo_chatbot.db import migrate

        migrate()
    else:
        logging.error("ingest starts in the next session, after /health passes")
        raise SystemExit(1)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        sys.exit(0)

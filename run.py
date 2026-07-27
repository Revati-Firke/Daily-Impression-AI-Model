#!/usr/bin/env python3
"""
Development convenience script.

Usage:
    python run.py              # Start web UI (dev server)
    python run.py --cli FILE   # Print CLI report
"""

from __future__ import annotations

import sys

from lemma_ai import config


def main() -> None:
    if len(sys.argv) >= 3 and sys.argv[1] == "--cli":
        from lemma_ai.parser import parse_log
        from lemma_ai.cli import print_report

        impressions = parse_log(sys.argv[2])
        if not impressions:
            print("No impression events found.")
            sys.exit(1)
        print_report(impressions)
    else:
        from lemma_ai.app import create_app

        app = create_app()
        print("\n" + "=" * 50)
        print("🧠 Lemma Impressions AI")
        print(f"   http://localhost:{config.FLASK_PORT}")
        print("=" * 50 + "\n")
        app.run(
            host=config.FLASK_HOST,
            port=config.FLASK_PORT,
            debug=config.FLASK_DEBUG,
        )


if __name__ == "__main__":
    main()

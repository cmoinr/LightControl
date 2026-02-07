"""
LightControl entry point.
"""

import argparse
import sys

from app import LightControlApp


def parse_args(argv):
    parser = argparse.ArgumentParser(description="LightControl")
    parser.add_argument("--minimized", action="store_true", help="Start minimized to tray")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv or sys.argv[1:])
    app = LightControlApp(start_minimized=args.minimized)
    return app.run()


if __name__ == "__main__":
    raise SystemExit(main())

import asyncio
import sys

from aerich.cli import main


def _ensure_event_loop():
    try:
        asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)


def run():
    _ensure_event_loop()
    sys.exit(main())


if __name__ == "__main__":
    run()

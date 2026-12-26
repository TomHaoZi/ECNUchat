"""Classic terminal entry point. The desktop imports the headless engine directly."""

from __future__ import annotations

import argparse
import asyncio
import sys

from src import PROJECT_NAME
from src.client_core.conversations import Incoming, split_dm_conv
from src.client_core.engine import ChatEngine
from src.client_core.media import IMAGE_PREVIEW_LIMIT
from src.client_core.transfers import CHUNK_WINDOW
from src.client_core.transport import BLOB_TIMEOUT

from src.terminal import (
    CommandResult, console, handle_line, legacy_command_loop, print_banner, status_line,
)


__all__ = [
    "BLOB_TIMEOUT", "CHUNK_WINDOW", "IMAGE_PREVIEW_LIMIT", "ChatEngine", "CommandResult",
    "Incoming", "async_main", "command_loop", "handle_line", "legacy_command_loop", "main",
    "print_banner", "split_dm_conv", "status_line",
]


async def command_loop(engine: ChatEngine) -> None:
    from src.ui import run_interface

    await run_interface(engine)


async def async_main(args: argparse.Namespace) -> None:
    engine = ChatEngine.open(args.user, args.password, args.db)
    uri = f"ws://{args.host}:{args.port}"
    try:
        await engine.connect(uri)
        await command_loop(engine)
    finally:
        await engine.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=PROJECT_NAME)
    parser.add_argument("--user", required=True)
    parser.add_argument("--password", required=True)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--db", default=None)
    args = parser.parse_args()
    if args.db is None:
        args.db = f"data/{args.user}.db"
    try:
        asyncio.run(async_main(args))
    except KeyboardInterrupt:
        sys.exit(0)
    except SystemExit:
        raise
    except Exception as exc:
        console.print(f"[bold red]{exc}[/bold red]")
        sys.exit(1)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Minimal client for Audacity's mod-script-pipe interface.

This script allows local automation against a running Audacity instance.
Audacity must have the mod-script-pipe module enabled.
"""

from __future__ import annotations

import argparse
import getpass
import os
import select
import sys
import time
from pathlib import Path


class AudacityPipeError(RuntimeError):
    pass


class AudacityPipeClient:
    def __init__(self, to_pipe: Path | None = None, from_pipe: Path | None = None):
        if to_pipe is None or from_pipe is None:
            to_pipe, from_pipe = self.default_pipes()
        self.to_pipe = to_pipe
        self.from_pipe = from_pipe

    @staticmethod
    def default_pipes() -> tuple[Path, Path]:
        if os.name == "nt":
            to_pipe = Path(r"\\.\pipe\ToSrvPipe")
            from_pipe = Path(r"\\.\pipe\FromSrvPipe")
            return to_pipe, from_pipe

        uid = os.getuid() if hasattr(os, "getuid") else getpass.getuser()
        to_pipe = Path(f"/tmp/audacity_script_pipe.to.{uid}")
        from_pipe = Path(f"/tmp/audacity_script_pipe.from.{uid}")
        return to_pipe, from_pipe

    def ensure_available(self) -> None:
        if not self.to_pipe.exists() or not self.from_pipe.exists():
            raise AudacityPipeError(
                "Audacity script pipes not found. Start Audacity and enable "
                "mod-script-pipe (Preferences -> Modules), then restart Audacity.\n"
                f"Expected to_pipe={self.to_pipe}\n"
                f"Expected from_pipe={self.from_pipe}"
            )

    def send(self, command: str, wait_s: float = 2.0) -> str:
        """Send one command and return text response."""
        self.ensure_available()

        try:
            to_fd = os.open(self.to_pipe, os.O_WRONLY | os.O_NONBLOCK)
        except OSError as exc:
            raise AudacityPipeError(
                "Audacity pipe is present but not accepting commands. "
                "Ensure Audacity is open, mod-script-pipe is enabled, and no modal dialogs are blocking it."
            ) from exc
        with os.fdopen(to_fd, "w", encoding="utf-8") as to_f:
            to_f.write(command.strip() + "\n")
            to_f.flush()

        fd = os.open(self.from_pipe, os.O_RDONLY | os.O_NONBLOCK)
        try:
            chunks: list[bytes] = []
            deadline = time.time() + wait_s
            quiet_deadline = None

            while time.time() < deadline:
                timeout = max(0.0, deadline - time.time())
                readable, _, _ = select.select([fd], [], [], timeout)
                if not readable:
                    break
                data = os.read(fd, 65536)
                if data:
                    chunks.append(data)
                    quiet_deadline = time.time() + 0.2
                    deadline = max(deadline, quiet_deadline)
                elif quiet_deadline is not None and time.time() >= quiet_deadline:
                    break

            return b"".join(chunks).decode("utf-8", errors="replace").strip()
        finally:
            os.close(fd)


def main() -> int:
    parser = argparse.ArgumentParser(description="Send commands to running Audacity.")
    parser.add_argument("command", nargs="?", default="Help:", help="Audacity command")
    parser.add_argument("--to-pipe", type=Path, default=None, help="Path to .to pipe")
    parser.add_argument("--from-pipe", type=Path, default=None, help="Path to .from pipe")
    parser.add_argument("--wait", type=float, default=2.0, help="Wait seconds for response")
    args = parser.parse_args()

    client = AudacityPipeClient(to_pipe=args.to_pipe, from_pipe=args.from_pipe)
    try:
        out = client.send(args.command, wait_s=args.wait)
    except AudacityPipeError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if out:
        print(out)
    else:
        print("(No response)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

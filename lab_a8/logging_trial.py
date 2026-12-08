"""Send one synthetic application event to an isolated loopback log receiver."""

import argparse
import hashlib
import json
import os
import socket
import socketserver
import sys
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID, uuid4


HOST = "127.0.0.1"
PORT = 18150
MAX_LINE = 4096
ROOT = Path("/lab/a815")
RECEIVER_ROOT = Path("/lab/a815-receipts")


def stamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def write_json(path: Path, content: dict) -> None:
    with path.open("x", encoding="utf-8") as stream:
        json.dump(content, stream, sort_keys=True)


class Receiver(socketserver.StreamRequestHandler):
    timeout = 3

    def handle(self) -> None:
        raw = self.rfile.readline(MAX_LINE + 1)
        if len(raw) > MAX_LINE or not raw.endswith(b"\n"):
            return
        try:
            event = json.loads(raw)
            if event["schema"] != "a815-application-event-v1" or event["event"] != "application_start":
                return
            event_id = str(UUID(event["event_id"]))
            write_json(RECEIVER_ROOT / f"{event_id}.json", {
                "schema": "a815-receiver-receipt-v1",
                "receiver_asset_id": os.environ["A815_RECEIVER_ASSET_ID"],
                "received_at": stamp(),
                "peer_address": self.client_address[0],
                "payload_sha256": hashlib.sha256(raw).hexdigest(),
                "event": event,
            })
        except (ValueError, TypeError, KeyError, FileExistsError):
            return
        self.wfile.write(b"stored\n")


def receive() -> None:
    if not os.environ.get("A815_RECEIVER_ASSET_ID"):
        raise ValueError("Receiver asset ID is required")
    RECEIVER_ROOT.mkdir(parents=True)
    with socketserver.TCPServer((HOST, PORT), Receiver) as server:
        (RECEIVER_ROOT / "ready").touch(exist_ok=False)
        server.serve_forever()


def emit(profile: str) -> str:
    forwarding = json.loads((ROOT / "forwarding.json").read_text(encoding="utf-8"))
    if forwarding != {"host": HOST, "port": PORT, "transport": "tcp", "enabled": True}:
        raise ValueError("Forwarding configuration must target the isolated loopback receiver")
    output = ROOT / profile
    output.mkdir(parents=True)
    event = {
        "schema": "a815-application-event-v1",
        "event_id": str(uuid4()),
        "source_asset_id": socket.gethostname(),
        "emitted_at": stamp(),
        "event": "application_start",
        "message": "Synthetic A.8.15 service startup",
    }
    raw = json.dumps(event, sort_keys=True).encode("utf-8") + b"\n"
    log = output / "application.log"
    log.write_bytes(raw)
    log.chmod(0o644)
    digest = hashlib.sha256(raw).hexdigest()
    (output / "application.sha256").write_bytes(digest.encode("ascii") + b"\n")
    write_json(output / "application-seal.json", {
        "schema": "a815-log-seal-v1",
        "event_id": event["event_id"],
        "source_asset_id": event["source_asset_id"],
        "artifact": log.name,
        "encoding": "UTF-8/LF",
        "sealed_at": stamp(),
        "byte_length": len(raw),
        "sha256": digest,
    })
    if profile != "incomplete":
        with socket.create_connection((forwarding["host"], forwarding["port"]), timeout=3) as client:
            client.sendall(raw)
            with client.makefile("rb") as response:
                if response.readline(32) != b"stored\n":
                    raise RuntimeError("Lab receiver did not acknowledge the event")
    if profile == "mixed":
        with log.open("ab") as stream:
            stream.write(b"event=changed-after-integrity-seal\n")
    return event["event_id"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    subcommands.add_parser("receive")
    subcommands.add_parser("configure")
    reader = subcommands.add_parser("receipt")
    reader.add_argument("event_id", type=UUID)
    sender = subcommands.add_parser("emit")
    sender.add_argument("profile", choices=("conforming", "mixed", "incomplete"))
    args = parser.parse_args()
    if args.command == "receive":
        receive()
    elif args.command == "configure":
        ROOT.mkdir(parents=True, exist_ok=True)
        write_json(ROOT / "forwarding.json", {"host": HOST, "port": PORT, "transport": "tcp", "enabled": True})
    elif args.command == "receipt":
        path = RECEIVER_ROOT / f"{args.event_id}.json"
        sys.stdout.buffer.write(path.read_bytes() if path.is_file() else b"null")
    else:
        print(emit(args.profile))


if __name__ == "__main__":
    main()

"""Command-line entry points for repeatable local operations."""

import argparse
import json
from dataclasses import asdict

from commercepulse.common.config import get_settings
from commercepulse.common.logging import configure_logging
from commercepulse.database.connection import get_engine
from commercepulse.ingestion.engine import ingest_all
from commercepulse.ingestion.sample_data import generate_sample_dataset


def main() -> None:
    parser = argparse.ArgumentParser(prog="commercepulse")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("generate-sample")
    ingest = subparsers.add_parser("ingest")
    ingest.add_argument("--mode", choices=("synthetic", "real"), default=None)
    ingest.add_argument("--chunk-size", type=int, default=25_000)
    args = parser.parse_args()
    settings = get_settings()
    configure_logging(settings.cp_log_level)
    if args.command == "generate-sample":
        print(json.dumps(generate_sample_dataset(settings.sample_data_dir), indent=2))
        return
    mode = args.mode or settings.cp_data_mode
    directory = settings.sample_data_dir if mode == "synthetic" else settings.raw_data_dir
    execution_id, results = ingest_all(get_engine(), directory, mode, args.chunk_size)
    print(json.dumps({"execution_id": str(execution_id), "results": [asdict(r) for r in results]}, indent=2))


if __name__ == "__main__":
    main()

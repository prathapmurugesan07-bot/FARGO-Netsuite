from __future__ import annotations

import os
from typing import Dict, Optional

from dotenv import load_dotenv

from extract import NetSuiteClient
from load.tables import TABLES
from load.utils import (
    create_blob_service_client,
    create_run_context,
    build_raw_blob_name,
    get_required_env_var,
    get_optional_env_var,
    upload_dataframe,
)

load_dotenv()

RAW_CONTAINER_DEFAULT = "raw"


def run_raw_ingestion(tables: Optional[Dict[str, str]] = None) -> Dict[str, int]:
    """
    Extract all NetSuite tables and upload timestamped CSV snapshots
    to the raw container.

    Blob path: netsuite/YYYY/MM/DD/<table>_<run_time>.csv
    """
    tables = tables or TABLES

    client = NetSuiteClient(
        account_id      = get_required_env_var("ACCOUNT_ID"),
        consumer_key    = get_required_env_var("CONSUMER_KEY"),
        consumer_secret = get_required_env_var("CONSUMER_SECRET"),
        token_id        = get_required_env_var("TOKEN_ID"),
        token_secret    = get_required_env_var("TOKEN_SECRET"),
    )
    blob_service_client = create_blob_service_client()
    raw_container       = get_optional_env_var("AZURE_RAW_CONTAINER_NAME", RAW_CONTAINER_DEFAULT)
    ctx                 = create_run_context()

    summary: Dict[str, int] = {}
    failed:  list[str]      = []

    print(f"[START] NetSuite raw ingestion — {ctx['run_time']}")
    print(f"[INFO]  Tables: {len(tables)}")

    for table, query in tables.items():
        print(f"[EXTRACT] {table}")
        try:
            df        = client.query(query)
            blob_name = build_raw_blob_name(ctx, table)
            upload_dataframe(df, blob_service_client, raw_container, blob_name, label=table)
            summary[table] = len(df)
        except Exception as exc:
            print(f"[ERROR] {table}: {exc}")
            failed.append(table)

    _print_summary(summary, failed)
    return summary


def _print_summary(summary: Dict[str, int], failed: list[str]) -> None:
    print("\n[SUMMARY]")
    for table, count in summary.items():
        print(f"  OK      {table:<40} {count:>6} rows")
    for table in failed:
        print(f"  FAILED  {table}")
    print(f"\n  {len(summary)} succeeded / {len(failed)} failed")


if __name__ == "__main__":
    run_raw_ingestion()

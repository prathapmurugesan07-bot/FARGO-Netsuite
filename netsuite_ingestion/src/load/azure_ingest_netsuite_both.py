from __future__ import annotations
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from typing import Dict, Optional

from dotenv import load_dotenv

from extract import NetSuiteClient
from load.tables import TABLES
from load.utils import (
    create_blob_service_client,
    create_run_context,
    build_raw_blob_name,
    build_staging_blob_name,
    get_required_env_var,
    get_optional_env_var,
    normalize_dataframe,
    upload_dataframe,
)

load_dotenv()

RAW_CONTAINER_DEFAULT      = "raw"
NETSUITE_CONTAINER_DEFAULT = "netsuite"


def run_raw_and_staging_ingestion(
    tables: Optional[Dict[str, str]] = None,
) -> Dict[str, int]:
    """
    Fetch each NetSuite table once and upload to both containers.

    raw container      : netsuite/YYYY/MM/DD/<table>_<run_time>.csv
    netsuite container : <table>.csv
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
    netsuite_container  = get_optional_env_var(
        "AZURE_NETSUITE_CONTAINER_NAME", NETSUITE_CONTAINER_DEFAULT
    )
    ctx = create_run_context()

    summary: Dict[str, int] = {}
    failed:  list[str]      = []

    print(f"[START] NetSuite ingestion (raw + staging) — {ctx['run_time']}")
    print(f"[INFO]  Tables: {len(tables)}")

    for table, query in tables.items():
        print(f"[EXTRACT] {table}")
        try:
            raw_df  = client.query(query)
            norm_df = normalize_dataframe(raw_df)

            upload_dataframe(
                raw_df,
                blob_service_client,
                raw_container,
                build_raw_blob_name(ctx, table),
                label=f"raw/{table}",
            )
            upload_dataframe(
                norm_df,
                blob_service_client,
                netsuite_container,
                build_staging_blob_name(table),
                label=f"netsuite/{table}",
            )

            summary[table] = len(raw_df)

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
    run_raw_and_staging_ingestion()

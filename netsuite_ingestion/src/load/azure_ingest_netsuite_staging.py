from __future__ import annotations

from typing import Dict, Optional

import pandas as pd
from dotenv import load_dotenv

from extract import NetSuiteClient
from load.tables import TABLES
from load.utils import (
    create_blob_service_client,
    create_run_context,
    build_staging_blob_name,
    get_required_env_var,
    get_optional_env_var,
    normalize_dataframe,
    upload_dataframe,
)

load_dotenv()

NETSUITE_CONTAINER_DEFAULT = "netsuite"


def run_staging_ingestion(
    tables: Optional[Dict[str, str]] = None,
    dataframes: Optional[Dict[str, pd.DataFrame]] = None,
) -> Dict[str, int]:
    """
    Upload normalised latest CSV snapshots to the netsuite container.
    Blobs are always overwritten (latest-only pattern).

    Blob path: <table>.csv

    If dataframes are provided they are used directly (no re-fetch).
    """
    tables = tables or TABLES

    client = NetSuiteClient(
        account_id      = get_required_env_var("ACCOUNT_ID"),
        consumer_key    = get_required_env_var("CONSUMER_KEY"),
        consumer_secret = get_required_env_var("CONSUMER_SECRET"),
        token_id        = get_required_env_var("TOKEN_ID"),
        token_secret    = get_required_env_var("TOKEN_SECRET"),
    )
    blob_service_client  = create_blob_service_client()
    netsuite_container   = get_optional_env_var(
        "AZURE_NETSUITE_CONTAINER_NAME", NETSUITE_CONTAINER_DEFAULT
    )
    ctx = create_run_context()

    summary: Dict[str, int] = {}
    failed:  list[str]      = []

    print(f"[START] NetSuite staging ingestion — {ctx['run_time']}")
    print(f"[INFO]  Tables: {len(tables)}")

    for table, query in tables.items():
        print(f"[EXTRACT] {table}")
        try:
            df      = dataframes.get(table) if dataframes else None
            df      = df if df is not None else client.query(query)
            norm_df = normalize_dataframe(df)

            blob_name = build_staging_blob_name(table)
            upload_dataframe(
                norm_df, blob_service_client, netsuite_container, blob_name, label=table
            )
            summary[table] = len(norm_df)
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
    run_staging_ingestion()

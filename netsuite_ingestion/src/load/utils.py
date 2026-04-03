from __future__ import annotations

import os
import re
from datetime import datetime
from io import BytesIO
from typing import Dict

import pandas as pd
from azure.storage.blob import BlobServiceClient, ContentSettings


# ── Environment ───────────────────────────────────────────────────────────────

def get_required_env_var(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value.strip()


def get_optional_env_var(name: str, default: str) -> str:
    value = os.getenv(name)
    return value.strip() if value else default


# ── Run context ───────────────────────────────────────────────────────────────

def create_run_context() -> Dict[str, str]:
    now = datetime.utcnow()
    return {
        "year":     now.strftime("%Y"),
        "month":    now.strftime("%m"),
        "day":      now.strftime("%d"),
        "run_time": now.strftime("%Y%m%d_%H%M%S"),
    }


# ── Blob paths ────────────────────────────────────────────────────────────────

BLOB_PREFIX = "netsuite"


def build_raw_blob_name(ctx: Dict[str, str], table: str) -> str:
    """netsuite/YYYY/MM/DD/<table>_<run_time>.csv"""
    return (
        f"{BLOB_PREFIX}/{ctx['year']}/{ctx['month']}/{ctx['day']}"
        f"/{table}_{ctx['run_time']}.csv"
    )


def build_staging_blob_name(table: str) -> str:
    """<table>.csv — always latest, always overwritten"""
    return f"{table}.csv"


# ── Column normalisation ──────────────────────────────────────────────────────

def normalize_column_name(column: object) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9_]+", "_", str(column))
    normalized = re.sub(r"_+", "_", normalized)
    return normalized.lower().strip("_")


def normalize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    result.columns = [normalize_column_name(c) for c in result.columns]
    return result


# ── Azure Blob ────────────────────────────────────────────────────────────────

def create_blob_service_client() -> BlobServiceClient:
    account = get_required_env_var("AZURE_STORAGE_ACCOUNT")
    key     = get_required_env_var("AZURE_STORAGE_KEY")
    return BlobServiceClient(
        account_url=f"https://{account}.blob.core.windows.net",
        credential=key,
    )


def upload_dataframe(
    df: pd.DataFrame,
    blob_service_client: BlobServiceClient,
    container: str,
    blob_name: str,
    label: str,
) -> None:
    if df is None or df.empty:
        print(f"[SKIP] {label} is empty")
        return

    print(f"[UPLOAD] {label} -> {container}/{blob_name} ({len(df)} rows)")
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    blob_client = blob_service_client.get_blob_client(
        container=container, blob=blob_name
    )
    blob_client.upload_blob(
        BytesIO(csv_bytes),
        length=len(csv_bytes),
        overwrite=True,
        content_settings=ContentSettings(content_type="text/csv; charset=utf-8"),
    )
    print(f"[DONE]   {label}")

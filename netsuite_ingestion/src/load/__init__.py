from .azure_ingest_netsuite import run_raw_ingestion
from .azure_ingest_netsuite_staging import run_staging_ingestion
from .azure_ingest_netsuite_both import run_raw_and_staging_ingestion

__all__ = [
    "run_raw_ingestion",
    "run_staging_ingestion",
    "run_raw_and_staging_ingestion",
]

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd
import requests
from requests_oauthlib import OAuth1


BATCH_SIZE = 1000


class NetSuiteClient:
    """
    Thin wrapper around the NetSuite SuiteQL REST API.
    Handles OAuth1 authentication and paginated query execution.
    """

    def __init__(
        self,
        account_id: str,
        consumer_key: str,
        consumer_secret: str,
        token_id: str,
        token_secret: str,
    ) -> None:
        self._account_id = account_id
        self._auth = OAuth1(
            consumer_key,
            consumer_secret,
            token_id,
            token_secret,
            signature_method="HMAC-SHA256",
            realm=account_id,
        )
        self._base_url = (
            f"https://{account_id}.suitetalk.api.netsuite.com"
            f"/services/rest/query/v1/suiteql"
        )

    def _fetch_page(self, query: str, offset: int) -> Dict[str, Any]:
        response = requests.post(
            self._base_url,
            auth=self._auth,
            headers={
                "Content-Type": "application/json",
                "Prefer": "transient",
            },
            json={"q": query},
            params={"limit": BATCH_SIZE, "offset": offset},
        )
        if response.status_code != 200:
            raise RuntimeError(
                f"SuiteQL request failed [{response.status_code}]: {response.text[:400]}"
            )
        return response.json()

    def query(self, query: str) -> pd.DataFrame:
        """
        Execute a SuiteQL query with automatic pagination.
        Returns all rows as a DataFrame.
        """
        rows: List[Dict[str, Any]] = []
        offset = 0

        while True:
            data = self._fetch_page(query, offset)
            items = data.get("items", [])
            rows.extend(items)

            if not data.get("hasMore", False):
                break

            offset += BATCH_SIZE

        df = pd.DataFrame(rows)
        if not df.empty and "links" in df.columns:
            df = df.drop(columns=["links"])

        return df

    def get_table(self, table: str) -> pd.DataFrame:
        """Fetch all rows from a named table."""
        return self.query(f"SELECT * FROM {table}")

    def get_row_count(self, table: str) -> int:
        """Return total row count for a table."""
        result = self.query(f"SELECT COUNT(*) AS count FROM {table}")
        if result.empty:
            return 0
        return int(result.iloc[0]["count"])

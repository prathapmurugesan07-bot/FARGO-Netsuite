from __future__ import annotations

from typing import Dict


TABLES: Dict[str, str] = {
    # Transactions
    "transaction":                    "SELECT * FROM transaction",
    "transactionline":                "SELECT * FROM transactionline",
    "invoice":                        "SELECT * FROM invoice",
    "creditmemo":                     "SELECT * FROM creditmemo",
    "salesorder":                     "SELECT * FROM salesorder",
    "purchaseorder":                  "SELECT * FROM purchaseorder",
    "expensereport":                  "SELECT * FROM expensereport",
    "customerpayment":                "SELECT * FROM customerpayment",
    # Master data
    "customer":                       "SELECT * FROM customer",
    "account":                        "SELECT * FROM account",
    "subsidiary":                     "SELECT * FROM subsidiary",
    "currency":                       "SELECT * FROM currency",
    "item":                           "SELECT * FROM item",
    "contact":                        "SELECT * FROM contact",
    # Reference / FX
    "consolidatedexchangerate":       "SELECT * FROM consolidatedexchangerate",
    "currencyrate":                   "SELECT * FROM currencyrate",
    "customersubsidiaryrelationship": "SELECT * FROM customersubsidiaryrelationship",
}

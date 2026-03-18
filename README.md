# NetSuite Repo

This folder contains the NetSuite-specific assets extracted from the main workspace.

## Contents

- `Netsuite_ingestion.ipynb`
- `netsuite_tables.csv`

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Update `.env` with the NetSuite credentials and connection settings used by your notebook.

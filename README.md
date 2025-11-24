# BLS Injury & Illness Masterfile (2022–2023)

Simple ETL pipeline that:
- Downloads public injury/illness time series files from BLS
- Filters data for years 2022–2023
- Joins datasets on primary keys
- Produces a single master CSV for reporting tools (e.g. Power Query)

## Structure
- `src/main.py` – main ETL script
- `data/raw/` – raw downloaded files
- `data/processed/` – final master file

## Usage
```bash
python src/main.py

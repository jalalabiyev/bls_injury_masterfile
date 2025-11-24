# build_master.py
import pandas as pd
from pathlib import Path

# Path
BASE_DIR = Path("/home/jako/Desktop/upwork_data/projects/bls_injury_masterfile/data/raw")

def load_table(filename: str) -> pd.DataFrame:
    path = BASE_DIR / filename
    df = pd.read_csv(path, sep="\t", dtype=str, low_memory=False)
    df.columns = df.columns.str.strip()
    return df

def choose(col_list, candidates):
    """Verilən namizədlərdən birinci tapılan sütun adını qaytarır."""
    for c in candidates:
        if c in col_list:
            return c
    return None

def build_master():
    print("→ Loading data file...")
    data = load_table("is.data.1.AllData")

    # year filter 2022–2023
    data["year"] = data["year"].astype(int)
    data = data[(data["year"] >= 2022) & (data["year"] <= 2023)]
    print(f"   rows after year filter: {len(data)}")

    print("→ Loading mapping files...")
    maps = {
        "series":      load_table("is.series"),
        "industry":    load_table("is.industry"),
        "area":        load_table("is.area"),
        "data_type":   load_table("is.data_type"),
        "case_type":   load_table("is.case_type"),
        "supersector": load_table("is.supersector"),
        "period":      load_table("is.seasonal"),  # period info buradadır
    }

    # --- series merge ---
    print("→ Merging series...")
    if "series_id" in data.columns and "series_id" in maps["series"].columns:
        data = data.merge(maps["series"], on="series_id", how="left")

    # --- industry merge ---
    print("→ Merging industry...")
    ind = maps["industry"].copy()
    ind_name_col = choose(ind.columns, ["industry_name", "industry_text"])
    if "industry_code" in data.columns and "industry_code" in ind.columns and ind_name_col:
        data = data.merge(
            ind[["industry_code", ind_name_col]].rename(
                columns={ind_name_col: "industry_name"}
            ),
            on="industry_code",
            how="left",
        )

    # --- area merge  ---
    print("→ Merging area...")
    area = maps["area"].copy()
    area_name_col = choose(area.columns, ["area_name", "area_text"])
    if "area_code" in data.columns and "area_code" in area.columns and area_name_col:
        data = data.merge(
            area[["area_code", area_name_col]].rename(
                columns={area_name_col: "area_name"}
            ),
            on="area_code",
            how="left",
        )
    else:
        print(" area_name tapılmadı, area merge atlandı")

    # --- data_type merge ---
    print("→ Merging data_type...")
    dt = maps["data_type"].copy()
    dt_text_col = choose(dt.columns, ["data_type_text", "data_type_name"])
    if "data_type_code" in data.columns and "data_type_code" in dt.columns and dt_text_col:
        data = data.merge(
            dt[["data_type_code", dt_text_col]].rename(
                columns={dt_text_col: "data_type"}
            ),
            on="data_type_code",
            how="left",
        )

    # --- case_type merge ---
    print("→ Merging case_type...")
    ct = maps["case_type"].copy()
    ct_text_col = choose(ct.columns, ["case_type_text", "case_type_name"])
    if "case_type_code" in data.columns and "case_type_code" in ct.columns and ct_text_col:
        data = data.merge(
            ct[["case_type_code", ct_text_col]].rename(
                columns={ct_text_col: "case_type"}
            ),
            on="case_type_code",
            how="left",
        )

    # --- supersector merge ---
    print("→ Merging supersector...")
    ss = maps["supersector"].copy()
    ss_name_col = choose(ss.columns, ["supersector_name"])
    if "supersector_code" in data.columns and "supersector_code" in ss.columns and ss_name_col:
        data = data.merge(
            ss[["supersector_code", ss_name_col]],
            on="supersector_code",
            how="left",
        )

    # --- period / seasonal info 
    print("→ Merging period/season info...")
    per = maps["period"].copy()
    per_name_col = choose(per.columns, ["period_name", "seasonal_text"])
    if "period" in data.columns and "period" in per.columns and per_name_col:
        data = data.merge(
            per[["period", per_name_col]],
            on="period",
            how="left",
        )

    # Output
    out_dir = BASE_DIR.parent / "processed"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "bls_injury_master_2022_2023.csv"

    print(f"→ Saving to {out_path}")
    data.to_csv(out_path, index=False)
    print("✓ Done")

if __name__ == "__main__":
    build_master()

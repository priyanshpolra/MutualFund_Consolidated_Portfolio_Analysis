import pandas as pd

FILE_PATH = "/Users/priyanshpolara/Downloads/Monthly Portfolio.xlsx"
AMC_NAME = "Axis Mutual Fund"
SOURCE_MONTH = "December 2025"
REPORTING_DATE = "2025-12-31"

OUTPUT_CSV = "Qonfido_Axis_MF_Consolidated_Portfolio_Dec_2025.csv"

xls = pd.ExcelFile(FILE_PATH)
sheet_names = xls.sheet_names

all_records = []

INVALID_KEYWORDS = [
    "sub total",
    "total",
    "debt instruments",
    "equity instruments",
    "listed",
    "awaiting",
    "reverse repo"
]

def to_float(x):
    try:
        if pd.isna(x):
            return None
        return float(str(x).replace(",", "").replace("%", "").strip())
    except:
        return None

def infer_instrument_type(name, isin):
    name = str(name).lower()
    isin = str(isin).upper() if pd.notna(isin) else ""

    if isin.startswith(("IN0020", "IN0021", "IN0022")):
        return "Government Securities"

    if isin.startswith(("IN0028", "IN0029")):
        return "State Development Loans"

    if isin.startswith(("IN0025", "IN0026")):
        return "Treasury Bills"

    if isin.startswith("INE"):
        return "Corporate Debt"

    if any(k in name for k in ["treps", "repo", "commercial paper", "cd"]):
        return "Money Market"

    return "Other"

for sheet in sheet_names:
    if sheet.lower() == "index":
        continue

    df = pd.read_excel(xls, sheet_name=sheet)

    for _, row in df.iterrows():
        instrument_name = row.iloc[1]
        isin = row.iloc[2]
        market_value = to_float(row.iloc[5])
        portfolio_pct = to_float(row.iloc[6])

        if pd.isna(instrument_name):
            continue

        name_clean = str(instrument_name).strip()
        name_lower = name_clean.lower()

        if any(k in name_lower for k in INVALID_KEYWORDS):
            continue

        if market_value is None and portfolio_pct is None:
            continue

        record = {
            "Source AMC": AMC_NAME,
            "Source Month": SOURCE_MONTH,
            "AMC Name": AMC_NAME,
            "Scheme Name": sheet,
            "Instrument Name": name_clean,
            "Instrument Type": infer_instrument_type(name_clean, isin),
            "ISIN": isin if pd.notna(isin) else "NA",
            "Market Value / Amount Invested": market_value if market_value is not None else "NA",
            "% of Portfolio": portfolio_pct if portfolio_pct is not None else "NA",
            "Reporting Date": REPORTING_DATE
        }

        all_records.append(record)

final_df = pd.DataFrame(all_records)

final_df.to_csv(OUTPUT_CSV, index=False)
print(f"\n✅ New versioned) CSV file created: {OUTPUT_CSV}")

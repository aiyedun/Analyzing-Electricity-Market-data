from pathlib import Path
import pandas as pd

# ---- FILES ----
folder_path = "DataBase_Gas"
output_folder = "Columns"
output_file = "GasPrices_Columns.csv"
files = ["MIBGAS_Data_2023.csv",
         "MIBGAS_Data_2024.csv",
         "MIBGAS_Data_2025.csv"]

dfs = []

for f in files:
    # Correct path !!
    file_path = Path(folder_path) / f
    
    # Read CSV using semicolon separator, skip the first line
    df = pd.read_csv(file_path, sep=";", skiprows=1)

    # Clean column names
    df.columns = df.columns.str.strip().str.replace('"', '')

    # Keep only needed columns
    df = df[["Trading day", "MIBGAS Daily Price [EUR/MWh]"]]
    
    # Rename to lowercase 'datetime'
    df = df.rename(columns={
        "Trading day": "datetime",
        "MIBGAS Daily Price [EUR/MWh]": "GasPriceEUR/MWh"
    })

    # Convert to datetime format
    df["datetime"] = pd.to_datetime(df["datetime"], dayfirst=True)

    dfs.append(df)

# ---- COMBINE ALL FILES ----
combined = pd.concat(dfs, ignore_index=True)

# ---- REMOVE DUPLICATE DATES ----
combined = combined.drop_duplicates(subset="datetime")

# ---- FILTER DATE RANGE ----
start = "2023-09-01"
end = "2025-08-31"
combined = combined[(combined["datetime"] >= start) &
                    (combined["datetime"] <= end)]

# ---- SORT ----
combined = combined.sort_values("datetime")

# ============================================================
# ==== ADD HOURLY DATA (duplicate daily price for every hour)
# ============================================================

# Create hourly datetime index
hourly_index = pd.date_range(
    start="2023-09-01 00:00",
    end="2025-08-31 23:00",
    freq="H"
)
hourly_df = pd.DataFrame({"datetime": hourly_index})

# Merge daily → hourly, using backward fill (use today's price for all 24h)
combined = pd.merge_asof(
    hourly_df.sort_values("datetime"),
    combined.sort_values("datetime"),
    on="datetime",
    direction="backward"
)

# ---- ENSURE OUTPUT FOLDER EXISTS ----
Path(output_folder).mkdir(parents=True, exist_ok=True)

# ---- SAVE RESULT ----
output = Path(output_folder) / output_file
combined.to_csv(output, index=False)
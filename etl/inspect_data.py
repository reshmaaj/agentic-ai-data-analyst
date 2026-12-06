
from pathlib import Path
import pandas as pd

# Locate the raw data folder
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

# All nine Olist CSV files
csv_files = sorted(DATA_DIR.glob("*.csv"))

print("OLIST DATASET INSPECTION")

if len(csv_files) != 9:
    raise ValueError(f"Expected 9 CSV files, found {len(csv_files)}")

for file_path in csv_files:
    print(f"\n{'-' * 65}")
    print(f"FILE: {file_path.name}")
    print("-" * 65)

    df = pd.read_csv(file_path, low_memory=False)

    print(f"Rows: {df.shape[0]:,}")
    print(f"Columns: {df.shape[1]}")
    print(f"Memory usage: {df.memory_usage(deep=True).sum() / (1024 ** 2):.2f} MB")

    print("\nCOLUMN NAMES:")
    print(list(df.columns))

    print("\nDATA TYPES:")
    print(df.dtypes.to_string())

    print("\nMISSING VALUES:")
    missing = df.isnull().sum()
    missing = missing[missing > 0]

    if missing.empty:
        print("No missing values")
    else:
        print(missing.to_string())

    print(f"\nDuplicate rows: {df.duplicated().sum():,}")

    print("\nSAMPLE RECORDS:")
    print(df.head(3).to_string(index=False))

print("\n" + "-" * 65)
print("DATASET INSPECTION COMPLETED")
print("-" * 65)

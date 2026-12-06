import pandas as pd
from database import get_connection

# Load cleaned dataset
df = pd.read_csv("data/product_quality_control_cleaned.csv")

# Calculate defect rate
df["defect_rate"] = (df["units_defective"] / df["sample_size"]) * 100

# Select columns matching our MySQL table
columns = [
    "inspection_id",
    "batch_id",
    "machine_id",
    "shift",
    "supplier_name",
    "product_category",
    "product_id",
    "sample_size",
    "units_defective",
    "defect_rate",
    "spec_dimension_mm",
    "tolerance_mm",
    "process_temp_c",
    "inspection_result"
]

df = df[columns]

# Convert missing values to SQL NULL
df = df.astype(object).where(pd.notna(df), None)

# Prepare SQL query
query = """
INSERT INTO production_records (
    inspection_id,
    batch_id,
    machine_id,
    shift,
    supplier_name,
    product_category,
    product_id,
    sample_size,
    units_defective,
    defect_rate,
    spec_dimension_mm,
    tolerance_mm,
    process_temp_c,
    inspection_result
)
VALUES (%s, %s, %s, %s, %s, %s, %s,
        %s, %s, %s, %s, %s, %s, %s)
"""

# Insert records
connection = get_connection()
cursor = connection.cursor()

try:
    records = [
        tuple(
            value.item() if hasattr(value, "item") else value
            for value in row
        )
        for row in df.itertuples(index=False, name=None)
    ]

    cursor.executemany(query, records)
    connection.commit()

    print(f"Successfully inserted {cursor.rowcount} records!")

except Exception as e:
    connection.rollback()
    print("Error:", e)

finally:
    cursor.close()
    connection.close()
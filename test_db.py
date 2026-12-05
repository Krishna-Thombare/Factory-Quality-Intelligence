from database import get_connection
from database import get_production_records

connection = get_connection()

# Confirm MySQL connection
if connection.is_connected():
    print("MySQL connection successful!")

connection.close()

# Retrieve historical records from MySQL.
df = get_production_records()

print("Total records:", len(df))
print(df.head())
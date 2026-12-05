import mysql.connector
from dotenv import load_dotenv
import os
import pandas as pd

load_dotenv()

# Establish Connection with MySQL
def get_connection():
    connection = mysql.connector.connect(
        host=os.getenv("HOSTNAME"),
        user=os.getenv("USERNAME"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("DATABASE_NAME")
    )

    return connection

# Get prediction records
def get_production_records():
    connection = get_connection()

    try:
        query = "SELECT * FROM production_records"

        df = pd.read_sql(query, connection)

        return df

    finally:
        connection.close()
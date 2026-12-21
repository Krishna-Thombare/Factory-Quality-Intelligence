import mysql.connector
from dotenv import load_dotenv
import os
import pandas as pd
import streamlit as st
from pathlib import Path

load_dotenv()

# Get configuration from .env or Streamlit secrets
def get_config(key):
    value = os.getenv(key)

    if value is not None:
        return value

    try:
        return st.secrets[key]
    except Exception as e:
        raise RuntimeError(f"Missing configuration: {key}") from e

# Establish secure TiDB connection
def get_connection():
    ca_path = Path(__file__).parent / "certs" / "tidb-ca.pem"

    connection = mysql.connector.connect(
        host=get_config("HOSTNAME"),
        port=int(get_config("PORT")),
        user=get_config("USERNAME"),
        password=get_config("MYSQL_PASSWORD"),
        database=get_config("DATABASE_NAME"),
        ssl_ca=str(ca_path),
        ssl_verify_cert=True,
        ssl_verify_identity=True
    )

    return connection

# Get production records
def get_production_records():
    connection = get_connection()

    try:
        query = "SELECT * FROM production_records"
        df = pd.read_sql(query, connection)
        return df

    finally:
        connection.close()

# Save predictions
def save_prediction(prediction_type, input_data, predicted_value):
    connection = get_connection()
    cursor = connection.cursor()

    query = """
    INSERT INTO prediction_history (
        prediction_type,
        sample_size,
        machine_id,
        shift,
        supplier_name,
        product_category,
        product_id,
        spec_dimension_mm,
        tolerance_mm,
        process_temp_c,
        predicted_value
    )
    VALUES (%s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s)
    """

    values = (
        prediction_type,
        input_data["sample_size"],
        input_data["machine_id"],
        input_data["shift"],
        input_data["supplier_name"],
        input_data["product_category"],
        input_data["product_id"],
        input_data["spec_dimension_mm"],
        input_data["tolerance_mm"],
        input_data["process_temp_c"],
        str(predicted_value)
    )

    try:
        cursor.execute(query, values)
        connection.commit()

    finally:
        cursor.close()
        connection.close()

# Get prediction history
def get_prediction_history():
    connection = get_connection()

    try:
        query = """
        SELECT *
        FROM prediction_history
        ORDER BY created_at DESC
        """

        df = pd.read_sql(query, connection)
        return df

    finally:
        connection.close()

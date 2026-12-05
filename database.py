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

# Save Predictions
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


# Get Prediction History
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
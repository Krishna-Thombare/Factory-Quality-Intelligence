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
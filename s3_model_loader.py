import boto3
import joblib
import streamlit as st

from io import BytesIO

"""Connects to private S3 bucket.
   Downloads the requested .joblib file.
   Loads the model directly into Python memory.
   Caches the loaded model so it isn't downloaded on every Streamlit rerun."""


@st.cache_resource
def get_s3_client():

    return boto3.client(
        "s3",
        aws_access_key_id=st.secrets["AWS_ACCESS_KEY_ID"],
        aws_secret_access_key=st.secrets["AWS_SECRET_ACCESS_KEY"],
        region_name=st.secrets["AWS_DEFAULT_REGION"]
    )

@st.cache_resource
def load_model_from_s3(model_filename):

    s3 = get_s3_client()

    response = s3.get_object(
        Bucket=st.secrets["S3_BUCKET_NAME"],
        Key=f"models/{model_filename}"
    )

    model_bytes = BytesIO(response["Body"].read())

    return joblib.load(model_bytes)

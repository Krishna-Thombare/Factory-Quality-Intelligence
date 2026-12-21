
import streamlit as st
import pandas as pd
import joblib

from database import save_prediction, get_prediction_history, get_production_records
from sklearn.neighbors import NearestNeighbors

from s3_model_loader import load_model_from_s3

# Streamlit Configuration
st.set_page_config(
    page_title="Factory Quality Intelligence",
    page_icon="🏭",
    layout="wide"
)

# Load Trained Models from Amazon S3
duration_model = load_model_from_s3(
    "linear_regression_pipeline.joblib"
)

logistic_model = load_model_from_s3(
    "logistic_regression_pipeline.joblib"
)

knn_artifacts = load_model_from_s3(
    "knn_similarity_model.joblib"
)

# Extract fitted KNN preprocessor
knn_preprocessor = knn_artifacts["preprocessor"]

# Retrieve Historical Records from MySQL
knn_df = get_production_records()

if knn_df.empty:
    st.error(
        "No historical production records found in MySQL. "
        "Please import production records before using the application."
    )
    st.stop()

# Prepare KNN Historical Data
knn_features = [
    "sample_size",
    "machine_id",
    "shift",
    "supplier_name",
    "product_category",
    "product_id",
    "spec_dimension_mm",
    "tolerance_mm",
    "process_temp_c"
]

knn_df = knn_df.reset_index(drop=True)
knn_X = knn_df[knn_features].copy()
knn_X = knn_X.reset_index(drop=True)

# Transform historical records using fitted preprocessor
knn_processed = knn_preprocessor.transform(knn_X)

# Build NearestNeighbors search index
knn_model = NearestNeighbors(
    n_neighbors=min(5, len(knn_X)),
    metric="euclidean"
)

knn_model.fit(knn_processed)

# Session State

if "duration_prediction" not in st.session_state:
    st.session_state.duration_prediction = None

if "failure_prediction" not in st.session_state:
    st.session_state.failure_prediction = None

if "similar_batches" not in st.session_state:
    st.session_state.similar_batches = None

# Application Header
st.title("🏭 Factory Quality Intelligence System")
st.markdown(
    """
    An intelligent manufacturing quality system that helps
    estimate inspection duration, predict production batch
    outcomes, and identify similar historical batches.
    """
)
st.divider()

# Similar Batch Retrieval Function
def find_similar_batches(new_batch, n_neighbors=5):
    new_batch_df = pd.DataFrame([new_batch])

    # Transform new production input
    processed_data = knn_preprocessor.transform(new_batch_df)

    # Identify exact historical matches
    exact_matches = knn_X.index[
        knn_X.eq(new_batch_df.iloc[0]).all(axis=1)
    ].tolist()

    # Exclude exact matches from similarity results
    available_records = len(knn_X) - len(exact_matches)

    if available_records <= 0:
        return pd.DataFrame()

    search_count = min(
        n_neighbors + len(exact_matches),
        len(knn_X)
    )

    distances, indices = knn_model.kneighbors(
        processed_data,
        n_neighbors=search_count
    )

    results_indices = []
    results_distances = []

    for idx, distance in zip(indices[0], distances[0]):
        if idx not in exact_matches:
            results_indices.append(idx)
            results_distances.append(distance)

        if len(results_indices) == n_neighbors:
            break

    results = knn_df.iloc[results_indices].copy()
    results["distance"] = results_distances

    return results

# Production Quality Prediction

st.header("Production Quality Prediction")
st.caption(
    "Enter production and product details to generate "
    "inspection duration estimates, batch predictions, "
    "and historical similarity results."
)

with st.form("production_prediction_form"):
    st.subheader("Production Information")
    col1, col2 = st.columns(2)

    with col1:
        sample_size = st.number_input(
            "Sample Size",
            min_value=1,
            value=125
        )

        machine_ids = sorted(
            knn_df["machine_id"].dropna().unique()
        )

        machine_id = st.selectbox(
            "Machine ID",
            options=machine_ids
        )

        shift = st.selectbox(
            "Shift",
            ["Morning", "Afternoon", "Night"]
        )

        supplier_names = sorted(
            knn_df["supplier_name"].dropna().unique()
        )

        supplier_name = st.selectbox(
            "Supplier Name",
            options=supplier_names
        )

        product_categories = sorted(
            knn_df["product_category"].dropna().unique()
        )

        product_category = st.selectbox(
            "Product Category",
            options=product_categories
        )

    with col2:
        product_ids = sorted(
            knn_df["product_id"].dropna().unique()
        )

        product_id = st.selectbox(
            "Product ID",
            options=product_ids
        )

        spec_dimension_mm = st.number_input(
            "Specification Dimension (mm)",
            value=520.0
        )

        tolerance_mm = st.number_input(
            "Tolerance (mm)",
            value=0.5
        )

        process_temp_c = st.number_input(
            "Process Temperature (°C)",
            value=190.1
        )

    st.divider()

    col1, col2, col3 = st.columns(3)

    with col1:
        duration_submitted = st.form_submit_button(
            "Predict Inspection Duration"
        )

    with col2:
        failure_submitted = st.form_submit_button(
            "Predict Batch Result"
        )

    with col3:
        similar_submitted = st.form_submit_button(
            "Find Similar Batches"
        )

    # Prepare Input Data
    if duration_submitted or failure_submitted or similar_submitted:

        input_data = pd.DataFrame([{
            "sample_size": sample_size,
            "machine_id": machine_id,
            "shift": shift,
            "supplier_name": supplier_name,
            "product_category": product_category,
            "product_id": product_id,
            "spec_dimension_mm": spec_dimension_mm,
            "tolerance_mm": tolerance_mm,
            "process_temp_c": process_temp_c
        }])

        # Linear Regression - Inspection Duration
        if duration_submitted:
            duration_input = pd.DataFrame({
                "sample_size": [sample_size]
            })

            prediction = duration_model.predict(
                duration_input
            )[0]

            prediction = max(0, prediction)

            st.session_state.duration_prediction = prediction

            save_prediction(
                "Linear Regression",
                input_data.iloc[0].to_dict(),
                f"{prediction:.2f} minutes"
            )

        # Logistic Regression - Batch Result
        if failure_submitted:
            prediction = logistic_model.predict(
                input_data
            )[0]

            result = "FAIL" if prediction == 1 else "PASS"
            st.session_state.failure_prediction = result

            save_prediction(
                "Logistic Regression",
                input_data.iloc[0].to_dict(),
                result
            )

        # NearestNeighbors - Similar Batch Search
        if similar_submitted:
            results = find_similar_batches(
                input_data.iloc[0].to_dict()
            )

            st.session_state.similar_batches = results

            save_prediction(
                "NearestNeighbors",
                input_data.iloc[0].to_dict(),
                f"{len(results)} similar batches found"
            )

# Display Prediction Results
st.divider()
st.header("Prediction Results")

# Linear Regression Result
if st.session_state.duration_prediction is not None:
    st.subheader("Linear Regression")

    st.success(
        f"Estimated Inspection Duration: "
        f"{st.session_state.duration_prediction:.2f} minutes"
    )

# Logistic Regression Result
if st.session_state.failure_prediction is not None:
    st.subheader("Logistic Regression")

    if st.session_state.failure_prediction == "FAIL":
        st.error("Predicted Batch Result: FAIL")

    else:
        st.success("Predicted Batch Result: PASS")

# NearestNeighbors Result
if st.session_state.similar_batches is not None:
    st.subheader("NearestNeighbors - Similar Historical Batches")

    if not st.session_state.similar_batches.empty:
        st.dataframe(
            st.session_state.similar_batches[[
                "inspection_id",
                "batch_id",
                "machine_id",
                "product_id",
                "inspection_result",
                "defect_rate",
                "distance"
            ]],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "No other historical batches were available "
            "for similarity comparison."
        )

# Prediction History 
st.divider()
st.header("Prediction History")

if st.button("Refresh Prediction History"):
    history_df = get_prediction_history()

    if not history_df.empty:
        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No prediction history available.")

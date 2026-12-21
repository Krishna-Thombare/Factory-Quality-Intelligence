# **Factory Quality Intelligence System - Machine Learning**

The Factory Quality Intelligence System uses Machine Learning Algorithms to help manufacturing teams understand production quality, estimate inspection time, predict quality outcomes, and identify patterns from historical production data. The application combines Python, Scikit-learn, MySQL, and Streamlit to provide an interactive platform for quality analysis and prediction.

---

## **✨ Features**

1. **Inspection Time Estimation:** Predicts the expected inspection duration using **Linear Regression**.
2. **Production Quality Prediction:** Predicts whether a production batch is likely to Pass or Fail using **Logistic Regression**.
3. **Similar Batch Identification:** Finds historically similar production batches using **K-Nearest Neighbors (KNN)**.
4. **Historical Data Storage:** Stores and retrieves production records and prediction history using **MySQL.**
5. **Interactive Dashboard:** Provides a user-friendly interface through **Streamlit**.

---

## **🤖 Machine Learning Models**

| Sr. No | Model | Purpose |
|:---:|---|---|
| 1. | Linear Regression | Predicts inspection duration |
| 2. | Logistic Regression | Predicts production quality (Pass/Fail) |
| 3. | K-Nearest Neighbors (KNN) | Identifies similar historical production batches |

---

## **🛠️ Tech Stack**

- **Programming Language:** Python
- **Machine Learning:** Scikit-learn
- **Data Analysis:** Pandas, NumPy
- **Visualization:** Matplotlib
- **Database:** MySQL
- **Frontend:** Streamlit
- **Model Serialization:** Joblib
- **Development Environment:** VS Code, Jupyter Notebook

---

## **🔗 Streamlit Link**
https://factory-quality-intelligence-system.streamlit.app

---

## **⚙️ Installation & Setup**

### 1. Clone the Repository

```bash
git clone https://github.com/Krishna-Thombare/Factory-Quality-Intelligence.git
cd Factory-Quality-Intelligence
```

### 2. Create and Activate Virtual Environment

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL Database

- Update the MySQL database connection settings in `database.py`.
- Import the production dataset into the database:

```bash
python import_data.py
```

### 5. Run the Application

```bash
streamlit run app.py
```

---

### 👤 **Developed by: Krishna Thombare**


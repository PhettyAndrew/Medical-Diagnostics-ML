import streamlit as st
import numpy as np
import joblib

# Load trained model
model = joblib.load("electrolyte_analyzer_rf_model.joblib")

# Streamlit page config
st.set_page_config(page_title="Electrolyte Imbalance Prediction", page_icon="🧪")

st.title("Electrolyte Imbalance Prediction")
st.markdown("Enter patient electrolyte levels to predict possible imbalance.")

# Input form
with st.form("electrolyte_form"):
    age = st.number_input("Age", min_value=1, max_value=120, value=30)
    gender = st.selectbox("Gender", ["Male", "Female"])
    
    st.subheader("Electrolyte Test Results:")
    sodium = st.number_input("Sodium (mmol/L)", value=140.0)
    potassium = st.number_input("Potassium (mmol/L)", value=4.2)
    chloride = st.number_input("Chloride (mmol/L)", value=102.0)
    calcium = st.number_input("Calcium (mg/dL)", value=9.5)
    magnesium = st.number_input("Magnesium (mg/dL)", value=2.0)
    phosphate = st.number_input("Phosphate (mg/dL)", value=3.5)
    
    submitted = st.form_submit_button("Predict")

if submitted:
    # Encode gender: Male = 0, Female = 1
    gender_encoded = 0 if gender == "Male" else 1

    input_features = np.array([[age, gender_encoded, sodium, potassium, chloride, calcium, magnesium, phosphate]])
    prediction = model.predict(input_features)[0]

    st.markdown("### 🧾 Prediction Result:")
    if prediction == 1:
        st.error("Electrolyte Imbalance Detected")
    else:
        st.success("No Electrolyte Imbalance Detected")

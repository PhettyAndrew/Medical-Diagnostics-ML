import streamlit as st
from model_utils import MammoClassifier
from db_utils import init_db_connection, save_prediction
import datetime
from PIL import Image
import io

# Initialize model and DB
@st.cache_resource
def load_model():
    return MammoClassifier('best_resnet_model.pth')

classifier = load_model()
conn = init_db_connection()

# App UI
st.title("Breast Cancer Mammography Classifier")
st.write("Upload a mammogram image for analysis")

# Patient information form
with st.form("patient_info"):
    col1, col2 = st.columns(2)
    with col1:
        patient_id = st.text_input("Patient ID", max_chars=20)
        age = st.number_input("Age", min_value=18, max_value=100, value=50)
    with col2:
        breast_density = st.selectbox("Breast Density", [1, 2, 3, 4], 
                                    help="1: Mostly fatty, 4: Extremely dense")
        laterality = st.radio("Laterality", ["Left", "Right"])
        view = st.selectbox("View", ["CC", "MLO"])
    
    uploaded_file = st.file_uploader("Mammogram Image", type=["jpg", "png", "jpeg"])
    notes = st.text_area("Clinical Notes")
    
    submitted = st.form_submit_button("Analyze Image")

# Prediction and saving results
if submitted and uploaded_file is not None:
    image_bytes = uploaded_file.getvalue()
    
    # Display image
    st.image(Image.open(io.BytesIO(image_bytes)), caption="Uploaded Mammogram", width=300)
    
    # Make prediction
    with st.spinner('Analyzing image...'):
        prediction, probs = classifier.predict_image(image_bytes)
        benign_prob = probs[0]
        malignant_prob = probs[1]
    
    # Show results
    st.subheader("Prediction Results")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Prediction", prediction)
    with col2:
        st.metric("Confidence", f"{max(probs)*100:.1f}%")
    
    st.write(f"Benign probability: {benign_prob*100:.1f}%")
    st.write(f"Malignant probability: {malignant_prob*100:.1f}%")
    
    # Save to database
    prediction_data = {
        'patient_id': patient_id,
        'age': age,
        'breast_density': breast_density,
        'laterality': laterality,
        'view': view,
        'prediction': prediction,
        'benign_prob': benign_prob,
        'malignant_prob': malignant_prob,
        'notes': notes
    }
    
    try:
        save_prediction(conn, prediction_data, image_bytes)
        st.success("Results saved to database!")
    except Exception as e:
        st.error(f"Error saving to database: {str(e)}")

# Close DB connection when done
conn.close()
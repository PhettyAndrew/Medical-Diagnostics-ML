import mysql.connector
from datetime import datetime
import streamlit as st

@st.cache_resource
def init_db_connection():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="",
        database="mammo_db"
    )

def create_table(conn):
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS predictions (
        id INT AUTO_INCREMENT PRIMARY KEY,
        patient_id VARCHAR(50),
        age INT,
        breast_density INT,
        laterality VARCHAR(10),
        view VARCHAR(10),
        prediction VARCHAR(20),
        benign_prob FLOAT,
        malignant_prob FLOAT,
        image LONGBLOB,
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.commit()

def save_prediction(conn, data, image_bytes):
    cursor = conn.cursor()
    query = """
    INSERT INTO predictions (
        patient_id, age, breast_density, laterality, view, 
        prediction, benign_prob, malignant_prob, image, notes
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    values = (
        data['patient_id'], data['age'], data['breast_density'],
        data['laterality'], data['view'], data['prediction'],
        data['benign_prob'], data['malignant_prob'], 
        image_bytes, data['notes']
    )
    cursor.execute(query, values)
    conn.commit()
    return cursor.lastrowid
import sqlite3
import os
from datetime import datetime

db_path = "backend/data/leadflow.db"
os.makedirs(os.path.dirname(db_path), exist_ok=True)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Create table if it doesn't exist (though main.py should have done it)
cursor.execute('''
CREATE TABLE IF NOT EXISTS leads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT,
    address TEXT,
    city TEXT,
    niche TEXT,
    rating REAL DEFAULT 0.0,
    review_count INTEGER DEFAULT 0,
    website TEXT,
    website_status TEXT DEFAULT 'no_website',
    latitude REAL,
    longitude REAL,
    health_score INTEGER DEFAULT 0,
    mobile_friendly BOOLEAN DEFAULT 0,
    page_speed_score INTEGER DEFAULT 0,
    has_whatsapp BOOLEAN DEFAULT 0,
    has_booking_form BOOLEAN DEFAULT 0,
    has_course_list BOOLEAN DEFAULT 0,
    has_online_appointments BOOLEAN DEFAULT 0,
    audit_notes TEXT,
    outreach_status TEXT DEFAULT 'pending',
    whatsapp_sent BOOLEAN DEFAULT 0,
    sms_sent BOOLEAN DEFAULT 0,
    email_sent BOOLEAN DEFAULT 0,
    last_contact_date DATETIME,
    personalized_message TEXT,
    objection_handler TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
''')

leads = [
    ("Dr. Batra's Skin Clinic", "+919876543210", "South Ext, Delhi", "Delhi", "skin_doctor", 4.5, 120, None, "no_website", 28.567, 77.222),
    ("Sharma Real Estate", "+919988776655", "Andheri West, Mumbai", "Mumbai", "real_estate", 4.2, 50, "http://sharmarealestate.in", "insecure", 19.113, 72.823),
    ("Gupta Coaching Classes", "+919122334455", "Jayanagar, Bangalore", "Bangalore", "coaching", 4.8, 200, None, "no_website", 12.925, 77.589)
]

for lead in leads:
    cursor.execute('''
    INSERT INTO leads (name, phone, address, city, niche, rating, review_count, website, website_status, latitude, longitude)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', lead)

conn.commit()
conn.close()
print("Seed data inserted successfully!")

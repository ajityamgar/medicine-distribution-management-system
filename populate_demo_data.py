import sqlite3
from werkzeug.security import generate_password_hash
import os

def populate_demo_data():
    os.makedirs('database', exist_ok=True)
    db = sqlite3.connect('database/medicine_system.db')
    cursor = db.cursor()

    print("Adding demo medicines to database...")

    demo_medicines = [
        ('Paracetamol 500mg', 'Painkillers', 5.50, 500),
        ('Amoxicillin 250mg', 'Antibiotics', 12.00, 300),
        ('Ibuprofen 400mg', 'Painkillers', 8.75, 400),
        ('Ciprofloxacin 500mg', 'Antibiotics', 15.00, 250),
        ('Vitamin C 1000mg', 'Vitamins', 6.00, 600),
        ('Vitamin D3 2000IU', 'Vitamins', 10.00, 450),
        ('Omeprazole 20mg', 'Gastro', 18.00, 350),
        ('Metformin 500mg', 'Diabetes', 7.50, 500),
        ('Aspirin 75mg', 'Cardiovascular', 4.00, 800),
        ('Cetrizine 10mg', 'Antihistamines', 3.50, 700),
        ('Dettol Antiseptic Liquid', 'Antiseptics', 45.00, 200),
        ('Azithromycin 500mg', 'Antibiotics', 25.00, 180),
        ('Multivitamin Tablets', 'Vitamins', 12.50, 400),
        ('Ranitidine 150mg', 'Gastro', 8.00, 300),
        ('Losartan 50mg', 'Cardiovascular', 22.00, 250),
        ('Dolo 650mg', 'Painkillers', 6.50, 600),
        ('Crocin Advance', 'Painkillers', 7.00, 550),
        ('Betadine Solution', 'Antiseptics', 35.00, 150),
        ('Insulin Glargine', 'Diabetes', 450.00, 80),
        ('Atorvastatin 10mg', 'Cardiovascular', 15.00, 300)
    ]

    for medicine in demo_medicines:
        cursor.execute('''INSERT INTO medicines (name, category, price, stock)
                         VALUES (?, ?, ?, ?)''', medicine)

    print(f"Added {len(demo_medicines)} demo medicines")

    demo_customers = [
        ('John Doe', 'City Medical Store', '9876543210', 'john@citymedical.com',
         'Mumbai, Maharashtra', '27AAAAA0000A1Z5', generate_password_hash('customer123'), 'approved'),
        ('Sarah Smith', 'Health Plus Pharmacy', '9876543211', 'sarah@healthplus.com',
         'Delhi, Delhi', '07BBBBB0000B2Z6', generate_password_hash('customer123'), 'approved'),
        ('Raj Kumar', 'MediCare Center', '9876543212', 'raj@medicare.com',
         'Bangalore, Karnataka', '29CCCCC0000C3Z7', generate_password_hash('customer123'), 'pending')
    ]

    for customer in demo_customers:
        cursor.execute('''INSERT INTO customers (name, store_name, mobile, email, location, gst, password_hash, status)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?)''', customer)

    print(f"Added {len(demo_customers)} demo customers")

    db.commit()
    db.close()

    print("\nDemo data populated successfully!")
    print("\nDemo Customer Credentials:")
    print("1. Email: john@citymedical.com | Password: customer123 (Approved)")
    print("2. Email: sarah@healthplus.com | Password: customer123 (Approved)")
    print("3. Email: raj@medicare.com | Password: customer123 (Pending Approval)")
    print("\nAdmin Credentials:")
    print("Email: admin@medidist.com | Password: admin123")

if __name__ == '__main__':
    populate_demo_data()

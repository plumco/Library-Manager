#!/usr/bin/env python3
"""
Demo Data Generator for PDF Library Manager
Creates sample database entries for testing the interface
(No actual PDF files needed)
"""

import sqlite3
from datetime import datetime, timedelta
import random
import os

def create_demo_data():
    """Create demo database with sample PDF entries"""
    
    db_path = "pdf_library.db"
    
    # Sample filenames
    sample_files = [
        ("Annual_Report_2025.pdf", "Reports", 2500000),
        ("Employee_Handbook.pdf", "HR", 1800000),
        ("Product_Manual_v2.pdf", "Manuals", 5200000),
        ("Marketing_Strategy.pdf", "Marketing", 3100000),
        ("Financial_Statement_Q1.pdf", "Finance", 1500000),
        ("Technical_Specification.pdf", "Technical", 4200000),
        ("Meeting_Minutes_Jan.pdf", "Meetings", 850000),
        ("Project_Proposal_Alpha.pdf", "Projects", 2100000),
        ("Training_Materials.pdf", "Training", 6500000),
        ("Contract_Template.pdf", "Legal", 950000),
        ("Sales_Presentation.pdf", "Sales", 3800000),
        ("Budget_Forecast_2026.pdf", "Finance", 1200000),
        ("Customer_Survey_Results.pdf", "Research", 2800000),
        ("IT_Security_Policy.pdf", "IT", 1650000),
        ("Compliance_Guidelines.pdf", "Legal", 2200000),
        ("Performance_Review_Template.pdf", "HR", 780000),
        ("Product_Roadmap_2026.pdf", "Planning", 1900000),
        ("Vendor_Agreement.pdf", "Procurement", 1100000),
        ("Quarterly_Newsletter_Q1.pdf", "Communications", 4500000),
        ("Risk_Assessment_Report.pdf", "Risk Management", 2400000),
    ]
    
    # Additional random files
    categories = ["Work", "Personal", "Research", "Archive", "Downloads", "Books", "Manuals", "Invoices"]
    prefixes = ["Report", "Document", "File", "Summary", "Overview", "Analysis", "Study", "Guide"]
    years = [2023, 2024, 2025, 2026]
    
    # Create connection
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Initialize database
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pdfs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filepath TEXT UNIQUE NOT NULL,
            filename TEXT NOT NULL,
            file_size INTEGER NOT NULL,
            date_added TEXT NOT NULL,
            category TEXT DEFAULT 'Uncategorized',
            file_hash TEXT NOT NULL,
            page_count INTEGER DEFAULT 0
        )
    ''')
    
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_filename ON pdfs(filename)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_hash ON pdfs(file_hash)')
    
    # Clear existing data
    cursor.execute('DELETE FROM pdfs')
    
    print("Creating demo database with sample PDF entries...")
    
    # Add sample files
    base_date = datetime.now() - timedelta(days=180)
    
    for i, (filename, category, size) in enumerate(sample_files):
        date_added = (base_date + timedelta(days=i*3)).strftime("%Y-%m-%d %H:%M:%S")
        filepath = f"/home/user/Documents/{category}/{filename}"
        file_hash = f"demo_hash_{i:04d}"
        page_count = random.randint(5, 150)
        
        cursor.execute('''
            INSERT INTO pdfs (filepath, filename, file_size, date_added, category, file_hash, page_count)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (filepath, filename, size, date_added, category, file_hash, page_count))
    
    # Add more random files
    for i in range(50):
        idx = len(sample_files) + i
        prefix = random.choice(prefixes)
        year = random.choice(years)
        month = random.randint(1, 12)
        category = random.choice(categories)
        filename = f"{prefix}_{year}_{month:02d}_{random.randint(1,99):02d}.pdf"
        size = random.randint(500000, 8000000)
        date_added = (base_date + timedelta(days=idx*2)).strftime("%Y-%m-%d %H:%M:%S")
        filepath = f"/home/user/Documents/{category}/{year}/{filename}"
        file_hash = f"demo_hash_{idx:04d}"
        page_count = random.randint(3, 200)
        
        try:
            cursor.execute('''
                INSERT INTO pdfs (filepath, filename, file_size, date_added, category, file_hash, page_count)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (filepath, filename, size, date_added, category, file_hash, page_count))
        except sqlite3.IntegrityError:
            # Skip duplicates
            pass
    
    conn.commit()
    
    # Get count
    cursor.execute('SELECT COUNT(*) FROM pdfs')
    count = cursor.fetchone()[0]
    
    conn.close()
    
    print(f"✓ Demo database created with {count} sample PDF entries")
    print(f"✓ Database saved to: {os.path.abspath(db_path)}")
    print("\nNow run the application:")
    print("  python pdf_library_manager.py")
    print("\nNote: These are sample entries - files don't actually exist on disk")
    print("      You can still test search, categorization, and export features!")

if __name__ == "__main__":
    create_demo_data()

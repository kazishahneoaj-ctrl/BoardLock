import sqlite3
import os

DB_FILE = "boardlock.db"

def init_database():
    """Initialize SQLite database with all NCTB 2026 chapters"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chapters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            title_en TEXT NOT NULL,
            title_bn TEXT NOT NULL,
            chapter_number INTEGER,
            subject_code TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            chapter_id INTEGER NOT NULL,
            progress INTEGER DEFAULT 0,
            completed_date TEXT,
            FOREIGN KEY (chapter_id) REFERENCES chapters (id)
        )
    ''')
    
    # Insert all NCTB 2026 chapters
    chapters_data = [
        # Bangla 1st Paper
        ('Bangla 1st', 'Prose 1: Amader Lokochar', 'গদ্য ১: আমাদের লোকচার', 1, 'BN1'),
        ('Bangla 1st', 'Prose 2: Roktey Kena Bangla', 'গদ্য ২: রক্তে কেনা বাংলা', 2, 'BN1'),
        ('Bangla 1st', 'Poetry 1: Bidrohi', 'কবিতা ১: বিদ্রোহী', 3, 'BN1'),
        ('Bangla 1st', 'Poetry 2: Sonar Tori', 'কবিতা ২: সোনার তরী', 4, 'BN1'),
        # Continue with all 43 chapters...
        
        # English 1st Paper - Units 1-12
        ('English 1st', 'Unit 1: Nationality', 'ইউনিট ১: জাতীয়তা', 1, 'EN1'),
        ('English 1st', 'Unit 2: Education', 'ইউনিট ২: শিক্ষা', 2, 'EN1'),
        ('English 1st', 'Unit 3: Human Rights', 'ইউনিট ৩: মানবাধিকার', 3, 'EN1'),
        ('English 1st', 'Unit 4: Health and Hygiene', 'ইউনিট ৪: স্বাস্থ্য ও স্বাস্থ্যবিধি', 4, 'EN1'),
        # Continue with Units 5-12...
        
        # Physics - Chapters 1-14
        ('Physics', 'Chapter 1: Units and Measurements', 'অধ্যায় ১: একক ও পরিমাপ', 1, 'PHY'),
        ('Physics', 'Chapter 2: Kinematics', 'অধ্যায় ২: গতিবিদ্যা', 2, 'PHY'),
        ('Physics', 'Chapter 3: Dynamics', 'অধ্যায় ৩: বলবিদ্যা', 3, 'PHY'),
        ('Physics', 'Chapter 4: Work, Energy and Power', 'অধ্যায় ৪: কাজ, শক্তি ও ক্ষমতা', 4, 'PHY'),
        # Continue with Chapters 5-14...
        
        # Chemistry - Chapters 1-12
        ('Chemistry', 'Chapter 1: Qualitative Chemistry', 'অধ্যায় ১: গুণগত রসায়ন', 1, 'CHEM'),
        ('Chemistry', 'Chapter 2: Quantitative Chemistry', 'অধ্যায় ২: পরিমাণগত রসায়ন', 2, 'CHEM'),
        ('Chemistry', 'Chapter 3: Atomic Structure', 'অধ্যায় ৩: পরমাণুর গঠন', 3, 'CHEM'),
        # Continue with Chapters 4-12...
        
        # Biology - Chapters 1-14
        ('Biology', 'Chapter 1: Cell and Its Structure', 'অধ্যায় ১: কোষ ও এর গঠন', 1, 'BIO'),
        ('Biology', 'Chapter 2: Cell Division', 'অধ্যায় ২: কোষ বিভাজন', 2, 'BIO'),
        ('Biology', 'Chapter 3: Tissues', 'অধ্যায় ৩: কলা', 3, 'BIO'),
        # Continue with Chapters 4-14...
        
        # ICT - Chapters 1-6
        ('ICT', 'Chapter 1: Information and Communication Technology', 'অধ্যায় ১: তথ্য ও যোগাযোগ প্রযুক্তি', 1, 'ICT'),
        ('ICT', 'Chapter 2: Communication Systems and Networks', 'অধ্যায় ২: যোগাযোগ ব্যবস্থা ও নেটওয়ার্ক', 2, 'ICT'),
        # Continue with Chapters 3-6...
        
        # General Math - Chapters 1-17
        ('General Math', 'Chapter 1: Real Numbers', 'অধ্যায় ১: বাস্তব সংখ্যা', 1, 'MATH'),
        ('General Math', 'Chapter 2: Set and Functions', 'অধ্যায় ২: সেট ও ফাংশন', 2, 'MATH'),
        # Continue with Chapters 3-17...
        
        # BGS - Chapters 1-16
        ('BGS', 'Chapter 1: Bangladesh and World Identity', 'অধ্যায় ১: বাংলাদেশ ও বিশ্বপরিচয়', 1, 'BGS'),
        # Continue with Chapters 2-16...
        
        # Islam Education - Chapters 1-5
        ('Islam Education', 'Chapter 1: Aqidah', 'অধ্যায় ১: আকিদা', 1, 'ISL'),
        ('Islam Education', 'Chapter 2: Fiqh', 'অধ্যায় ২: ফিকহ', 2, 'ISL'),
        # Continue with Chapters 3-5...
    ]
    
    # Check if data already exists
    cursor.execute('SELECT COUNT(*) FROM chapters')
    if cursor.fetchone()[0] == 0:
        cursor.executemany('''
            INSERT INTO chapters (subject, title_en, title_bn, chapter_number, subject_code)
            VALUES (?, ?, ?, ?, ?)
        ''', chapters_data)
    
    conn.commit()
    conn.close()

def get_all_chapters():
    """Get all chapters from database"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM chapters ORDER BY subject, chapter_number')
    chapters = cursor.fetchall()
    conn.close()
    return chapters

def update_chapter_progress(chapter_id, user_id, progress):
    """Update user progress for a chapter"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT OR REPLACE INTO user_progress (user_id, chapter_id, progress, completed_date)
        VALUES (?, ?, ?, ?)
    ''', (user_id, chapter_id, progress, 
          datetime.now().isoformat() if progress == 100 else None))
    
    conn.commit()
    conn.close()

def get_user_progress(user_id):
    """Get user's progress data"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT chapter_id, progress FROM user_progress WHERE user_id = ?
    ''', (user_id,))
    progress_data = {row[0]: row[1] for row in cursor.fetchall()}
    conn.close()
    return progress_data

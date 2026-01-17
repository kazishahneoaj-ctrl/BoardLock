import streamlit as st
import sqlite3
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import json
import time
from database import init_database, get_all_chapters, update_chapter_progress, get_user_progress
from gemini_api import GeminiAPI
from translations import get_text, LANGUAGES
from utils import load_css, create_progress_charts

# Page config
st.set_page_config(
    page_title="BoardLock - NCTB 2026",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Load CSS
load_css()

# Initialize session state
if 'language' not in st.session_state:
    st.session_state.language = 'en'
if 'user_id' not in st.session_state:
    st.session_state.user_id = 1
if 'current_page' not in st.session_state:
    st.session_state.current_page = 'Home'

# Initialize database and API
init_database()
gemini = GeminiAPI()

def language_toggle():
    """Language toggle button in top-right"""
    col1, col2, col3 = st.columns([6, 1, 1])
    with col3:
        current_lang = "🇧🇩 বাং" if st.session_state.language == 'en' else "🇺🇸 ENG"
        if st.button(current_lang, key="lang_toggle", help="Switch Language"):
            st.session_state.language = 'bn' if st.session_state.language == 'en' else 'en'
            st.rerun()

def navigation_bar():
    """Bottom navigation bar"""
    st.markdown('<div class="nav-spacer"></div>', unsafe_allow_html=True)
    
    nav_items = [
        ('Home', '🏠', 'হোম'),
        ('Library', '📚', 'লাইব্রেরি'),
        ('AI Planner', '🤖', 'রুটিন'),
        ('Analytics', '📊', 'পরিসংখ্যান'),
        ('Profile', '👤', 'প্রোফাইল')
    ]
    
    nav_html = '<div class="bottom-nav">'
    cols = st.columns(5)
    
    for i, (page, icon, bn_name) in enumerate(nav_items):
        with cols[i]:
            display_name = bn_name if st.session_state.language == 'bn' else page
            active_class = "nav-active" if st.session_state.current_page == page else ""
            
            if st.button(f"{icon}\n{display_name}", key=f"nav_{page}", 
                        help=display_name, use_container_width=True):
                st.session_state.current_page = page
                st.rerun()

def home_page():
    """Main dashboard page"""
    lang = st.session_state.language
    
    # Hero section
    st.markdown(f"""
    <div class="hero-section">
        <h1 class="hero-title">{get_text('welcome', lang)}</h1>
        <p class="hero-subtitle">{get_text('subtitle', lang)}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Progress overview
    progress_data = get_user_progress(st.session_state.user_id)
    total_chapters = len(get_all_chapters())
    completed = sum(1 for p in progress_data.values() if p == 100)
    overall_progress = (completed / total_chapters) * 100 if total_chapters > 0 else 0
    
    # Motivational message
    if overall_progress == 0:
        insult_text = ("তোর সিলেবাস কি তোর বাবা শেষ করবে? বই খোল হারামী!" 
                      if lang == 'bn' else 
                      "Is your dad gonna finish the syllabus? Open a book, slacker!")
        st.markdown(f"""
        <div class="insult-box">
            <h2>🔥 {insult_text}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    # Progress metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>{get_text('overall_progress', lang)}</h3>
            <h2>{overall_progress:.1f}%</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <h3>{get_text('completed_chapters', lang)}</h3>
            <h2>{completed}/{total_chapters}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <h3>{get_text('streak', lang)}</h3>
            <h2>7 {get_text('days', lang)}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <h3>{get_text('rank', lang)}</h3>
            <h2>#42</h2>
        </div>
        """, unsafe_allow_html=True)
    
    # Subject progress grid
    st.markdown(f"## 📚 {get_text('subject_progress', lang)}")
    
    subjects = [
        ('Bangla 1st', 'বাংলা ১ম'),
        ('Bangla 2nd', 'বাংলা ২য়'),
        ('English 1st', 'ইংরেজি ১ম'),
        ('English 2nd', 'ইংরেজি ২য়'),
        ('Physics', 'পদার্থবিজ্ঞান'),
        ('Chemistry', 'রসায়ন'),
        ('Biology', 'জীববিজ্ঞান'),
        ('ICT', 'আইসিটি'),
        ('General Math', 'সাধারণ গণিত'),
        ('BGS', 'বাংলাদেশ ও বিশ্বপরিচয়'),
        ('Islam Education', 'ইসলাম শিক্ষা')
    ]
    
    cols = st.columns(3)
    for i, (en_name, bn_name) in enumerate(subjects[:9]):  # Display first 9
        with cols[i % 3]:
            subject_chapters = [c for c in get_all_chapters() if c[1] == en_name]
            subject_progress = 0
            if subject_chapters:
                completed_in_subject = sum(1 for c in subject_chapters 
                                         if progress_data.get(c[0], 0) == 100)
                subject_progress = (completed_in_subject / len(subject_chapters)) * 100
            
            display_name = bn_name if lang == 'bn' else en_name
            
            st.markdown(f"""
            <div class="subject-card" onclick="selectSubject('{en_name}')">
                <h4>{display_name}</h4>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: {subject_progress}%"></div>
                </div>
                <p>{subject_progress:.0f}% {get_text('complete', lang)}</p>
            </div>
            """, unsafe_allow_html=True)

def library_page():
    """Digital library with PDF links"""
    lang = st.session_state.language
    
    st.markdown(f"# 📚 {get_text('digital_library', lang)}")
    
    # NCTB PDF Links
    pdf_links = {
        'Bangla 1st': 'https://www.nctb.gov.bd/site/page/40efe597-4159-43bb-9b27-bab4cb7a5bb0',
        'Bangla 2nd': 'https://www.nctb.gov.bd/site/page/40efe597-4159-43bb-9b27-bab4cb7a5bb0',
        'English 1st': 'https://www.nctb.gov.bd/site/page/40efe597-4159-43bb-9b27-bab4cb7a5bb0',
        'English 2nd': 'https://www.nctb.gov.bd/site/page/40efe597-4159-43bb-9b27-bab4cb7a5bb0',
        'Physics': 'https://www.nctb.gov.bd/site/page/40efe597-4159-43bb-9b27-bab4cb7a5bb0',
        'Chemistry': 'https://www.nctb.gov.bd/site/page/40efe597-4159-43bb-9b27-bab4cb7a5bb0',
        'Biology': 'https://www.nctb.gov.bd/site/page/40efe597-4159-43bb-9b27-bab4cb7a5bb0',
        'ICT': 'https://www.nctb.gov.bd/site/page/40efe597-4159-43bb-9b27-bab4cb7a5bb0',
        'General Math': 'https://www.nctb.gov.bd/site/page/40efe597-4159-43bb-9b27-bab4cb7a5bb0',
        'BGS': 'https://www.nctb.gov.bd/site/page/40efe597-4159-43bb-9b27-bab4cb7a5bb0'
    }
    
    cols = st.columns(2)
    for i, (subject, link) in enumerate(pdf_links.items()):
        with cols[i % 2]:
            st.markdown(f"""
            <div class="book-card">
                <h3>📖 {subject}</h3>
                <p>{get_text('official_nctb', lang)}</p>
                <a href="{link}" target="_blank" class="download-btn">
                    📥 {get_text('download_pdf', lang)}
                </a>
            </div>
            """, unsafe_allow_html=True)

def chapter_challenge():
    """Double gatekeeper challenge system"""
    if 'challenge_state' not in st.session_state:
        st.session_state.challenge_state = None
    
    lang = st.session_state.language
    
    if st.session_state.challenge_state:
        chapter_id = st.session_state.challenge_state['chapter_id']
        chapter_name = st.session_state.challenge_state['chapter_name']
        questions = st.session_state.challenge_state['questions']
        
        st.markdown(f"## 🎯 {get_text('chapter_challenge', lang)}: {chapter_name}")
        st.markdown(f"*{get_text('answer_both_correctly', lang)}*")
        
        answers = []
        for i, question in enumerate(questions):
            st.markdown(f"**{get_text('question', lang)} {i+1}:**")
            st.markdown(question)
            answer = st.text_area(f"{get_text('your_answer', lang)} {i+1}:", key=f"answer_{i}")
            answers.append(answer)
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button(f"✅ {get_text('submit_answers', lang)}", type="primary"):
                if all(answers):
                    # Evaluate with Gemini
                    evaluation = gemini.evaluate_answers(questions, answers, lang)
                    if evaluation['all_correct']:
                        update_chapter_progress(chapter_id, st.session_state.user_id, 100)
                        st.success(f"🎉 {get_text('chapter_completed', lang)}!")
                        st.session_state.challenge_state = None
                        time.sleep(2)
                        st.rerun()
                    else:
                        st.error(f"❌ {get_text('incorrect_answers', lang)}")
                        st.markdown(evaluation['feedback'])
                else:
                    st.warning(f"⚠️ {get_text('answer_all_questions', lang)}")
        
        with col2:
            if st.button(f"🔙 {get_text('cancel', lang)}"):
                st.session_state.challenge_state = None
                st.rerun()

def ai_planner_page():
    """AI-powered study routine generator"""
    lang = st.session_state.language
    
    st.markdown(f"# 🤖 {get_text('ai_study_planner', lang)}")
    
    if 'routine_generated' not in st.session_state:
        st.session_state.routine_generated = False
    
    if not st.session_state.routine_generated:
        st.markdown(f"## {get_text('setup_routine', lang)}")
        
        # Three questions
        school_time = st.text_input(
            f"🕐 {get_text('school_time', lang)}:",
            placeholder="8:00 AM - 2:00 PM"
        )
        
        favorite_subjects = st.multiselect(
            f"❤️ {get_text('favorite_subjects', lang)}:",
            ['Physics', 'Chemistry', 'Biology', 'Math', 'Bangla', 'English']
        )
        
        hardest_subjects = st.multiselect(
            f"😰 {get_text('hardest_subjects', lang)}:",
            ['Physics', 'Chemistry', 'Biology', 'Math', 'Bangla', 'English']
        )
        
        if st.button(f"🎯 {get_text('generate_routine', lang)}", type="primary"):
            if school_time and favorite_subjects and hardest_subjects:
                with st.spinner(f"{get_text('generating_routine', lang)}..."):
                    routine = gemini.generate_study_routine(
                        school_time, favorite_subjects, hardest_subjects, lang
                    )
                    st.session_state.generated_routine = routine
                    st.session_state.routine_generated = True
                    st.rerun()
            else:
                st.warning(f"⚠️ {get_text('fill_all_fields', lang)}")
    else:
        # Display generated routine
        st.markdown(f"## 📅 {get_text('your_study_routine', lang)}")
        st.markdown(st.session_state.generated_routine)
        
        if st.button(f"🔄 {get_text('regenerate_routine', lang)}"):
            st.session_state.routine_generated = False
            st.rerun()

def analytics_page():
    """Analytics dashboard with charts"""
    lang = st.session_state.language
    
    st.markdown(f"# 📊 {get_text('analytics_dashboard', lang)}")
    
    # Create charts
    progress_data = get_user_progress(st.session_state.user_id)
    charts = create_progress_charts(progress_data, lang)
    
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(charts['success_meter'], use_container_width=True)
    with col2:
        st.plotly_chart(charts['mastery_map'], use_container_width=True)
    
    # Weekly progress chart
    st.plotly_chart(charts['weekly_progress'], use_container_width=True)

def profile_page():
    """User profile management"""
    lang = st.session_state.language
    
    st.markdown(f"# 👤 {get_text('user_profile', lang)}")
    
    col1, col2 = st.columns([1, 2])
    with col1:
        st.markdown("""
        <div class="profile-avatar">
            <img src="https://via.placeholder.com/150/00FBFF/FFFFFF?text=👤" 
                 style="border-radius: 50%; width: 150px;">
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        name = st.text_input(f"{get_text('name', lang)}:", value="Ahmed Hassan")
        class_level = st.selectbox(f"{get_text('class', lang)}:", ["HSC 1st Year", "HSC 2nd Year"])
        group = st.selectbox(f"{get_text('group', lang)}:", ["Science", "Humanities", "Business Studies"])
        
        if st.button(f"💾 {get_text('save_profile', lang)}", type="primary"):
            st.success(f"✅ {get_text('profile_saved', lang)}")

# Main app logic
def main():
    language_toggle()
    
    # Page routing
    if st.session_state.current_page == 'Home':
        home_page()
    elif st.session_state.current_page == 'Library':
        library_page()
    elif st.session_state.current_page == 'AI Planner':
        ai_planner_page()
    elif st.session_state.current_page == 'Analytics':
        analytics_page()
    elif st.session_state.current_page == 'Profile':
        profile_page()
    
    # Check for challenge state
    if st.session_state.challenge_state:
        chapter_challenge()
    
    navigation_bar()

if __name__ == "__main__":
    main()

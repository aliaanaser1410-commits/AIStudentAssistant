"""
app.py
Main Streamlit Application for:
Advanced Expert Course Recommender System — AI-Powered Personalized Learning Assistant

Launch command:
    streamlit run app.py
"""

import re
from typing import Any, Dict, List
import pandas as pd
import streamlit as st

from database import (
    add_favorite,
    get_all_courses,
    get_favorites,
    get_latest_student,
    get_learning_history,
    get_saved_recommendations,
    init_db,
    log_course_progress,
    remove_favorite,
    save_recommendations,
    save_student_profile,
)
from recommender import CAREER_COMPETENCY_MAP, ExpertCourseRecommender

# ---------------------------------------------------------------------------
# Page Configuration & Database Initialization
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Expert Course Recommender | AI Learning Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

try:
    init_db()
except Exception as db_exc:
    st.error(f"Critical Database Initialization Error: {db_exc}")
    st.stop()


# ---------------------------------------------------------------------------
# Helper Functions (RTL Detection & Theme Styling)
# ---------------------------------------------------------------------------
ARABIC_PATTERN = re.compile(r"[\u0600-\u06FF]")


def contains_arabic(text: str) -> bool:
    """Detect whether a string contains Arabic characters for proper RTL alignment."""
    return bool(ARABIC_PATTERN.search(str(text or "")))


def format_bilingual_text(text: str) -> str:
    """Wrap Arabic text in an RTL span while preserving LTR flow for English technical terms."""
    clean = str(text or "")
    if contains_arabic(clean):
        return f'<span dir="rtl" style="unicode-bidi: isolate; display: inline-block; text-align: right;">{clean}</span>'
    return clean


def apply_custom_theme(dark_mode: bool) -> None:
    """
    Inject high-contrast, accessible CSS for Dark and Light modes.
    Guarantees crisp readability across all headers, cards, buttons, metrics, and inputs.
    """
    if dark_mode:
        bg_main = "#0B1120"
        bg_sidebar = "#111827"
        bg_card = "#1E293B"
        bg_card_alt = "#162032"
        border_color = "#334155"
        text_primary = "#F8FAFC"
        text_secondary = "#CBD5E1"
        accent = "#38BDF8"
        accent_hover = "#0284C7"
        btn_text = "#0B1120"
        badge_bg = "#0F172A"
        input_bg = "#0F172A"
    else:
        bg_main = "#F8FAFC"
        bg_sidebar = "#EFF6FF"
        bg_card = "#FFFFFF"
        bg_card_alt = "#F1F5F9"
        border_color = "#CBD5E1"
        text_primary = "#0F172A"
        text_secondary = "#334155"
        accent = "#1D4ED8"
        accent_hover = "#1E40AF"
        btn_text = "#FFFFFF"
        badge_bg = "#E2E8F0"
        input_bg = "#FFFFFF"

    st.markdown(
        f"""
        <style>
        /* Main Canvas & Typography */
        .stApp {{
            background-color: {bg_main};
            color: {text_primary};
            font-family: 'Inter', 'Segoe UI', Tahoma, sans-serif;
        }}

        /* Sidebar Styling */
        section[data-testid="stSidebar"] {{
            background-color: {bg_sidebar};
            border-right: 1px solid {border_color};
        }}
        section[data-testid="stSidebar"] * {{
            color: {text_primary} !important;
        }}

        /* Force High-Contrast Headings & Paragraphs */
        h1, h2, h3, h4, h5, h6, p, li, label, span {{
            color: {text_primary};
        }}
        .subtext {{
            color: {text_secondary} !important;
            font-size: 0.96rem;
            line-height: 1.55;
        }}

        /* Form Inputs & Selectboxes */
        div[data-baseweb="input"] > div,
        div[data-baseweb="select"] > div,
        textarea {{
            background-color: {input_bg} !important;
            color: {text_primary} !important;
            border: 1px solid {border_color} !important;
        }}
        div[data-baseweb="select"] span,
        input, textarea {{
            color: {text_primary} !important;
        }}

        /* Professional Buttons */
        .stButton > button {{
            background-color: {accent} !important;
            color: {btn_text} !important;
            border: none !important;
            border-radius: 8px !important;
            font-weight: 700 !important;
            padding: 0.52rem 1.15rem !important;
            transition: all 0.2s ease-in-out;
        }}
        .stButton > button:hover {{
            background-color: {accent_hover} !important;
            color: #FFFFFF !important;
            transform: translateY(-1px);
        }}
        .stButton > button p, .stButton > button span {{
            color: {btn_text} !important;
            font-weight: 700 !important;
        }}
        .stButton > button:hover p, .stButton > button:hover span {{
            color: #FFFFFF !important;
        }}

        /* Link Buttons */
        a[data-testid="stLinkButton"] {{
            background-color: {badge_bg} !important;
            color: {accent} !important;
            border: 1px solid {accent} !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
            text-decoration: none !important;
        }}

        /* Custom Elevated Cards */
        .pro-card {{
            background-color: {bg_card};
            border: 1px solid {border_color};
            border-radius: 14px;
            padding: 1.35rem 1.5rem;
            margin-bottom: 1.1rem;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.14);
        }}
        .hero-banner {{
            background: linear-gradient(135deg, {bg_card} 0%, {bg_card_alt} 100%);
            border: 1px solid {accent};
            border-left: 6px solid {accent};
            border-radius: 14px;
            padding: 1.75rem;
            margin-bottom: 1.4rem;
        }}
        .kpi-card {{
            background-color: {bg_card};
            border: 1px solid {border_color};
            border-top: 4px solid {accent};
            border-radius: 12px;
            padding: 1.1rem 1.2rem;
            text-align: center;
            margin-bottom: 0.8rem;
        }}
        .kpi-value {{
            font-size: 1.9rem;
            font-weight: 800;
            color: {accent} !important;
            margin: 0.2rem 0;
        }}
        .kpi-label {{
            font-size: 0.88rem;
            font-weight: 600;
            color: {text_secondary} !important;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }}

        /* Badges & Skill Pills */
        .badge {{
            display: inline-block;
            background-color: {badge_bg};
            color: {accent} !important;
            border: 1px solid {border_color};
            border-radius: 999px;
            padding: 0.22rem 0.72rem;
            font-size: 0.80rem;
            font-weight: 700;
            margin-right: 0.4rem;
            margin-bottom: 0.35rem;
        }}
        .skill-pill-have {{
            display: inline-block;
            background-color: #064E3B;
            color: #ECFDF5 !important;
            border: 1px solid #10B981;
            border-radius: 8px;
            padding: 0.28rem 0.72rem;
            font-size: 0.84rem;
            font-weight: 600;
            margin: 0.22rem;
        }}
        .skill-pill-miss {{
            display: inline-block;
            background-color: #7F1D1D;
            color: #FEF2F2 !important;
            border: 1px solid #EF4444;
            border-radius: 8px;
            padding: 0.28rem 0.72rem;
            font-size: 0.84rem;
            font-weight: 600;
            margin: 0.22rem;
        }}
        .explain-box {{
            background-color: {bg_card_alt};
            border-left: 4px solid {accent};
            border-radius: 8px;
            padding: 0.75rem 1rem;
            margin-top: 0.75rem;
            font-size: 0.90rem;
            color: {text_primary} !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Session State Initialization
# ---------------------------------------------------------------------------
if "active_page" not in st.session_state:
    st.session_state.active_page = "Home Dashboard"
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True
if "current_recs" not in st.session_state:
    st.session_state.current_recs = []

# Load core data safely
courses_data: List[Dict[str, Any]] = get_all_courses()
student_profile: Dict[str, Any] | None = get_latest_student()

if not student_profile:
    save_student_profile(
        name="Alex Morgan",
        academic_field="Computer Science",
        skill_level="Intermediate",
        programming_skills="Python, SQL, Git, Statistics",
        learning_style="Project-Based & Hands-On",
        career_goal="Machine Learning Engineer",
        weekly_hours=12,
        preferred_language="English",
    )
    student_profile = get_latest_student()

recommender = ExpertCourseRecommender(courses_data)

# Hydrate saved recommendations on initial boot
if not st.session_state.current_recs and student_profile:
    saved = get_saved_recommendations(int(student_profile["student_id"]))
    if saved:
        st.session_state.current_recs = saved
    else:
        initial_recs = recommender.recommend(student_profile, top_n=8)
        save_recommendations(int(student_profile["student_id"]), initial_recs)
        st.session_state.current_recs = initial_recs


# ---------------------------------------------------------------------------
# Sidebar Navigation & Theme Toggle
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🎓 AI Course Recommender")
    st.markdown(
        '<p class="subtext">Personalized Academic & Career Intelligence Engine</p>',
        unsafe_allow_html=True,
    )

    theme_choice = st.toggle("🌙 Dark Mode Theme", value=st.session_state.dark_mode)
    if theme_choice != st.session_state.dark_mode:
        st.session_state.dark_mode = theme_choice
        st.rerun()

    st.divider()

    PAGES = [
        "Home Dashboard",
        "Student Profile",
        "AI Course Recommendation",
        "Learning Path Generator",
        "Skill Gap Analysis",
        "Analytics Dashboard",
        "Favorites",
        "Learning History",
    ]
    PAGE_ICONS = {
        "Home Dashboard": "🏠",
        "Student Profile": "👤",
        "AI Course Recommendation": "🤖",
        "Learning Path Generator": "🗺️",
        "Skill Gap Analysis": "🎯",
        "Analytics Dashboard": "📊",
        "Favorites": "⭐",
        "Learning History": "📜",
    }

    for page_name in PAGES:
        label = f"{PAGE_ICONS[page_name]}  {page_name}"
        if st.button(label, key=f"nav_{page_name}", use_container_width=True):
            st.session_state.active_page = page_name
            st.rerun()

    st.divider()
    if student_profile:
        st.markdown(f"**Active Student:** {student_profile['name']}")
        st.markdown(f"**Goal:** {student_profile['career_goal']}")
        st.markdown(f"**Level:** {student_profile['skill_level']}")

apply_custom_theme(st.session_state.dark_mode)


# ---------------------------------------------------------------------------
# Reusable Course Card Renderer
# ---------------------------------------------------------------------------
def render_course_card(
    course: Dict[str, Any],
    student_id: int,
    fav_ids: set[int],
    key_prefix: str,
    show_match: bool = True,
) -> None:
    """Render an accessible, richly structured course card with actions."""
    cid = int(course["course_id"])
    title_html = format_bilingual_text(course["title"])
    desc_html = format_bilingual_text(course["description"])
    match_score = float(course.get("match_score", 0.0))
    est_weeks = course.get("est_weeks", "")
    weeks_tag = f" (~{est_weeks} wks)" if est_weeks else ""

    with st.container():
        st.markdown(
            f"""
            <div class="pro-card">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:0.5rem;">
                    <div>
                        <h3 style="margin:0 0 0.4rem 0;">{title_html}</h3>
                        <div>
                            <span class="badge">📂 {course['category']}</span>
                            <span class="badge">📈 {course['difficulty']}</span>
                            <span class="badge">⏱️ {course['duration_hours']} hrs{weeks_tag}</span>
                            <span class="badge">🌐 {course['language']}</span>
                            <span class="badge">🧠 {course['learning_style']}</span>
                        </div>
                    </div>
                    {"<div style='text-align:right;'><span class='badge' style='font-size:0.95rem;'>🎯 " + f"{match_score:.1f}% Match</span></div>" if show_match and match_score > 0 else ""}
                </div>
                <p class="subtext" style="margin-top:0.75rem;">{desc_html}</p>
                <p style="margin:0.35rem 0;"><strong>Prerequisites:</strong> <span class="subtext">{course['required_skills']}</span></p>
                <p style="margin:0.35rem 0;"><strong>Skills You Will Gain:</strong> <span class="subtext">{course['skills_taught']}</span></p>
                {"<div class='explain-box'><strong>💡 Why Recommended:</strong> " + str(course.get('explanation', '')) + "</div>" if show_match and course.get('explanation') else ""}
            </div>
            """,
            unsafe_allow_html=True,
        )

        if show_match and match_score > 0:
            st.progress(min(100, max(0, int(round(match_score)))) / 100.0)

        col1, col2, col3 = st.columns([1.2, 1.3, 1.5])
        with col1:
            if cid in fav_ids:
                if st.button("💔 Remove Favorite", key=f"{key_prefix}_unfav_{cid}", use_container_width=True):
                    remove_favorite(student_id, cid)
                    st.rerun()
            else:
                if st.button("⭐ Save to Favorites", key=f"{key_prefix}_fav_{cid}", use_container_width=True):
                    add_favorite(student_id, cid)
                    st.toast(f"Saved '{course['title']}' to Favorites!")
                    st.rerun()

        with col2:
            if st.button("📘 Mark In-Progress", key=f"{key_prefix}_start_{cid}", use_container_width=True):
                log_course_progress(student_id, cid, course["title"], "In Progress", 25)
                st.toast(f"Logged '{course['title']}' in Learning History!")

        with col3:
            url = str(course.get("url", "")).strip()
            if url:
                st.link_button("🔗 Open Course Resource", url, use_container_width=True)


# ---------------------------------------------------------------------------
# Active Student Context
# ---------------------------------------------------------------------------
student_id = int(student_profile["student_id"])
favorites_list = get_favorites(student_id)
favorite_ids = {int(f["course_id"]) for f in favorites_list}
history_list = get_learning_history(student_id)
active_page = st.session_state.active_page


# ===========================================================================
# PAGE A: HOME DASHBOARD
# ===========================================================================
if active_page == "Home Dashboard":
    st.markdown(
        f"""
        <div class="hero-banner">
            <h1 style="margin:0;">🎓 Advanced Expert Course Recommender System</h1>
            <h4 style="margin:0.35rem 0 0.8rem 0; opacity:0.9;">AI-Powered Personalized Learning Assistant</h4>
            <p class="subtext" style="margin:0;">
                Welcome back, <strong>{student_profile['name']}</strong>! This intelligent decision-support platform
                analyzes your academic background, technical skills, study schedule, and career objectives using
                <strong>TF-IDF Vectorization</strong> and <strong>Cosine Similarity</strong> to build an explainable,
                step-by-step learning roadmap.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Quick Statistics Row
    gap_summary = recommender.analyze_skill_gap(student_profile)
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Course Catalog</div>
                <div class="kpi-value">{len(courses_data)}</div>
                <div class="subtext">Curated Technical Courses</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">AI Matches Ready</div>
                <div class="kpi-value">{len(st.session_state.current_recs)}</div>
                <div class="subtext">Ranked for Your Profile</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Career Readiness</div>
                <div class="kpi-value">{gap_summary['readiness_pct']:.0f}%</div>
                <div class="subtext">{student_profile['career_goal']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Saved & Tracked</div>
                <div class="kpi-value">{len(favorites_list)} / {len(history_list)}</div>
                <div class="subtext">Favorites / History Logs</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Student Overview Card
    st.markdown("### 📋 Active Student Profile Overview")
    ov1, ov2 = st.columns(2)
    with ov1:
        st.markdown(
            f"""
            <div class="pro-card">
                <p><strong>👤 Student Name:</strong> {student_profile['name']}</p>
                <p><strong>🏛️ Academic Field:</strong> {student_profile['academic_field']}</p>
                <p><strong>📊 Current Skill Level:</strong> {student_profile['skill_level']}</p>
                <p><strong>🎯 Target Career Goal:</strong> {student_profile['career_goal']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with ov2:
        st.markdown(
            f"""
            <div class="pro-card">
                <p><strong>💻 Current Skills:</strong> {student_profile['programming_skills']}</p>
                <p><strong>🧠 Learning Style:</strong> {student_profile['learning_style']}</p>
                <p><strong>⏱️ Weekly Study Commitment:</strong> {student_profile['weekly_hours']} hours/week</p>
                <p><strong>🌐 Preferred Course Language:</strong> {student_profile['preferred_language']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Quick Navigation Cards
    st.markdown("### 🚀 Explore System Modules")
    nc1, nc2, nc3 = st.columns(3)
    with nc1:
        st.markdown(
            """
            <div class="pro-card">
                <h4>🤖 AI Course Recommendations</h4>
                <p class="subtext">Run TF-IDF + Cosine Similarity matching with explainable match percentages.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Open Recommendations →", key="home_go_rec", use_container_width=True):
            st.session_state.active_page = "AI Course Recommendation"
            st.rerun()

    with nc2:
        st.markdown(
            """
            <div class="pro-card">
                <h4>🗺️ Learning Path Generator</h4>
                <p class="subtext">Follow a structured Beginner → Intermediate → Advanced → Expert roadmap.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Open Learning Path →", key="home_go_path", use_container_width=True):
            st.session_state.active_page = "Learning Path Generator"
            st.rerun()

    with nc3:
        st.markdown(
            """
            <div class="pro-card">
                <h4>🎯 Skill Gap Analysis</h4>
                <p class="subtext">Compare your current skills against industry requirements for your target career.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Analyze Skill Gaps →", key="home_go_gap", use_container_width=True):
            st.session_state.active_page = "Skill Gap Analysis"
            st.rerun()


# ===========================================================================
# PAGE B: STUDENT PROFILE
# ===========================================================================
elif active_page == "Student Profile":
    st.title("👤 Student Academic & Technical Profile")
    st.markdown(
        '<p class="subtext">Configure your academic background, technical skills, and career goals to personalize the Machine Learning recommendation engine.</p>',
        unsafe_allow_html=True,
    )

    academic_fields = [
        "Computer Science",
        "Artificial Intelligence & Data Science",
        "Software Engineering",
        "Computer Engineering",
        "Information Systems",
        "Mathematics & Statistics",
        "Cybersecurity",
        "Other / Self-Taught",
    ]
    skill_levels = ["Beginner", "Intermediate", "Advanced", "Expert"]
    learning_styles = [
        "Project-Based & Hands-On",
        "Video & Interactive Labs",
        "Reading & Documentation",
    ]
    career_goals = list(CAREER_COMPETENCY_MAP.keys())
    languages = ["English", "Arabic", "Both (English & Arabic)"]

    with st.form("student_profile_form"):
        col_left, col_right = st.columns(2)

        with col_left:
            name_input = st.text_input("Full Name", value=str(student_profile["name"]))

            cur_field = str(student_profile["academic_field"])
            field_idx = academic_fields.index(cur_field) if cur_field in academic_fields else 0
            field_input = st.selectbox("Main Academic Field", academic_fields, index=field_idx)

            cur_level = str(student_profile["skill_level"])
            level_idx = skill_levels.index(cur_level) if cur_level in skill_levels else 1
            level_input = st.selectbox("Current Programming & Technical Level", skill_levels, index=level_idx)

            hours_input = st.slider(
                "Available Weekly Study Time (Hours)",
                min_value=2,
                max_value=45,
                value=int(student_profile["weekly_hours"]),
            )

        with col_right:
            cur_goal = str(student_profile["career_goal"])
            goal_idx = career_goals.index(cur_goal) if cur_goal in career_goals else 0
            goal_input = st.selectbox("Target Career Goal", career_goals, index=goal_idx)

            cur_style = str(student_profile["learning_style"])
            style_idx = learning_styles.index(cur_style) if cur_style in learning_styles else 0
            style_input = st.selectbox("Preferred Learning Style", learning_styles, index=style_idx)

            cur_lang = str(student_profile["preferred_language"])
            lang_idx = languages.index(cur_lang) if cur_lang in languages else 0
            lang_input = st.selectbox("Preferred Course Language", languages, index=lang_idx)

            skills_input = st.text_area(
                "Current Technical & Programming Skills (comma-separated)",
                value=str(student_profile["programming_skills"]),
                placeholder="e.g., Python, SQL, Pandas, Git, HTML5, JavaScript",
                height=100,
            )

        submitted = st.form_submit_button("💾 Save Profile & Generate AI Recommendations", use_container_width=True)

        if submitted:
            clean_name = name_input.strip() or "Student"
            clean_skills = skills_input.strip() or "Python"
            new_id = save_student_profile(
                name=clean_name,
                academic_field=field_input,
                skill_level=level_input,
                programming_skills=clean_skills,
                learning_style=style_input,
                career_goal=goal_input,
                weekly_hours=hours_input,
                preferred_language=lang_input,
            )
            updated_student = get_latest_student()
            if updated_student:
                recs = recommender.recommend(updated_student, top_n=10)
                save_recommendations(new_id, recs)
                st.session_state.current_recs = recs
            st.success("Profile saved to SQLite database and AI recommendations updated!")
            st.rerun()


# ===========================================================================
# PAGE C: AI COURSE RECOMMENDATION
# ===========================================================================
elif active_page == "AI Course Recommendation":
    st.title("🤖 AI Course Recommendation Engine")
    st.markdown(
        '<p class="subtext">Ranked using Content-Based Filtering (TF-IDF Vectorization + Cosine Similarity) combined with skill-gap, difficulty, language, and study-pace modeling.</p>',
        unsafe_allow_html=True,
    )

    categories = ["All Categories"] + sorted({c["category"] for c in courses_data})
    difficulties = ["All Levels", "Beginner", "Intermediate", "Advanced", "Expert"]

    f1, f2, f3, f4 = st.columns([1.4, 1.2, 1.0, 1.2])
    with f1:
        selected_cat = st.selectbox("Filter by Category", categories)
    with f2:
        selected_diff = st.selectbox("Filter by Difficulty", difficulties)
    with f3:
        top_k = st.selectbox("Max Results", [5, 10, 15, 25], index=1)
    with f4:
        st.markdown("<div style='height:1.72rem;'></div>", unsafe_allow_html=True)
        run_ai = st.button("⚡ Run AI Matching", use_container_width=True)

    if run_ai or not st.session_state.current_recs:
        results = recommender.recommend(
            student_profile,
            top_n=int(top_k),
            category_filter=selected_cat,
            difficulty_filter=selected_diff,
        )
        if selected_cat == "All Categories" and selected_diff == "All Levels":
            save_recommendations(student_id, results)
        st.session_state.current_recs = results
    else:
        results = recommender.recommend(
            student_profile,
            top_n=int(top_k),
            category_filter=selected_cat,
            difficulty_filter=selected_diff,
        )

    if not results:
        st.warning("No courses matched the selected filter combination. Try selecting 'All Categories' or 'All Levels'.")
    else:
        st.markdown(
            f"**Showing {len(results)} personalized course recommendations for {student_profile['name']} ({student_profile['career_goal']}):**"
        )
        for rec in results:
            render_course_card(
                course=rec,
                student_id=student_id,
                fav_ids=favorite_ids,
                key_prefix="rec_page",
                show_match=True,
            )


# ===========================================================================
# PAGE D: LEARNING PATH GENERATOR
# ===========================================================================
elif active_page == "Learning Path Generator":
    st.title("🗺️ Personalized 4-Stage Learning Path Generator")
    st.markdown(
        f'<p class="subtext">Structured mastery roadmap tailored for <strong>{student_profile["name"]}</strong> targeting <strong>{student_profile["career_goal"]}</strong> at <strong>{student_profile["weekly_hours"]} hours/week</strong>.</p>',
        unsafe_allow_html=True,
    )

    roadmap = recommender.generate_learning_path(student_profile)
    stage_meta = [
        ("Beginner", "🌱 Stage 1: Beginner Foundations", "Core syntax, foundational theory, and essential tooling."),
        ("Intermediate", "🚀 Stage 2: Intermediate Applied Practice", "Practical frameworks, real-world datasets, and architectural patterns."),
        ("Advanced", "⚡ Stage 3: Advanced Specialization", "High-performance optimization, deep domain modeling, and production systems."),
        ("Expert", "🏆 Stage 4: Expert Mastery & Architecture", "Cutting-edge research, distributed deployment, and enterprise leadership."),
    ]

    total_hours = sum(
        int(c["duration_hours"])
        for stage_courses in roadmap.values()
        for c in stage_courses
    )
    total_weeks = round(total_hours / max(1, int(student_profile["weekly_hours"])), 1)

    m1, m2, m3 = st.columns(3)
    m1.metric("Total Roadmap Courses", sum(len(v) for v in roadmap.values()))
    m2.metric("Total Estimated Study Hours", f"{total_hours} hrs")
    m3.metric("Estimated Completion Timeline", f"~{total_weeks} weeks")

    st.divider()

    for stage_key, stage_heading, stage_desc in stage_meta:
        st.subheader(stage_heading)
        st.markdown(f'<p class="subtext">{stage_desc}</p>', unsafe_allow_html=True)

        stage_courses = roadmap.get(stage_key, [])
        if not stage_courses:
            st.info(f"No courses available in the {stage_key} tier.")
            continue

        for course in stage_courses:
            title_html = format_bilingual_text(course["title"])
            st.markdown(
                f"""
                <div class="pro-card">
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">
                        <h4 style="margin:0;">Step {course['step_number']}: {title_html}</h4>
                        <span class="badge">🎯 {course['match_score']:.1f}% Match • ⏱️ {course['duration_hours']} hrs (~{course['est_weeks']} wks)</span>
                    </div>
                    <p class="subtext" style="margin:0.55rem 0;">{format_bilingual_text(course['description'])}</p>
                    <p style="margin:0.25rem 0;"><strong>Prerequisites:</strong> <span class="subtext">{course['required_skills']}</span></p>
                    <p style="margin:0.25rem 0;"><strong>Target Outcomes:</strong> <span class="subtext">{course['skills_taught']}</span></p>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ===========================================================================
# PAGE E: SKILL GAP ANALYSIS
# ===========================================================================
elif active_page == "Skill Gap Analysis":
    st.title("🎯 Career Skill-Gap Analysis")
    st.markdown(
        '<p class="subtext">Benchmarks your current technical profile against industry competency requirements for your chosen career goal.</p>',
        unsafe_allow_html=True,
    )

    gap_data = recommender.analyze_skill_gap(student_profile)
    readiness = gap_data["readiness_pct"]

    g1, g2, g3 = st.columns(3)
    g1.metric("Target Career Role", gap_data["career_goal"])
    g2.metric("Career Competency Readiness", f"{readiness:.1f}%")
    g3.metric(
        "Skills Acquired vs. Missing",
        f"{len(gap_data['existing_skills'])} / {len(gap_data['missing_skills'])}",
    )

    st.markdown("**Overall Career Skill Coverage:**")
    st.progress(min(100, max(0, int(round(readiness)))) / 100.0)

    col_have, col_miss = st.columns(2)
    with col_have:
        have_pills = "".join(
            f'<span class="skill-pill-have">✅ {sk}</span>' for sk in gap_data["existing_skills"]
        ) or '<span class="subtext">No matching core career skills recorded yet.</span>'
        extra_pills = "".join(
            f'<span class="badge">➕ {sk}</span>' for sk in gap_data["extra_skills"]
        )
        st.markdown(
            f"""
            <div class="pro-card">
                <h4>✅ Existing Matched Skills ({len(gap_data['existing_skills'])})</h4>
                <div>{have_pills}</div>
                {"<h5 style='margin-top:1rem;'>Additional Transferable Skills</h5><div>" + extra_pills + "</div>" if extra_pills else ""}
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_miss:
        miss_pills = "".join(
            f'<span class="skill-pill-miss">⚠️ {sk}</span>' for sk in gap_data["missing_skills"]
        ) or '<span class="skill-pill-have">🎉 All core target competencies acquired!</span>'
        st.markdown(
            f"""
            <div class="pro-card">
                <h4>⚠️ Missing Skills to Acquire ({len(gap_data['missing_skills'])})</h4>
                <div>{miss_pills}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### 📚 Recommended Courses to Close Your Skill Gaps")
    suggested = gap_data["suggested_courses"]
    if not suggested:
        st.success("Your current skill set already covers all core competencies for this role!")
    else:
        for sc in suggested:
            covered_str = ", ".join(sc.get("skills_covered", []))
            sc_copy = dict(sc)
            sc_copy["explanation"] = f"Closes missing career skills: {covered_str}"
            sc_copy["match_score"] = min(
                98.0,
                round(65.0 + 10.0 * len(sc.get("skills_covered", [])), 1),
            )
            render_course_card(
                course=sc_copy,
                student_id=student_id,
                fav_ids=favorite_ids,
                key_prefix="gap_page",
                show_match=True,
            )


# ===========================================================================
# PAGE F: ANALYTICS DASHBOARD (Native Streamlit Charts — Zero Plotly Errors)
# ===========================================================================
elif active_page == "Analytics Dashboard":
    st.title("📊 Learning & Catalog Analytics Dashboard")
    st.markdown(
        '<p class="subtext">Interactive visual analytics of the course repository, difficulty distribution, recommendation scores, and student progress.</p>',
        unsafe_allow_html=True,
    )

    courses_df = pd.DataFrame(courses_data)
    recs_df = pd.DataFrame(st.session_state.current_recs)
    hist_df = pd.DataFrame(history_list)

    completed_count = 0
    in_progress_count = 0
    if not hist_df.empty and "status" in hist_df.columns:
        completed_count = int((hist_df["status"] == "Completed").sum())
        in_progress_count = int((hist_df["status"] == "In Progress").sum())

    avg_match = round(float(recs_df["match_score"].mean()), 1) if not recs_df.empty else 0.0

    a1, a2, a3, a4 = st.columns(4)
    a1.metric("Total Available Courses

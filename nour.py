import streamlit as st
import pandas as pd
import sqlite3
import re
import uuid
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Advanced Expert Course Recommender",
    page_icon="🎓",
    layout="wide"
)


# ==========================================
# CUSTOM DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #10131c;
    color: white;
}

h1, h2, h3 {
    color: #62d6c5;
}

.stButton button {
    background-color: #168f82;
    color: white;
    border-radius: 10px;
    border: none;
    padding: 10px 20px;
}

.stButton button:hover {
    background-color: #20b5a4;
    color: white;
}

[data-testid="stMetric"] {
    background-color: #202633;
    padding: 15px;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# DATABASE
# ==========================================

DB_NAME = "courses_database.db"


def get_connection():
    return sqlite3.connect(DB_NAME, timeout=30)


def init_db():

    with get_connection() as conn:

        conn.execute("""
        CREATE TABLE IF NOT EXISTS ratings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            course_name TEXT,
            rating INTEGER
        )
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            course_name TEXT,
            UNIQUE(user_id, course_name)
        )
        """)


def save_rating(user_id, course_name, rating):

    with get_connection() as conn:

        conn.execute("""
        INSERT INTO ratings (user_id, course_name, rating)
        VALUES (?, ?, ?)
        """, (user_id, course_name, rating))


def save_favorite(user_id, course_name):

    with get_connection() as conn:

        conn.execute("""
        INSERT OR IGNORE INTO favorites
        (user_id, course_name)
        VALUES (?, ?)
        """, (user_id, course_name))


def get_favorites(user_id):

    with get_connection() as conn:

        result = pd.read_sql_query(
            "SELECT course_name FROM favorites WHERE user_id = ?",
            conn,
            params=(user_id,)
        )

    return result


def get_ratings(user_id):

    with get_connection() as conn:

        result = pd.read_sql_query(
            "SELECT course_name, rating FROM ratings WHERE user_id = ?",
            conn,
            params=(user_id,)
        )

    return result


init_db()


# ==========================================
# USER SESSION
# ==========================================

if "user_id" not in st.session_state:
    st.session_state.user_id = str(uuid.uuid4())


# ==========================================
# COURSES DATASET
# ==========================================

courses = [

    {
        "title": "Python for Beginners",
        "category": "Programming",
        "level": "Beginner",
        "skills": ["Python", "Variables", "Functions"],
        "description": "Learn Python programming from zero.",
        "duration": "6 Weeks",
        "platform": "Coursera",
        "rating": 4.8
    },

    {
        "title": "Advanced Python Programming",
        "category": "Programming",
        "level": "Advanced",
        "skills": ["Python", "OOP", "Decorators", "Algorithms"],
        "description": "Advanced Python concepts and efficient coding.",
        "duration": "8 Weeks",
        "platform": "Udemy",
        "rating": 4.9
    },

    {
        "title": "Data Analysis with Python",
        "category": "Data Science",
        "level": "Intermediate",
        "skills": ["Python", "Pandas", "NumPy", "Data Analysis"],
        "description": "Analyze and visualize data using Python.",
        "duration": "7 Weeks",
        "platform": "Coursera",
        "rating": 4.8
    },

    {
        "title": "Machine Learning Fundamentals",
        "category": "Artificial Intelligence",
        "level": "Intermediate",
        "skills": ["Python", "Machine Learning", "Statistics"],
        "description": "Learn machine learning algorithms and models.",
        "duration": "10 Weeks",
        "platform": "Coursera",
        "rating": 4.9
    },

    {
        "title": "Deep Learning Specialization",
        "category": "Artificial Intelligence",
        "level": "Advanced",
        "skills": ["Python", "Deep Learning", "Neural Networks"],
        "description": "Understand neural networks and deep learning.",
        "duration": "12 Weeks",
        "platform": "Coursera",
        "rating": 4.9
    },

    {
        "title": "Natural Language Processing",
        "category": "Artificial Intelligence",
        "level": "Advanced",
        "skills": ["Python", "NLP", "Machine Learning"],
        "description": "Build intelligent language processing systems.",
        "duration": "9 Weeks",
        "platform": "Udemy",
        "rating": 4.7
    },

    {
        "title": "SQL Database Masterclass",
        "category": "Data Science",
        "level": "Beginner",
        "skills": ["SQL", "Databases", "Data Analysis"],
        "description": "Learn SQL and database management.",
        "duration": "5 Weeks",
        "platform": "Udemy",
        "rating": 4.8
    },

    {
        "title": "Data Science Professional",
        "category": "Data Science",
        "level": "Advanced",
        "skills": ["Python", "Statistics", "Pandas", "Machine Learning"],
        "description": "Professional data science and predictive analytics.",
        "duration": "14 Weeks",
        "platform": "Coursera",
        "rating": 4.9
    },

    {
        "title": "Web Development with HTML CSS",
        "category": "Web Development",
        "level": "Beginner",
        "skills": ["HTML", "CSS", "JavaScript"],
        "description": "Build responsive websites from scratch.",
        "duration": "6 Weeks",
        "platform": "Udemy",
        "rating": 4.7
    },

    {
        "title": "Full Stack Development",
        "category": "Web Development",
        "level": "Advanced",
        "skills": ["HTML", "CSS", "JavaScript", "Python", "SQL"],
        "description": "Develop complete frontend and backend applications.",
        "duration": "16 Weeks",
        "platform": "Coursera",
        "rating": 4.9
    },

    {
        "title": "Cybersecurity Fundamentals",
        "category": "Cybersecurity",
        "level": "Beginner",
        "skills": ["Networking", "Security", "Linux"],
        "description": "Learn the basics of cybersecurity.",
        "duration": "8 Weeks",
        "platform": "Coursera",
        "rating": 4.8
    },

    {
        "title": "Advanced Cybersecurity",
        "category": "Cybersecurity",
        "level": "Advanced",
        "skills": ["Networking", "Linux", "Security", "Cryptography"],
        "description": "Advanced security concepts and defense.",
        "duration": "12 Weeks",
        "platform": "Udemy",
        "rating": 4.9
    },

    {
        "title": "Statistics for Data Science",
        "category": "Data Science",
        "level": "Intermediate",
        "skills": ["Statistics", "Probability", "Data Analysis"],
        "description": "Learn statistical methods for data science.",
        "duration": "7 Weeks",
        "platform": "Coursera",
        "rating": 4.8
    },

    {
        "title": "Computer Vision",
        "category": "Artificial Intelligence",
        "level": "Advanced",
        "skills": ["Python", "Deep Learning", "Computer Vision"],
        "description": "Build computer vision applications.",
        "duration": "10 Weeks",
        "platform": "Udemy",
        "rating": 4.8
    },

    {
        "title": "Data Visualization",
        "category": "Data Science",
        "level": "Intermediate",
        "skills": ["Python", "Pandas", "Visualization"],
        "description": "Create meaningful data visualizations.",
        "duration": "5 Weeks",
        "platform": "Coursera",
        "rating": 4.7
    },

    {
        "title": "Java Programming",
        "category": "Programming",
        "level": "Beginner",
        "skills": ["Java", "OOP", "Algorithms"],
        "description": "Learn object oriented programming using Java.",
        "duration": "8 Weeks",
        "platform": "Udemy",
        "rating": 4.8
    }

]

df = pd.DataFrame(courses)


# ==========================================
# MACHINE LEARNING RECOMMENDER
# ==========================================

def recommend_courses(
    user_skills,
    category,
    level,
    learning_style
):

    data = df.copy()

    user_text = " ".join(user_skills)

    if category != "All":
        data = data[data["category"] == category]

    if data.empty:
        return data

    documents = (
        data["title"] + " " +
        data["category"] + " " +
        data["description"] + " " +
        data["skills"].apply(lambda x: " ".join(x))
    ).tolist()

    documents.append(user_text)

    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=3000
    )

    matrix = vectorizer.fit_transform(documents)

    user_vector = matrix[-1]

    course_vectors = matrix[:-1]

    similarities = cosine_similarity(
        user_vector,
        course_vectors
    )[0]

    scores = []

    for index, row in data.reset_index(drop=True).iterrows():

        score = similarities[index] * 60

        if row["level"] == level:
            score += 15

        overlap = len(
            set(user_skills) & set(row["skills"])
        )

        if user_skills:
            score += min(
                15,
                overlap / len(user_skills) * 15
            )

        if learning_style == "Practical":
            if "Python" in row["skills"]:
                score += 10

        elif learning_style == "Theoretical":
            if row["category"] in [
                "Artificial Intelligence",
                "Data Science"
            ]:
                score += 10

        score += row["rating"] / 5 * 10

        scores.append(min(score, 100))

    data = data.reset_index(drop=True)

    data["match_score"] = scores

    return data.sort_values(
        by="match_score",
        ascending=False
    )


# ==========================================
# SKILL GAP ANALYSIS
# ==========================================

def skill_gap_analysis(user_skills, target_category):

    target_courses = df[
        df["category"] == target_category
    ]

    required_skills = set()

    for skills in target_courses["skills"]:
        required_skills.update(skills)

    current_skills = set(user_skills)

    missing_skills = (
        required_skills - current_skills
    )

    available_skills = (
        required_skills & current_skills
    )

    return available_skills, missing_skills


# ==========================================
# LEARNING ROADMAP
# ==========================================

def generate_roadmap(missing_skills):

    roadmap = []

    for index, skill in enumerate(
        sorted(missing_skills), start=1
    ):

        roadmap.append({
            "Step": index,
            "Skill": skill,
            "Status": "Not Started"
        })

    return pd.DataFrame(roadmap)


# ==========================================
# HEADER
# ==========================================

st.title("🎓 Advanced Expert Course Recommender")

st.markdown("""
### AI-Powered Personalized Learning Assistant

Discover the best courses, analyze your skills,
and build your personalized learning journey.
""")

st.divider()


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("👤 Your Learning Profile")

user_name = st.sidebar.text_input(
    "Your Name",
    value="Student"
)

category = st.sidebar.selectbox(
    "Specialization",
    [
        "All",
        "Programming",
        "Data Science",
        "Artificial Intelligence",
        "Web Development",
        "Cybersecurity"
    ]
)

level = st.sidebar.selectbox(
    "Your Current Level",
    [
        "Beginner",
        "Intermediate",
        "Advanced"
    ]
)

learning_style = st.sidebar.selectbox(
    "Learning Style",
    [
        "Practical",
        "Theoretical"
    ]
)

all_skills = sorted(
    set(
        skill
        for skills in df["skills"]
        for skill in skills
    )
)

user_skills = st.sidebar.multiselect(
    "Select Your Current Skills",
    all_skills
)


# ==========================================
# MAIN TABS
# ==========================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🏠 Home",
    "🤖 AI Recommendations",
    "📊 Skill Analysis",
    "🗺️ Learning Roadmap",
    "⭐ My Dashboard"
])


# ==========================================
# TAB 1 - HOME
# ==========================================

with tab1:

    st.header("Welcome, " + user_name + "! 👋")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Available Courses",
            len(df)
        )

    with col2:
        st.metric(
            "Learning Fields",
            df["category"].nunique()
        )

    with col3:
        st.metric(
            "Your Skills",
            len(user_skills)
        )

    st.divider()

    st.subheader("About Our System")

    st.write("""
    Our intelligent recommendation system helps students
    discover the most suitable educational courses.

    The system uses Machine Learning and Natural Language
    Processing techniques to analyze course descriptions
    and match them with student interests and skills.
    """)

    st.subheader("System Features")

    features = [
        "🤖 Machine Learning Recommendations",
        "📊 Skill Gap Analysis",
        "🗺️ Personalized Learning Roadmap",
        "⭐ Course Ratings",
        "💾 Favorite Courses",
        "📈 Learning Dashboard"
    ]

    for feature in features:
        st.write("✔️ " + feature)


# ==========================================
# TAB 2 - RECOMMENDATIONS
# ==========================================

with tab2:

    st.header("🤖 AI Course Recommendations")

    st.write(
        "Get personalized recommendations based on your skills."
    )

    if st.button("🚀 Generate Recommendations"):

        if not user_skills:
            st.warning(
                "Please select at least one skill from the sidebar."
            )

        else:

            results = recommend_courses(
                user_skills,
                category,
                level,
                learning_style
            )

            st.session_state.recommendations = results

    if "recommendations" in st.session_state:

        results = st.session_state.recommendations

        if not results.empty:

            st.success(
                f"Found {len(results)} recommended courses!"
            )

            for _, course in results.head(10).iterrows():

                with st.container(border=True):

                    st.subheader(
                        "🎓 " + course["title"]
                    )

                    col1, col2 = st.columns(2)

                    with col1:

                        st.write(
                            "**Category:** " + course["category"]
                        )

                        st.write(
                            "**Level:** " + course["level"]
                        )

                        st.write(
                            "**Duration:** " + course["duration"]
                        )

                    with col2:

                        st.write(
                            "**Platform:** " + course["platform"]
                        )

                        st.write(
                            "**Rating:** ⭐ " + str(course["rating"])
                        )

                        st.write(
                            "**AI Match:** " +
                            str(round(course["match_score"], 1)) + "%"
                        )

                    st.write(
                        "**Skills:** " +
                        ", ".join(course["skills"])
                    )

                    st.write(course["description"])

                    if st.button(
                        "⭐ Save Course",
                        key="save_" + course["title"]
                    ):

                        save_favorite(
                            st.session_state.user_id,
                            course["title"]
                        )

                        st.success("Course saved successfully!")

                    rating = st.selectbox(
                        "Rate this course",
                        [1, 2, 3, 4, 5],
                        key="rating_" + course["title"]
                    )

                    if st.button(
                        "Submit Rating",
                        key="submit_" + course["title"]
                    ):

                        save_rating(
                            st.session_state.user_id,
                            course["title"],
                            rating
                        )

                        st.success("Thank you for your feedback!")

        else:

            st.info("No matching courses found.")


# ==========================================
# TAB 3 - SKILL ANALYSIS
# ==========================================

with tab3:

    st.header("📊 Skill Gap Analysis")

    target_category = st.selectbox(
        "Choose your target career field",
        [
            "Programming",
            "Data Science",
            "Artificial Intelligence",
            "Web Development",
            "Cybersecurity"
        ]
    )

    if st.button("🔍 Analyze My Skills"):

        available, missing = skill_gap_analysis(
            user_skills,
            target_category
        )

        st.subheader("Your Current Skills")

        if available:
            st.success(", ".join(sorted(available)))
        else:
            st.info("No matching skills found yet.")

        st.subheader("Skills You Need to Learn")

        if missing:
            st.warning(", ".join(sorted(missing)))
        else:
            st.success(
                "You have all the skills listed in our dataset for this field!"
            )

        total = len(available) + len(missing)

        if total > 0:

            percentage = (
                len(available) / total
            ) * 100

            st.metric(
                "Skill Coverage",
                f"{percentage:.1f}%"
            )

            st.progress(percentage / 100)


# ==========================================
# TAB 4 - ROADMAP
# ==========================================

with tab4:

    st.header("🗺️ Personalized Learning Roadmap")

    roadmap_category = st.selectbox(
        "Select Your Career Goal",
        [
            "Programming",
            "Data Science",
            "Artificial Intelligence",
            "Web Development",
            "Cybersecurity"
        ]
    )

    if st.button("Generate My Roadmap"):

        available, missing = skill_gap_analysis(
            user_skills,
            roadmap_category
        )

        roadmap = generate_roadmap(missing)

        st.session_state.roadmap = roadmap

    if "roadmap" in st.session_state:

        roadmap = st.session_state.roadmap

        if not roadmap.empty:

            st.success("Your learning roadmap is ready!")

            st.dataframe(
                roadmap,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.success(
                "Great! No missing skills were identified in our dataset."
            )


# ==========================================
# TAB 5 - DASHBOARD
# ===================================
with tab5:

    st.header("⭐ My Learning Dashboard")

    favorites = get_favorites(
        st.session_state.user_id
    )

    ratings = get_ratings(
        st.session_state.user_id
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Saved Courses",
        len(favorites)
    )

    col2.metric(
        "Total Ratings",
        len(ratings)
    )

    if len(ratings) > 0:

        average_rating = ratings["rating"].mean()

    else:

        average_rating = 0

    col3.metric(
        "Average Rating",
        f"{average_rating:.1f}/5"
    )

    st.divider()

    st.subheader("My Favorite Courses")

    if not favorites.empty:

        st.dataframe(
            favorites,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("You haven't saved any courses yet.")

    st.subheader("My Course Ratings")

    if not ratings.empty:

        st.dataframe(
            ratings,
            use_container_width=True,
            hide_index=True
        )

        st.bar_chart(
            ratings.set_index("course_name")["rating"]
        )

    else:

        st.info("No ratings available yet.")


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown("""
<div style="text-align:center">

<h4>🎓 Advanced Expert Course Recommender</h4>

<p>Powered by Python, Machine Learning and Streamlit</p>

<p>Personalized Learning • Smart Recommendations • Skill Analysis</p>

</div>
""", unsafe_allow_html=True)

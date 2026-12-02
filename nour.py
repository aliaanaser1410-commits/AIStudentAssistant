import streamlit as st
import math
import re
from collections import Counter

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Advanced Expert Course Recommender",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 2. CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #0E1117;
    color: #FFFFFF;
}

header {
    background-color: transparent !important;
}

h1, h2, h3, h4 {
    color: #FFFFFF !important;
    font-weight: bold !important;
}

p, label, li {
    color: #E0E6F0 !important;
}

.stMarkdown {
    color: #E0E6F0 !important;
}

[data-testid="stSidebar"] {
    background-color: #171D29;
}

[data-testid="stMetric"] {
    background-color: #1B2635;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #26374A;
}

[data-testid="stMetricValue"] {
    color: #00D4AA !important;
}

[data-testid="stMetricLabel"] {
    color: #D1D9E6 !important;
}

.stButton button {
    background-color: #00A88F;
    color: white !important;
    border: none;
    border-radius: 9px;
    font-weight: bold;
}

.stButton button:hover {
    background-color: #008F78;
    color: white !important;
}

input, textarea {
    color: white !important;
}

[data-baseweb="select"] {
    background-color: #202936;
}

hr {
    border-color: #344154;
}

.course-card {
    background-color: #1B2635;
    border: 1px solid #344154;
    padding: 20px;
    border-radius: 14px;
    margin-bottom: 15px;
}

.badge {
    color: #00D4AA;
    font-weight: bold;
}

.small-text {
    color: #D1D9E6 !important;
    font-size: 14px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. COURSE DATASET
# ==========================================

COURSES = [

{
"id": 1,
"title": "Python Fundamentals",
"field": "Programming",
"level": "Beginner",
"skills": ["Python", "Programming", "Logic"],
"style": "Practical",
"duration": "4 Weeks",
"description": "Learn Python basics, variables, loops and functions.",
"career": "Python Developer"
},

{
"id": 2,
"title": "Advanced Python Programming",
"field": "Programming",
"level": "Advanced",
"skills": ["Python", "OOP", "Algorithms", "Decorators"],
"style": "Practical",
"duration": "8 Weeks",
"description": "Master advanced Python, OOP, decorators and generators.",
"career": "Python Developer"
},

{
"id": 3,
"title": "Data Structures and Algorithms",
"field": "Programming",
"level": "Intermediate",
"skills": ["Python", "Algorithms", "Data Structures"],
"style": "Theoretical",
"duration": "6 Weeks",
"description": "Study algorithms, data structures and problem solving.",
"career": "Software Engineer"
},

{
"id": 4,
"title": "Machine Learning Fundamentals",
"field": "Artificial Intelligence",
"level": "Intermediate",
"skills": ["Python", "Machine Learning", "Statistics"],
"style": "Practical",
"duration": "8 Weeks",
"description": "Understand supervised and unsupervised learning.",
"career": "Machine Learning Engineer"
},

{
"id": 5,
"title": "Deep Learning",
"field": "Artificial Intelligence",
"level": "Advanced",
"skills": ["Python", "Deep Learning", "Neural Networks"],
"style": "Practical",
"duration": "10 Weeks",
"description": "Learn neural networks and deep learning architectures.",
"career": "AI Engineer"
},

{
"id": 6,
"title": "Natural Language Processing",
"field": "Artificial Intelligence",
"level": "Advanced",
"skills": ["Python", "NLP", "Machine Learning"],
"style": "Practical",
"duration": "8 Weeks",
"description": "Build intelligent systems that understand human language.",
"career": "NLP Engineer"
},

{
"id": 7,
"title": "Data Analysis with Python",
"field": "Data Science",
"level": "Intermediate",
"skills": ["Python", "Data Analysis", "Statistics"],
"style": "Practical",
"duration": "6 Weeks",
"description": "Analyze data and discover meaningful insights.",
"career": "Data Analyst"
},

{
"id": 8,
"title": "Advanced Data Science",
"field": "Data Science",
"level": "Advanced",
"skills": ["Python", "Data Science", "Machine Learning", "Statistics"],
"style": "Practical",
"duration": "12 Weeks",
"description": "Explore advanced data science techniques and predictive models.",
"career": "Data Scientist"
},

{
"id": 9,
"title": "SQL Database Management",
"field": "Database",
"level": "Beginner",
"skills": ["SQL", "Database", "Data Management"],
"style": "Practical",
"duration": "4 Weeks",
"description": "Learn SQL queries and relational databases.",
"career": "Database Developer"
},

{
"id": 10,
"title": "Advanced SQL",
"field": "Database",
"level": "Advanced",
"skills": ["SQL", "Database", "Optimization"],
"style": "Practical",
"duration": "6 Weeks",
"description": "Master complex SQL queries and database optimization.",
"career": "Database Administrator"
},

{
"id": 11,
"title": "Web Development",
"field": "Web Development",
"level": "Beginner",
"skills": ["HTML", "CSS", "JavaScript"],
"style": "Practical",
"duration": "8 Weeks",
"description": "Create modern websites using frontend technologies.",
"career": "Frontend Developer"
},

{
"id": 12,
"title": "Advanced JavaScript",
"field": "Web Development",
"level": "Advanced",
"skills": ["JavaScript", "React", "Web Development"],
"style": "Practical",
"duration": "8 Weeks",
"description": "Build advanced interactive web applications.",
"career": "Frontend Developer"
},

{
"id": 13,
"title": "Cyber Security Fundamentals",
"field": "Cyber Security",
"level": "Beginner",
"skills": ["Networking", "Security", "Linux"],
"style": "Theoretical",
"duration": "6 Weeks",
"description": "Understand cybersecurity principles and digital protection.",
"career": "Security Analyst"
},

{
"id": 14,
"title": "Advanced Cyber Security",
"field": "Cyber Security",
"level": "Advanced",
"skills": ["Networking", "Security", "Linux", "Risk Analysis"],
"style": "Practical",
"duration": "10 Weeks",
"description": "Study defensive security and security assessment.",
"career": "Cyber Security Engineer"
},

{
"id": 15,
"title": "Power BI Analytics",
"field": "Data Science",
"level": "Intermediate",
"skills": ["Power BI", "Data Analysis", "Visualization"],
"style": "Practical",
"duration": "5 Weeks",
"description": "Create professional dashboards and reports.",
"career": "Business Intelligence Analyst"
},

{
"id": 16,
"title": "Statistics for Data Science",
"field": "Data Science",
"level": "Intermediate",
"skills": ["Statistics", "Probability", "Data Analysis"],
"style": "Theoretical",
"duration": "6 Weeks",
"description": "Learn probability, statistics and data interpretation.",
"career": "Data Scientist"
},

{
"id": 17,
"title": "Computer Vision",
"field": "Artificial Intelligence",
"level": "Advanced",
"skills": ["Python", "Computer Vision", "Deep Learning"],
"style": "Practical",
"duration": "10 Weeks",
"description": "Build intelligent image processing applications.",
"career": "Computer Vision Engineer"
},

{
"id": 18,
"title": "Software Engineering",
"field": "Programming",
"level": "Intermediate",
"skills": ["Programming", "OOP", "Algorithms", "Testing"],
"style": "Theoretical",
"duration": "8 Weeks",
"description": "Learn software design, testing and development practices.",
"career": "Software Engineer"
}

]


# ==========================================
# 4. SESSION STATE
# ==========================================

if "favorites" not in st.session_state:
    st.session_state.favorites = []

if "feedback" not in st.session_state:
    st.session_state.feedback = {}

if "profile" not in st.session_state:
    st.session_state.profile = None

if "recommendations" not in st.session_state:
    st.session_state.recommendations = []


# ==========================================
# 5. TF-IDF ALGORITHM
# ==========================================

def tokenize(text):

    return re.findall(
        r"[a-zA-Z0-9+#]+",
        str(text).lower()
    )


def calculate_tfidf(documents):

    tokenized = [
        tokenize(doc)
        for doc in documents
    ]

    document_count = len(documents)

    vocabulary = set()

    for words in tokenized:
        vocabulary.update(words)

    idf = {}

    for word in vocabulary:

        count = sum(
            1 for words in tokenized
            if word in words
        )

        idf[word] = math.log(
            (document_count + 1) / (count + 1)
        ) + 1

    vectors = []

    for words in tokenized:

        frequencies = Counter(words)

        vector = {}

        for word, count in frequencies.items():

            tf = count / max(len(words), 1)

            vector[word] = tf * idf[word]

        vectors.append(vector)

    return vectors


# ==========================================
# 6. COSINE SIMILARITY
# ==========================================

def cosine_similarity(vector1, vector2):

    common = set(vector1) & set(vector2)

    dot_product = sum(
        vector1[word] * vector2[word]
        for word in common
    )

    norm1 = math.sqrt(
        sum(value ** 2 for value in vector1.values())
    )

    norm2 = math.sqrt(
        sum(value ** 2 for value in vector2.values())
    )

    if norm1 == 0 or norm2 == 0:
        return 0.0

    return dot_product / (norm1 * norm2)


# ==========================================
# 7. RECOMMENDATION ENGINE
# ==========================================

def recommend_courses(profile):

    documents = []

    for course in COURSES:

        text = (
            course["title"] + " " +
            course["field"] + " " +
            " ".join(course["skills"]) + " " +
            course["description"]
        )

        documents.append(text)

    profile_text = (
        profile["field"] + " " +
        " ".join(profile["skills"]) + " " +
        profile["goal"] + " " +
        profile["style"]
    )

    documents.append(profile_text)

    vectors = calculate_tfidf(documents)

    profile_vector = vectors[-1]

    results = []

    level_score = {
        "Beginner": 1,
        "Intermediate": 2,
        "Advanced": 3
    }

    student_level = level_score[profile["level"]]

    for index, course in enumerate(COURSES):

        similarity = cosine_similarity(
            profile_vector,
            vectors[index]
        )

        course_level = level_score[course["level"]]

        if course_level == student_level:
            level_match = 1.0

        elif course_level < student_level:
            level_match = 0.7

        else:
            level_match = 0.85

        style_match = (
            1.0 if course["style"] == profile["style"]
            else 0.6
        )

        field_match = (
            1.0 if course["field"] == profile["field"]
            else 0.0
        )

        final_score = (
            similarity * 0.60 +
            level_match * 0.20 +
            style_match * 0.10 +
            field_match * 0.10
        )

        results.append({
            "course": course,
            "score": final_score * 100
        })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results


# ==========================================
# 8. SKILL GAP ANALYSIS
# ==========================================

def skill_gap_analysis(profile):

    required_skills = set()

    for course in COURSES:

        if course["field"] == profile["field"]:

            required_skills.update(
                course["skills"]
            )

    student_skills = {
        skill.lower()
        for skill in profile["skills"]
    }

    missing = [
        skill for skill in required_skills
        if skill.lower() not in student_skills
    ]

    available = [
        skill for skill in required_skills
        if skill.lower() in student_skills
    ]

    return available, missing


# ==========================================
# 9. CAREER RECOMMENDATION
# ==========================================

def career_recommendations(profile):

    career_scores = {}

    for course in COURSES:

        score = 0

        for skill in profile["skills"]:

            if skill.lower() in [
                item.lower()
                for item in course["skills"]
            ]:

                score += 1

        career = course["career"]

        career_scores[career] = (
            career_scores.get(career, 0) + score
        )

    return sorted(
        career_scores.items(),
        key=lambda item: item[1],
        reverse=True
    )


# ==========================================
# 10. COURSE CARD
# ==========================================

def show_course(result, key_prefix="course"):

    course = result["course"]

    score = result["score"]

    st.markdown(
        f"""
        <div class="course-card">

        <h3>{course['title']}</h3>

        <p>
        <span class="badge">
        Match Score: {score:.1f}%
        </span>
        </p>

        <p>{course['description']}</p>

        <p>
        🎯 Field: {course['field']}
        </p>

        <p>
        📊 Level: {course['level']}
        </p>

        <p>
        ⏱ Duration: {course['duration']}
        </p>

        <p>
        💼 Career: {course['career']}
        </p>

        </div>
        """,
        unsafe_allow_html=True
    )

    favorite_key = f"{key_prefix}_{course['id']}"

    if course["id"] in st.session_state.favorites:

        if st.button(
            "Remove from Favorites",
            key=favorite_key
        ):

            st.session_state.favorites.remove(
                course["id"]
            )

            st.rerun()

    else:

        if st.button(
            "⭐ Add to Favorites",
            key=favorite_key
        ):

            st.session_state.favorites.append(
                course["id"]
            )

            st.rerun()


# ==========================================
# 11. HEADER
# ==========================================

st.title(
    "🎓 Advanced Expert Course Recommender"
)

st.subheader(
    "AI-Powered Personalized Learning Assistant"
)

st.markdown(
    "Discover the best courses, analyze your skills, "
    "and build your personalized learning journey."
)

st.divider()


# ==========================================
# 12. SIDEBAR
# ==========================================

st.sidebar.title("🎓 Navigation")

page = st.sidebar.radio(
    "Choose a Page",
    [
        "Home",
        "AI Recommendations",
        "Skill Gap Analysis",
        "Learning Roadmap",
        "Career Suggestions",
        "Course Catalog",
        "Favorites",
        "Student Dashboard"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "Advanced Expert Course Recommender "
    "helps students discover suitable learning paths."
)


# ==========================================
# 13. HOME PAGE
# ==========================================

if page == "Home":

    st.header("Welcome, Student! 👋")

    st.write(
        "Your personalized AI learning journey starts here."
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Available Courses",
            len(COURSES)
        )

    with col2:

        st.metric(
            "Learning Fields",
            len(set(
                course["field"]
                for course in COURSES
            ))
        )

    with col3:

        st.metric(
            "Favorite Courses",
            len(st.session_state.favorites)
        )

    st.divider()

    st.subheader("Create Your Learning Profile")

    with st.form("profile_form"):

        name = st.text_input(
            "Your Name",
            placeholder="Enter your name"
        )

        field = st.selectbox(
            "What is your main field?",
            [
                "Programming",
                "Artificial Intelligence",
                "Data Science",
                "Database",
                "Web Development",
                "Cyber Security"
            ]
        )

        level = st.selectbox(
            "Your Current Level",
            [
                "Beginner",
                "Intermediate",
                "Advanced"
            ]
        )

        style = st.selectbox(
            "Preferred Learning Style",
            [
                "Practical",
                "Theoretical"
            ]
        )

        skills_text = st.text_input(
            "Your Current Skills",
            placeholder="Python, SQL, HTML"
        )

        goal = st.text_input(
            "Your Learning Goal",
            placeholder="Machine Learning Engineer"
        )

        submitted = st.form_submit_button(
            "🚀 Generate My AI Recommendations"
        )

        if submitted:

            if not name.strip():

                st.error("Please enter your name.")

            elif not goal.strip():

                st.error("Please enter your learning goal.")

            else:

                skills = [
                    item.strip()
                    for item in skills_text.split(",")
                    if item.strip()
                ]

                st.session_state.profile = {
                    "name": name.strip(),
                    "field": field,
                    "level": level,
                    "style": style,
                    "skills": skills,
                    "goal": goal.strip()
                }

                st.session_state.recommendations = (
                    recommend_courses(
                        st.session_state.profile
                    )
                )

                st.success(
                    "Your personalized profile was created successfully!"
                )

                st.rerun()


# ==========================================
# 14. AI RECOMMENDATIONS PAGE
# ==========================================

elif page == "AI Recommendations":

    st.header("🤖 AI Course Recommendations")

    if not st.session_state.profile:

        st.warning(
            "Please create your student profile from Home first."
        )

    else:

        results = st.session_state.recommendations

        st.success(
            f"Recommendations for "
            f"{st.session_state.profile['name']}"
        )

        number = st.slider(
            "Number of Recommendations",
            1,
            10,
            5
        )

        for result in results[:number]:

            show_course(result, "recommend")


        st.divider()

        st.subheader("Rate Your Recommendations")

        rating = st.select_slider(
            "How useful are these recommendations?",
            options=[
                1, 2, 3, 4, 5
            ],
            value=3
        )

        if st.button("Submit Feedback"):

            st.session_state.feedback[
                st.session_state.profile["name"]
            ] = rating

            st.success(
                "Thank you for your feedback!"
            )


# ==========================================
# 15. SKILL GAP ANALYSIS PAGE
# ==========================================
elif page == "Skill Gap Analysis":

    st.header("📊 Skill Gap Analysis")

    if not st.session_state.profile:

        st.warning(
            "Create your profile first."
        )

    else:

        available, missing = skill_gap_analysis(
            st.session_state.profile
        )

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Available Skills",
                len(available)
            )

        with col2:

            st.metric(
                "Missing Skills",
                len(missing)
            )

        st.divider()

        st.subheader("Your Current Skills")

        if available:

            for skill in available:

                st.success(f"✓ {skill}")

        else:

            st.info(
                "No matching skills found in this field yet."
            )

        st.subheader("Skills You Should Develop")

        if missing:

            for skill in missing:

                st.warning(f"📌 {skill}")

        else:

            st.success(
                "Excellent! No missing skills were identified."
            )


# ==========================================
# 16. LEARNING ROADMAP PAGE
# ==========================================

elif page == "Learning Roadmap":

    st.header("🗺 Personalized Learning Roadmap")

    if not st.session_state.profile:

        st.warning(
            "Create your profile first."
        )

    else:

        results = st.session_state.recommendations

        st.write(
            "Follow this suggested learning sequence:"
        )

        for index, result in enumerate(
            results[:5], start=1
        ):

            course = result["course"]

            st.markdown(
                f"""
                <div class="course-card">

                <h3>Step {index}: {course['title']}</h3>

                <p>{course['description']}</p>

                <p>⏱ {course['duration']}</p>

                </div>
                """,
                unsafe_allow_html=True
            )

        st.info(
            "This roadmap is generated from your profile "
            "and recommendation ranking."
        )


# ==========================================
# 17. CAREER SUGGESTIONS PAGE
# ==========================================

elif page == "Career Suggestions":

    st.header("💼 Career Recommendations")

    if not st.session_state.profile:

        st.warning(
            "Create your profile first."
        )

    else:

        careers = career_recommendations(
            st.session_state.profile
        )

        for career, score in careers[:5]:

            st.markdown(
                f"""
                <div class="course-card">

                <h3>💼 {career}</h3>

                <p>Matching Skills: {score}</p>

                </div>
                """,
                unsafe_allow_html=True
            )


# ==========================================
# 18. COURSE CATALOG PAGE
# ==========================================

elif page == "Course Catalog":

    st.header("📚 Course Catalog")

    selected_field = st.selectbox(
        "Filter by Field",
        ["All"] + sorted(set(
            course["field"]
            for course in COURSES
        ))
    )

    selected_level = st.selectbox(
        "Filter by Level",
        [
            "All",
            "Beginner",
            "Intermediate",
            "Advanced"
        ]
    )

    filtered_courses = COURSES

    if selected_field != "All":

        filtered_courses = [
            course for course in filtered_courses
            if course["field"] == selected_field
        ]

    if selected_level != "All":

        filtered_courses = [
            course for course in filtered_courses
            if course["level"] == selected_level
        ]

    st.write(
        f"Found {len(filtered_courses)} courses."
    )

    for course in filtered_courses:

        show_course(
            {
                "course": course,
                "score": 100
            },
            "catalog"
        )


# ==========================================
# 19. FAVORITES PAGE
# ==========================================

elif page == "Favorites":

    st.header("⭐ My Favorite Courses")

    favorite_courses = [
        course for course in COURSES
        if course["id"] in st.session_state.favorites
    ]

    if not favorite_courses:

        st.info(
            "You haven't added any favorite courses yet."
        )

    else:

        for course in favorite_courses:

            show_course(
                {
                    "course": course,
                    "score": 100
                },
                "favorite"
            )


# ==========================================
# 20. STUDENT DASHBOARD
# ==========================================

elif page == "Student Dashboard":

    st.header("📈 Student Dashboard")

    if not st.session_state.profile:

        st.warning(
            "Create your profile first."
        )

    else:

        profile = st.session_state.profile

        st.subheader(
            f"Welcome, {profile['name']}!"
        )

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Recommended Courses",
                len(st.session_state.recommendations)
            )

        with col2:

            st.metric(
                "Favorite Courses",
                len(st.session_state.favorites)
            )

        with col3:

            st.metric(
                "Your Skills",
                len(profile["skills"])
            )

        st.divider()

        st.subheader("Student Information")

        st.write(
            f"**Field:** {profile['field']}"
        )

        st.write(
            f"**Level:** {profile['level']}"
        )

        st.write(
            f"**Learning Style:** {profile['style']}"
        )

        st.write(
            f"**Career Goal:** {profile['goal']}"
        )

        st.write(
            f"**Skills:** {', '.join(profile['skills']) or 'Not specified'}"
        )

        st.divider()

        st.subheader("Feedback History")

        if st.session_state.feedback:

            for name, rating in st.session_state.feedback.items():

                st.write(
                    f"{name}: {rating}/5 ⭐"
                )

        else:

            st.info(
                "No feedback submitted yet."
            )


# ==========================================
# 21. FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; padding:20px;">

    <h4>Advanced Expert Course Recommender</h4>

    <p style="color:#D1D9E6;">
    AI-Powered Personalized Learning Assistant
    </p>

    <p style="color:#00D4AA;">
    Built with Python and Streamlit
    </p>

    </div>
    """,
    unsafe_allow_html=True
)
            

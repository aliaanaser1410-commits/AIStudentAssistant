import streamlit as st
import pandas as pd
import plotly.express as px

from database import init_db, save_feedback, load_feedback, set_progress, load_progress
from recommender import (
    build_user_profile, recommend_courses, skill_gap,
    build_career_roadmap, ranking_metrics
)

st.set_page_config(page_title="Advanced Expert Course Recommender", page_icon="🎓", layout="wide")
init_db()

@st.cache_data
def load_courses():
    return pd.read_csv("data/courses.csv")

courses = load_courses()
st.title("🎓 Advanced Expert Course Recommender")
st.caption("AI-powered learning recommendations, skill-gap analysis, and career roadmaps.")

with st.sidebar:
    st.header("👤 Your learning profile")
    user_id = st.text_input("Create a username / profile ID", value="student01")
    category = st.selectbox("Main field", ["Any"] + sorted(courses["category"].unique().tolist()))
    level = st.selectbox("Current level", ["Beginner", "Intermediate", "Advanced"], index=1)
    career_goal = st.selectbox("Career goal", ["AI Engineer", "Data Scientist", "Data Analyst", "Backend Developer"])
    goals = st.text_input("What do you want to learn?", "machine learning, data science")
    known_skills = st.text_input("Skills you already know (comma separated)", "Python")
    target_skills = st.text_input("Skills you want to gain (comma separated)",
                                  "machine learning, statistics, deep learning, deployment")
    learning_style = st.selectbox("Preferred learning style", ["Practical projects", "Video lessons", "Reading", "Mixed"])
    weekly_hours = st.slider("Available study hours per week", 1, 30, 6)
    budget = st.selectbox("Budget", ["Free", "Any"])
    top_n = st.slider("Number of recommendations", 3, 10, 5)

profile_text = build_user_profile(category, level, goals, known_skills, target_skills, learning_style, career_goal)
feedback = load_feedback()
recs = recommend_courses(courses, profile_text, category, level, known_skills, top_n, feedback)
gaps = skill_gap(courses, known_skills, target_skills)
roadmap = build_career_roadmap(courses, career_goal)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "✨ Recommendations", "🧩 Skill Gap", "🗺️ Career Roadmap", "📊 Dashboard", "🔎 Compare Courses"
])

with tab1:
    st.subheader("Your best-matching courses")
    st.info("Scores are ranking estimates based on the sample dataset—not guaranteed measures of course quality.")
    display = recs.copy()
    display["match_%"] = (display["final_score"].clip(0, 1) * 100).round(1)
    for _, row in display.iterrows():
        with st.container(border=True):
            left, right = st.columns([4, 1])
            with left:
                st.markdown(f"### {row['title']}")
                st.write(f"**{row['category']} · {row['level']}**")
                st.write(row["description"])
                st.caption(f"Skills: {row['skills']}")
                st.caption(f"{row['duration_hours']} hours · Rating {row['rating']} · {row['language']} · {row['platform']}")
                st.link_button("Open course source", row["url"])
            with right:
                st.metric("Match", f"{row['match_%']}%")
                rating = st.slider("Your rating", 1, 5, 4, key=f"rate_{row['course_id']}")
                if st.button("Submit feedback", key=f"fb_{row['course_id']}"):
                    save_feedback(user_id, row["course_id"], rating)
                    st.success("Thanks! Your feedback was saved.")
    st.caption("Tip: use real course data and enough user ratings before treating collaborative recommendations as reliable.")

with tab2:
    st.subheader("Skill gap analysis")
    st.write("Skills you listed as targets but not as known skills:")
    if gaps:
        for item in gaps:
            st.markdown(f"**{item['skill']}**")
            if item["suggested_courses"]:
                st.caption("Suggested courses: " + " · ".join(item["suggested_courses"]))
            else:
                st.caption("No matching course in the current dataset.")
    else:
        st.success("Your known skills already cover the target skills you entered.")
    if gaps:
        gap_df = pd.DataFrame(gaps)
        st.metric("Skills to develop", len(gaps))

with tab3:
    st.subheader(f"Learning roadmap: {career_goal}")
    total_hours = 0
    for item in roadmap:
        total_hours += float(item["duration_hours"])
        st.markdown(f"**Step {item['step']}: {item['title']}**")
        st.caption(f"Skills: {item['skills']} · Estimated duration: {item['duration_hours']} hours")
    weeks = max(1, round(total_hours / max(1, weekly_hours)))
    st.success(f"Estimated learning time: {total_hours:.0f} hours (about {weeks} weeks at {weekly_hours} hours/week).")
    st.caption("Roadmap order is a starter template. Validate prerequisites and adjust it with subject experts.")

with tab4:
    st.subheader("Learning dashboard")
    progress = load_progress(user_id)
    done_ids = set(progress.loc[progress["completed"] == 1, "course_id"]) if not progress.empty else set()
    c1, c2, c3 = st.columns(3)
    c1.metric("Courses in catalogue", len(courses))
    c2.metric("Completed by you", len(done_ids))
    c3.metric("Feedback entries", len(feedback))
    st.markdown("### Track course completion")
    for _, row in courses.iterrows():
        current = row["course_id"] in done_ids
        completed = st.checkbox(f"{row['title']}", value=current, key=f"progress_{row['course_id']}")
        if completed != current:
            set_progress(user_id, row["course_id"], completed)
            st.rerun()
    if not feedback.empty:
        counts = feedback.groupby("course_id").size().reset_index(name="feedback_count")
        chart = counts.merge(courses[["course_id", "title"]], on="course_id")
        st.plotly_chart(px.bar(chart, x="title", y="feedback_count", title="Feedback received by course"),
                        use_container_width=True)
    else:
        st.info("Ratings will appear here after users submit feedback.")

with tab5:
    st.subheader("Compare courses")
    options = courses["title"].tolist()
    chosen = st.multiselect("Choose 2–4 courses", options, default=options[:2], max_selections=4)
    if len(chosen) >= 2:
        comparison = courses[courses["title"].isin(chosen)][
            ["title", "category", "level", "skills", "duration_hours", "rating", "price", "language"]
        ].set_index("title").T
        st.dataframe(comparison, use_container_width=True)

st.divider()
st.subheader("🧪 Recommendation evaluation (demo)")
st.write("To calculate ranking metrics, mark relevant course IDs based on a reviewed test case.")
relevant_text = st.text_input("Relevant course IDs, comma separated (example: C007,C008)", "C007,C008")
relevant_ids = [x.strip() for x in relevant_text.split(",") if x.strip()]
metrics = ranking_metrics(recs["course_id"].tolist(), relevant_ids, k=5)
m1, m2, m3 = st.columns(3)
m1.metric("Precision@5", f"{metrics['Precision@K']:.2f}")
m2.metric("Recall@5", f"{metrics['Recall@K']:.2f}")
m3.metric("NDCG@5", f"{metrics['NDCG@K']:.2f}")

with st.expander("About this prototype / limitations"):
    st.write("""
    - The included CSV is a small demonstration dataset, not a verified catalogue of real courses.
    - URLs marked example.com are placeholders; replace them with checked course links.
    - Collaborative signal uses aggregated course ratings as a basic feedback signal. It is not yet a full user-user or item-item collaborative-filtering model.
    - The learning-style, weekly-hours, and budget fields are collected for future personalization; budget filtering is not applied because the sample catalogue is free.
    - For a research-grade project, collect consented interaction data, create train/test splits, compare baselines, and report Precision@K, Recall@K, NDCG@K, and coverage.
    """)

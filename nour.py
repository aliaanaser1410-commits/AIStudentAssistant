import re
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

LEVEL_ORDER = {"Beginner": 1, "Intermediate": 2, "Advanced": 3}

def _tokens(value):
    if not value:
        return []
    return [x.strip().lower() for x in re.split(r"[,;]", str(value)) if x.strip()]

def prepare_courses(courses):
    df = courses.copy()
    for col in ["title", "category", "level", "skills", "description", "prerequisites"]:
        df[col] = df[col].fillna("").astype(str)
    df["course_text"] = (
        df["title"] + " " + df["category"] + " " + df["level"] + " " +
        df["skills"] + " " + df["description"]
    )
    return df

def build_user_profile(category, level, goals, known_skills, target_skills, learning_style, career_goal):
    parts = [category, level, goals, known_skills, target_skills, learning_style, career_goal]
    return " ".join(str(x) for x in parts if x)

def recommend_courses(courses, profile_text, category=None, level=None,
                      known_skills=None, top_n=10, feedback=None):
    """Hybrid-ish ranking: content similarity + skill coverage + level fit + feedback signal.
    Collaborative signal is added only when enough rating data exists.
    """
    df = prepare_courses(courses)
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = vectorizer.fit_transform(df["course_text"])
    user_vec = vectorizer.transform([profile_text])
    content_scores = cosine_similarity(user_vec, matrix).ravel()

    known = set(_tokens(known_skills or ""))
    skill_scores = []
    level_scores = []
    for _, row in df.iterrows():
        course_skills = set(_tokens(row["skills"]))
        # Encourage useful new skills while not treating every known skill as a gap.
        coverage = len(course_skills - known) / max(1, len(course_skills))
        skill_scores.append(coverage)
        if level:
            diff = abs(LEVEL_ORDER.get(row["level"], 1) - LEVEL_ORDER.get(level, 1))
            level_scores.append(max(0.0, 1 - 0.45 * diff))
        else:
            level_scores.append(0.7)

    df["content_score"] = content_scores
    df["skill_score"] = skill_scores
    df["level_score"] = level_scores
    df["rating_score"] = df["rating"].fillna(0).astype(float) / 5.0

    # Lightweight item-based collaborative signal from real user feedback, if available.
    collaborative = np.zeros(len(df))
    if feedback is not None and not feedback.empty:
        means = feedback.groupby("course_id")["rating"].mean()
        counts = feedback.groupby("course_id")["rating"].count()
        for i, cid in enumerate(df["course_id"]):
            if cid in means.index:
                confidence = min(1.0, counts[cid] / 5.0)
                collaborative[i] = (means[cid] / 5.0) * confidence

    df["collaborative_score"] = collaborative
    df["final_score"] = (
        0.45 * df["content_score"] +
        0.25 * df["skill_score"] +
        0.15 * df["level_score"] +
        0.10 * df["rating_score"] +
        0.05 * df["collaborative_score"]
    )
    if category and category != "Any":
        # Keep category as a preference, not a hard filter.
        df["final_score"] += (df["category"].str.lower() == category.lower()) * 0.12

    return df.sort_values("final_score", ascending=False).head(top_n).reset_index(drop=True)

def skill_gap(courses, known_skills, target_skills):
    known = set(_tokens(known_skills))
    target = set(_tokens(target_skills))
    missing = sorted(target - known)
    course_skill_map = {}
    for _, row in courses.iterrows():
        for skill in _tokens(row.get("skills", "")):
            course_skill_map.setdefault(skill, []).append(row["title"])
    return [{"skill": skill, "suggested_courses": course_skill_map.get(skill, [])[:3]}
            for skill in missing]

def build_career_roadmap(courses, career_goal):
    goal = career_goal.lower()
    paths = {
        "ai engineer": ["Python Fundamentals", "Statistics for Data Science",
                        "Data Analysis with Pandas", "Machine Learning Foundations",
                        "Deep Learning Essentials", "Natural Language Processing",
                        "Cloud and MLOps Basics", "Applied AI Capstone Projects"],
        "data scientist": ["Python Fundamentals", "SQL for Data Analysis",
                           "Statistics for Data Science", "Data Analysis with Pandas",
                           "Machine Learning Foundations", "Applied AI Capstone Projects"],
        "data analyst": ["SQL for Data Analysis", "Data Analysis with Pandas",
                         "Statistics for Data Science", "Power BI Essentials"],
        "backend developer": ["Python Fundamentals", "Git and GitHub Workflow",
                              "Advanced Python Programming", "Backend Development with Python"]
    }
    selected = next((v for k, v in paths.items() if k in goal), paths["ai engineer"])
    lookup = courses.set_index("title", drop=False)
    result = []
    for index, title in enumerate(selected, start=1):
        if title in lookup.index:
            row = lookup.loc[title]
            result.append({"step": index, "title": title, "skills": row["skills"],
                           "duration_hours": row["duration_hours"]})
    return result

def ranking_metrics(recommended_ids, relevant_ids, k=5):
    relevant = set(relevant_ids)
    top = list(recommended_ids[:k])
    hits = [1 if x in relevant else 0 for x in top]
    precision = sum(hits) / max(1, k)
    recall = sum(hits) / max(1, len(relevant))
    dcg = sum(hit / np.log2(i + 2) for i, hit in enumerate(hits))
    ideal = sum(1 / np.log2(i + 2) for i in range(min(len(relevant), k)))
    ndcg = dcg / ideal if ideal else 0.0
    return {"Precision@K": precision, "Recall@K": recall, "NDCG@K": ndcg}

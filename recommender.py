"""
recommender.py
Machine Learning Course Recommendation Engine
for Advanced Expert Course Recommender System.

Implements:
- TF-IDF Vectorization (unigrams + bigrams)
- Cosine Similarity content-based scoring
- Multi-factor personalized ranking (difficulty, language, learning style, study pace)
- Explainable AI recommendation rationales
- Career Skill-Gap Analysis
- 4-Stage Personalized Learning Path Generator (Beginner -> Expert)
- Safe fallback ranking when input vectors are sparse or empty
"""

from typing import Any, Dict, List, Set, Tuple
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DIFFICULTY_ORDER: Dict[str, int] = {
    "Beginner": 1,
    "Intermediate": 2,
    "Advanced": 3,
    "Expert": 4,
}

# Career Goal Competency Matrix for Skill-Gap Analysis
CAREER_COMPETENCY_MAP: Dict[str, List[str]] = {
    "Machine Learning Engineer": [
        "Python",
        "Scikit-Learn",
        "PyTorch",
        "Deep Learning",
        "Feature Engineering",
        "Statistics",
        "SQL",
        "Git",
        "Docker",
        "MLOps",
        "FastAPI",
        "Algorithms",
    ],
    "Data Scientist": [
        "Python",
        "Pandas",
        "NumPy",
        "Statistics",
        "Hypothesis Testing",
        "Machine Learning",
        "Scikit-Learn",
        "SQL",
        "Data Visualization",
        "Feature Engineering",
        "A/B Testing",
    ],
    "AI Engineer": [
        "Python",
        "Deep Learning",
        "PyTorch",
        "LLMs",
        "RAG",
        "Vector Databases",
        "Prompt Engineering",
        "NLP",
        "FastAPI",
        "Docker",
        "APIs",
    ],
    "Data Analyst": [
        "Python",
        "Pandas",
        "NumPy",
        "SQL",
        "Data Cleaning",
        "Exploratory Data Analysis",
        "Data Visualization",
        "Statistics",
        "KPI Design",
        "Time Series Analysis",
    ],
    "Computer Vision Engineer": [
        "Python",
        "OpenCV",
        "PyTorch",
        "Deep Learning",
        "CNNs",
        "Object Detection",
        "Image Segmentation",
        "Linear Algebra",
        "NumPy",
        "Docker",
    ],
    "NLP Engineer": [
        "Python",
        "NLP",
        "Transformers",
        "Hugging Face",
        "PyTorch",
        "Tokenization",
        "TF-IDF",
        "Information Retrieval",
        "LLMs",
        "Embeddings",
    ],
    "Full-Stack Developer": [
        "Python",
        "HTML5",
        "CSS3",
        "JavaScript",
        "React",
        "FastAPI",
        "Django",
        "SQL",
        "REST APIs",
        "Git",
        "Docker",
    ],
    "Software Engineer": [
        "Python",
        "Data Structures",
        "Algorithms",
        "OOP",
        "Design Patterns",
        "Git",
        "SQL",
        "Unit Testing",
        "CI/CD",
        "System Design",
        "Docker",
    ],
    "Cybersecurity Analyst": [
        "Cybersecurity",
        "Network Security",
        "Python",
        "Cryptography",
        "OWASP Top 10",
        "Web Security",
        "Penetration Testing",
        "Security Automation",
        "Packet Analysis",
        "AI Security",
    ],
    "Data Engineer": [
        "Python",
        "SQL",
        "PostgreSQL",
        "Data Warehousing",
        "Dimensional Modeling",
        "ELT",
        "NoSQL",
        "Docker",
        "Git",
        "Data Pipelines",
    ],
}


def _normalize_skill_tokens(raw_text: str) -> Set[str]:
    """Parse comma-separated skill strings into a clean, lowercase set."""
    if not raw_text:
        return set()
    return {
        token.strip().lower()
        for token in raw_text.split(",")
        if token.strip() and token.strip().lower() not in {"none", "n/a"}
    }


def _extract_display_skills(raw_text: str) -> List[str]:
    """Parse comma-separated skill strings preserving original casing."""
    if not raw_text:
        return []
    return [
        token.strip()
        for token in raw_text.split(",")
        if token.strip() and token.strip().lower() not in {"none", "n/a"}
    ]


class ExpertCourseRecommender:
    """
    Hybrid Content-Based Course Recommender Engine powered by TF-IDF + Cosine Similarity
    combined with pedagogical domain heuristics.
    """

    def __init__(self, courses: List[Dict[str, Any]]) -> None:
        self.raw_courses = courses or []
        self.df = pd.DataFrame(self.raw_courses)
        self.vectorizer: TfidfVectorizer | None = None
        self.course_matrix = None
        self._fit_model()

    def _build_course_corpus(self, row: pd.Series) -> str:
        """Construct weighted document representation for TF-IDF vectorization."""
        title = str(row.get("title", ""))
        category = str(row.get("category", ""))
        skills = str(row.get("skills_taught", ""))
        career = str(row.get("career_tags", ""))
        desc = str(row.get("description", ""))
        difficulty = str(row.get("difficulty", ""))
        # Repeat high-signal fields (skills, category, career_tags) to boost semantic weight
        return (
            f"{title} {title} "
            f"{category} {category} "
            f"{skills} {skills} {skills} "
            f"{career} {career} "
            f"{difficulty} {desc}"
        )

    def _fit_model(self) -> None:
        """Fit TF-IDF vectorizer on the course catalog safely."""
        if self.df.empty:
            return
        corpus = self.df.apply(self._build_course_corpus, axis=1).tolist()
        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=3500,
            sublinear_tf=True,
        )
        self.course_matrix = self.vectorizer.fit_transform(corpus)

    def _build_student_query(self, student: Dict[str, Any]) -> str:
        """Synthesize student profile attributes into a weighted semantic query document."""
        field = str(student.get("academic_field", ""))
        skills = str(student.get("programming_skills", ""))
        goal = str(student.get("career_goal", ""))
        level = str(student.get("skill_level", ""))
        style = str(student.get("learning_style", ""))

        # Include target competencies associated with the student's career goal
        goal_competencies = " ".join(CAREER_COMPETENCY_MAP.get(goal, []))

        return (
            f"{goal} {goal} {goal} "
            f"{skills} {skills} "
            f"{goal_competencies} "
            f"{field} {field} "
            f"{level} {style}"
        ).strip()

    def recommend(
        self,
        student: Dict[str, Any],
        top_n: int = 10,
        category_filter: str = "All Categories",
        difficulty_filter: str = "All Levels",
    ) -> List[Dict[str, Any]]:
        """
        Rank courses for the given student profile using TF-IDF + Cosine Similarity
        blended with pedagogical alignment signals, plus explainable reasons.
        """
        if self.df.empty:
            return []

        working_df = self.df.copy()

        # Apply optional UI filters before or during scoring
        if category_filter and category_filter != "All Categories":
            working_df = working_df[working_df["category"] == category_filter]
        if difficulty_filter and difficulty_filter != "All Levels":
            working_df = working_df[working_df["difficulty"] == difficulty_filter]

        if working_df.empty:
            return []

        student_query = self._build_student_query(student)
        student_level_num = DIFFICULTY_ORDER.get(str(student.get("skill_level", "Beginner")), 1)
        student_skills = _normalize_skill_tokens(str(student.get("programming_skills", "")))
        student_goal = str(student.get("career_goal", "")).strip()
        student_lang = str(student.get("preferred_language", "English")).strip()
        student_style = str(student.get("learning_style", "")).strip()
        weekly_hours = max(1, int(student.get("weekly_hours", 10)))

        # Compute TF-IDF Cosine Similarity
        use_fallback = False
        try:
            if self.vectorizer is None or self.course_matrix is None or not student_query:
                use_fallback = True
            else:
                query_vec = self.vectorizer.transform([student_query])
                if query_vec.nnz == 0:
                    use_fallback = True
                else:
                    subset_indices = working_df.index.tolist()
                    subset_matrix = self.course_matrix[subset_indices]
                    cos_scores = cosine_similarity(query_vec, subset_matrix).flatten()
        except Exception:
            use_fallback = True

        if use_fallback:
            cos_scores = np.full(len(working_df), 0.35, dtype=float)

        # Normalize cosine similarity smoothly into [0.25, 1.0] range for realistic percentage spread
        max_cos = float(np.max(cos_scores)) if len(cos_scores) > 0 else 0.0
        if max_cos > 0:
            norm_cos = 0.25 + 0.75 * (cos_scores / max_cos)
        else:
            norm_cos = np.full(len(working_df), 0.45, dtype=float)

        recommendations: List[Dict[str, Any]] = []

        for idx, (_, row) in enumerate(working_df.iterrows()):
            reasons: List[str] = []
            base_sim = float(norm_cos[idx])

            # 1. Content-Based TF-IDF Similarity (50% weight)
            score = 0.50 * base_sim
            if base_sim >= 0.72:
                reasons.append(
                    f"Strong semantic alignment ({int(round(base_sim * 100))}%) with your profile & {student_goal} track"
                )

            # 2. Career Goal & Skill Growth Alignment (22% weight)
            career_tags = str(row.get("career_tags", ""))
            taught_tokens = _normalize_skill_tokens(str(row.get("skills_taught", "")))
            new_skills = taught_tokens - student_skills
            overlapping_skills = taught_tokens & student_skills

            if student_goal and student_goal.lower() in career_tags.lower():
                score += 0.16
                reasons.append(f"Directly prepares you for a {student_goal} role")

            if new_skills:
                growth_bonus = min(0.06, 0.02 * len(new_skills))
                score += growth_bonus
                sample_new = ", ".join(
                    [s for s in _extract_display_skills(str(row.get("skills_taught", ""))) if s.lower() in new_skills][:3]
                )
                if sample_new:
                    reasons.append(f"Builds high-value missing skills: {sample_new}")
            elif overlapping_skills:
                score += 0.03
                reasons.append("Reinforces and deepens your existing technical stack")

            # 3. Difficulty Progression Fit (13% weight)
            course_diff = str(row.get("difficulty", "Beginner"))
            course_level_num = DIFFICULTY_ORDER.get(course_diff, 1)
            level_delta = course_level_num - student_level_num

            if level_delta == 0:
                score += 0.13
                reasons.append(f"Matches your current {course_diff} proficiency level")
            elif level_delta == 1:
                score += 0.11
                reasons.append(f"Ideal next-step progression from {student.get('skill_level')} to {course_diff}")
            elif level_delta == -1:
                score += 0.06
            else:
                score += 0.02

            # 4. Preferred Language & Learning Style Fit (10% weight)
            course_lang = str(row.get("language", "English"))
            if student_lang == "Both (English & Arabic)" or course_lang.lower() == student_lang.lower():
                score += 0.06
                if course_lang.lower() == student_lang.lower():
                    reasons.append(f"Available in your preferred language ({course_lang})")
            else:
                score -= 0.05

            course_style = str(row.get("learning_style", ""))
            if student_style and student_style.lower() in course_style.lower():
                score += 0.04
                reasons.append(f"Suits your {student_style} learning style")

            # 5. Study Pace & Duration Feasibility (5% weight)
            duration_hours = max(1, int(row.get("duration_hours", 20)))
            est_weeks = round(duration_hours / weekly_hours, 1)
            if est_weeks <= 4.0:
                score += 0.05
                reasons.append(f"Completable in ~{est_weeks} weeks at {weekly_hours} hrs/week")
            elif est_weeks <= 8.0:
                score += 0.03
            else:
                score += 0.01

            if use_fallback:
                reasons.insert(0, "Recommended via curriculum baseline matching (fallback mode)")

            if not reasons:
                reasons.append(f"Core foundational module in {row.get('category', 'Technology')}")

            match_pct = round(float(np.clip(score * 100.0, 42.0, 99.4)), 1)

            item = row.to_dict()
            item["match_score"] = match_pct
            item["est_weeks"] = est_weeks
            item["explanation"] = " • ".join(reasons[:3])
            recommendations.append(item)

        recommendations.sort(key=lambda x: (x["match_score"], -x["duration_hours"]), reverse=True)
        return recommendations[:top_n]

    def analyze_skill_gap(self, student: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compare student's current skills against target career requirements,
        identifying existing skills, missing skills, readiness score, and targeted courses.
        """
        career_goal = str(student.get("career_goal", "Machine Learning Engineer"))
        target_skills = CAREER_COMPETENCY_MAP.get(
            career_goal,
            CAREER_COMPETENCY_MAP["Machine Learning Engineer"],
        )

        student_skills_raw = _extract_display_skills(str(student.get("programming_skills", "")))
        student_skills_lower = {s.lower() for s in student_skills_raw}

        existing_skills: List[str] = []
        missing_skills: List[str] = []

        for req_skill in target_skills:
            req_low = req_skill.lower()
            # Match exact or substring containment (e.g., "python" matches "python 3")
            if any(req_low == s or req_low in s or s in req_low for s in student_skills_lower):
                existing_skills.append(req_skill)
            else:
                missing_skills.append(req_skill)

        # Include any additional skills the student possesses beyond the core checklist
        extra_skills = [
            s
            for s in student_skills_raw
            if not any(s.lower() == t.lower() or s.lower() in t.lower() for t in target_skills)
        ]

        readiness_pct = (
            round((len(existing_skills) / len(target_skills)) * 100.0, 1)
            if target_skills
            else 0.0
        )

        # Find best courses specifically teaching the missing skills
        suggested_courses: List[Dict[str, Any]] = []
        if not self.df.empty and missing_skills:
            missing_lower = {m.lower() for m in missing_skills}
            scored_candidates: List[Tuple[int, Dict[str, Any]]] = []

            for _, row in self.df.iterrows():
                taught_list = _extract_display_skills(str(row.get("skills_taught", "")))
                covered = [
                    sk
                    for sk in taught_list
                    if any(m == sk.lower() or m in sk.lower() or sk.lower() in m for m in missing_lower)
                ]
                if covered:
                    course_dict = row.to_dict()
                    course_dict["skills_covered"] = covered
                    scored_candidates.append((len(covered), course_dict))

            scored_candidates.sort(
                key=lambda pair: (
                    pair[0],
                    -DIFFICULTY_ORDER.get(str(pair[1].get("difficulty", "Beginner")), 1),
                ),
                reverse=True,
            )
            suggested_courses = [item[1] for item in scored_candidates[:6]]

        return {
            "career_goal": career_goal,
            "target_skills": target_skills,
            "existing_skills": existing_skills,
            "extra_skills": extra_skills,
            "missing_skills": missing_skills,
            "readiness_pct": readiness_pct,
            "suggested_courses": suggested_courses,
        }

    def generate_learning_path(self, student: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Organize personalized recommended courses into a structured 4-stage roadmap:
        Beginner -> Intermediate -> Advanced -> Expert.
        """
        stages: Dict[str, List[Dict[str, Any]]] = {
            "Beginner": [],
            "Intermediate": [],
            "Advanced": [],
            "Expert": [],
        }

        all_ranked = self.recommend(student, top_n=len(self.df) if not self.df.empty else 50)
        weekly_hours = max(1, int(student.get("weekly_hours", 10)))

        for stage_name in stages:
            stage_courses = [c for c in all_ranked if c.get("difficulty") == stage_name][:3]
            for step_idx, course in enumerate(stage_courses, start=1):
                enriched = dict(course)
                enriched["step_number"] = step_idx
                enriched["est_weeks"] = round(max(1, int(course.get("duration_hours", 20))) / weekly_hours, 1)
                stages[stage_name].append(enriched)

        return stages

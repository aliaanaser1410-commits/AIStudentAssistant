"""
app.py
Advanced Expert Course Recommender System — AI-Powered Personalized Learning Assistant.
Single-File Complete Edition:
- Built-in SQLite Database Management (auto-creates DB, 5 tables, and 54 sample courses)
- Machine Learning Recommendation Engine (TF-IDF Vectorization + Cosine Similarity)
- Explainable AI Recommendations, Skill-Gap Analysis, and 4-Stage Learning Path Generator
- High-Contrast Dark / Light Theme + Arabic RTL Support + All 8 Application Pages
"""

from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ==============================================================================
# 1. CONSTANTS & CONFIGURATION
# ==============================================================================

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "course_recommender.db"

CATEGORIES: List[str] = [
    "Python Programming",
    "Advanced Python",
    "Data Science",
    "Machine Learning",
    "Deep Learning",
    "Artificial Intelligence",
    "Computer Vision",
    "Natural Language Processing",
    "Web Development",
    "Data Analysis",
    "SQL and Databases",
    "Software Engineering",
    "Cybersecurity",
]

DIFFICULTY_LEVELS: List[str] = [
    "Beginner",
    "Intermediate",
    "Advanced",
    "Expert",
]

DIFFICULTY_ORDER: Dict[str, int] = {
    "Beginner": 1,
    "Intermediate": 2,
    "Advanced": 3,
    "Expert": 4,
}

CAREER_GOAL_SKILLS: Dict[str, List[str]] = {
    "Data Scientist": [
        "Python",
        "Pandas",
        "NumPy",
        "Statistics",
        "Scikit-Learn",
        "Feature Engineering",
        "Data Visualization",
        "SQL",
    ],
    "Machine Learning Engineer": [
        "Python",
        "Scikit-Learn",
        "Ensemble Methods",
        "Feature Engineering",
        "Model Evaluation",
        "Model Deployment",
        "Git",
    ],
    "Deep Learning / AI Researcher": [
        "Python",
        "NumPy",
        "Neural Networks",
        "Backpropagation",
        "Deep Neural Networks",
        "Transformers",
        "Reinforcement Learning",
    ],
    "Computer Vision Engineer": [
        "Python",
        "NumPy",
        "OpenCV",
        "Image Processing",
        "CNNs",
        "Object Detection",
        "Image Segmentation",
        "Vision Transformers",
    ],
    "NLP / LLM Engineer": [
        "Python",
        "Tokenization",
        "TF-IDF",
        "Cosine Similarity",
        "Word Embeddings",
        "Transformers",
        "RAG Pipelines",
    ],
    "Full-Stack / Backend Software Engineer": [
        "Python",
        "Git",
        "REST APIs",
        "SQL",
        "OOP",
        "Design Patterns",
        "CI/CD",
        "Testing",
    ],
    "Data Analyst & BI Specialist": [
        "Python",
        "Pandas",
        "SQL",
        "Data Cleaning",
        "Data Visualization",
        "Time-Series Forecasting",
        "A/B Testing",
    ],
    "Cybersecurity Specialist": [
        "Threat Modeling",
        "Network Security",
        "Secure Coding",
        "OWASP Top 10",
        "Cryptography",
        "Incident Response",
    ],
}

GOAL_TO_CATEGORIES: Dict[str, List[str]] = {
    "Data Scientist": ["Data Science", "Machine Learning", "Data Analysis", "SQL and Databases"],
    "Machine Learning Engineer": ["Machine Learning", "Data Science", "Advanced Python", "Software Engineering"],
    "Deep Learning / AI Researcher": ["Deep Learning", "Artificial Intelligence", "Machine Learning"],
    "Computer Vision Engineer": ["Computer Vision", "Deep Learning", "Python Programming"],
    "NLP / LLM Engineer": ["Natural Language Processing", "Deep Learning", "Artificial Intelligence"],
    "Full-Stack / Backend Software Engineer": ["Web Development", "Software Engineering", "SQL and Databases", "Advanced Python"],
    "Data Analyst & BI Specialist": ["Data Analysis", "SQL and Databases", "Data Science", "Python Programming"],
    "Cybersecurity Specialist": ["Cybersecurity", "Software Engineering", "Web Development"],
}

ACADEMIC_FIELDS = [
    "Computer Science",
    "Artificial Intelligence & Data Science",
    "Software Engineering",
    "Information Systems",
    "Information Technology",
    "Electrical / Computer Engineering",
    "Mathematics & Statistics",
    "Cybersecurity Engineering",
    "Other STEM / Business",
]

SKILL_LEVELS = ["Beginner", "Intermediate", "Advanced", "Expert"]

LEARNING_STYLES = [
    "Hands-on Projects",
    "Structured Theory & Concepts",
    "Visual & Interactive Diagrams",
    "Code-Along & Practical Labs",
    "Research & Case Studies",
]

CAREER_GOALS = list(CAREER_GOAL_SKILLS.keys())

LANGUAGES = ["English", "Bilingual (EN/AR)", "Arabic"]

NAV_PAGES = [
    "Home Dashboard",
    "Student Profile",
    "AI Course Recommendation",
    "Learning Path Generator",
    "Skill Gap Analysis",
    "Analytics Dashboard",
    "Favorites",
    "Learning History",
]


# ==============================================================================
# 2. DATABASE LAYER (BUILT-IN SQLITE3)
# ==============================================================================

def get_connection(db_path: Path | str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Create a SQLite connection with Row factory and safe timeout."""
    conn = sqlite3.connect(str(db_path), timeout=15.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def _build_sample_courses() -> List[Dict[str, Any]]:
    """Return 54 structured courses spanning all 13 technical fields."""
    return [
        # --- Python Programming (4) ---
        {
            "title": "Python Foundations for Problem Solving",
            "category": "Python Programming",
            "difficulty": "Beginner",
            "description": "Master variables, control flow, functions, data structures, file I/O, and clean coding habits through practical exercises.",
            "required_skills": "Basic computer literacy, Logical thinking",
            "recommended_skills": "Python, Problem Solving, Data Structures, Debugging",
            "prerequisites": "None",
            "duration_hours": 24,
            "language": "English",
            "resource_url": "https://docs.python.org/3/tutorial/",
        },
        {
            "title": "Python Data Structures and Algorithms Essentials",
            "category": "Python Programming",
            "difficulty": "Intermediate",
            "description": "Implement lists, dictionaries, sets, stacks, queues, trees, recursion, sorting, and searching with complexity analysis.",
            "required_skills": "Python, Functions, Basic Math",
            "recommended_skills": "Algorithms, Data Structures, Time Complexity, Python",
            "prerequisites": "Python Foundations for Problem Solving",
            "duration_hours": 32,
            "language": "English",
            "resource_url": "https://realpython.com/python-data-structures/",
        },
        {
            "title": "Applied Python Scripting and Automation",
            "category": "Python Programming",
            "difficulty": "Beginner",
            "description": "Automate repetitive tasks, parse CSV/JSON/APIs, organize filesystems, and build reliable command-line utilities in Python.",
            "required_skills": "Python, Basic CLI",
            "recommended_skills": "Automation, JSON, REST APIs, Python Scripting",
            "prerequisites": "Python Foundations for Problem Solving",
            "duration_hours": 20,
            "language": "English",
            "resource_url": "https://automatetheboringstuff.com/",
        },
        {
            "title": "Test-Driven Python and Clean Code Practices",
            "category": "Python Programming",
            "difficulty": "Intermediate",
            "description": "Write maintainable Python modules using pytest, type hints, docstrings, logging, and modular refactoring workflows.",
            "required_skills": "Python, Functions",
            "recommended_skills": "pytest, Type Hints, Clean Code, Unit Testing",
            "prerequisites": "Python Data Structures and Algorithms Essentials",
            "duration_hours": 22,
            "language": "English",
            "resource_url": "https://docs.pytest.org/",
        },
        # --- Advanced Python (4) ---
        {
            "title": "Object-Oriented Design and Decorators in Python",
            "category": "Advanced Python",
            "difficulty": "Intermediate",
            "description": "Deep dive into dunder methods, inheritance, composition, properties, context managers, generators, and custom decorators.",
            "required_skills": "Python, Functions, Data Structures",
            "recommended_skills": "OOP, Decorators, Context Managers, Generators",
            "prerequisites": "Python Data Structures and Algorithms Essentials",
            "duration_hours": 26,
            "language": "English",
            "resource_url": "https://realpython.com/python3-object-oriented-programming/",
        },
        {
            "title": "Concurrency, AsyncIO, and Parallelism in Python",
            "category": "Advanced Python",
            "difficulty": "Advanced",
            "description": "Build responsive I/O-bound and CPU-bound applications using asyncio, event loops, threads, and multiprocessing.",
            "required_skills": "Python, OOP, Functions",
            "recommended_skills": "AsyncIO, Multiprocessing, Concurrency, Performance Tuning",
            "prerequisites": "Object-Oriented Design and Decorators in Python",
            "duration_hours": 28,
            "language": "English",
            "resource_url": "https://docs.python.org/3/library/asyncio.html",
        },
        {
            "title": "Metaprogramming, Descriptors, and Memory Internals",
            "category": "Advanced Python",
            "difficulty": "Expert",
            "description": "Inspect bytecode, write metaclasses and descriptors, profile memory allocation, and optimize hot paths in CPython.",
            "required_skills": "Advanced Python, OOP, Profiling",
            "recommended_skills": "Metaclasses, Descriptors, Memory Profiling, CPython Internals",
            "prerequisites": "Concurrency, AsyncIO, and Parallelism in Python",
            "duration_hours": 30,
            "language": "English",
            "resource_url": "https://docs.python.org/3/reference/datamodel.html",
        },
        {
            "title": "Python Packaging, Typing, and Library Architecture",
            "category": "Advanced Python",
            "difficulty": "Advanced",
            "description": "Design extensible Python packages with pyproject.toml, static typing, protocols, generics, and automated quality checks.",
            "required_skills": "Python, OOP, Git",
            "recommended_skills": "Packaging, Static Typing, Design Patterns, API Design",
            "prerequisites": "Object-Oriented Design and Decorators in Python",
            "duration_hours": 24,
            "language": "Bilingual (EN/AR)",
            "resource_url": "https://packaging.python.org/",
        },
        # --- Data Science (4) ---
        {
            "title": "Introduction to Data Science with Python",
            "category": "Data Science",
            "difficulty": "Beginner",
            "description": "Learn the end-to-end data science workflow from data collection and cleaning to exploratory analysis and visualization.",
            "required_skills": "Python, Basic Statistics",
            "recommended_skills": "Pandas, NumPy, Data Cleaning, Exploratory Data Analysis",
            "prerequisites": "Python Foundations for Problem Solving",
            "duration_hours": 28,
            "language": "English",
            "resource_url": "https://www.kaggle.com/learn/pandas",
        },
        {
            "title": "Applied Statistics and Probability for Data Scientists",
            "category": "Data Science",
            "difficulty": "Intermediate",
            "description": "Master distributions, hypothesis testing, confidence intervals, Bayesian reasoning, and A/B testing for data-driven decisions.",
            "required_skills": "Python, NumPy, Basic Algebra",
            "recommended_skills": "Statistics, Probability, Hypothesis Testing, A/B Testing",
            "prerequisites": "Introduction to Data Science with Python",
            "duration_hours": 30,
            "language": "English",
            "resource_url": "https://www.khanacademy.org/math/statistics-probability",
        },
        {
            "title": "Feature Engineering and Experimental Data Workflows",
            "category": "Data Science",
            "difficulty": "Advanced",
            "description": "Engineer high-signal features, handle leakage and imbalanced datasets, and build reproducible cross-validation pipelines.",
            "required_skills": "Python, Pandas, NumPy, Statistics",
            "recommended_skills": "Feature Engineering, Cross-Validation, Imbalanced Data, Pipelines",
            "prerequisites": "Applied Statistics and Probability for Data Scientists",
            "duration_hours": 32,
            "language": "English",
            "resource_url": "https://scikit-learn.org/stable/modules/preprocessing.html",
        },
        {
            "title": "End-to-End Data Science Capstone and MLOps Readiness",
            "category": "Data Science",
            "difficulty": "Expert",
            "description": "Structure multi-stage analytical projects, track experiments, validate model drift, and present executive-ready findings.",
            "required_skills": "Pandas, NumPy, Machine Learning, Statistics",
            "recommended_skills": "Experiment Tracking, Model Evaluation, Data Storytelling, Drift Detection",
            "prerequisites": "Feature Engineering and Experimental Data Workflows",
            "duration_hours": 36,
            "language": "English",
            "resource_url": "https://scikit-learn.org/stable/modules/model_evaluation.html",
        },
        # --- Machine Learning (5) ---
        {
            "title": "Machine Learning Fundamentals with Scikit-Learn",
            "category": "Machine Learning",
            "difficulty": "Beginner",
            "description": "Understand supervised vs. unsupervised learning, linear/logistic regression, decision trees, and train/test evaluation.",
            "required_skills": "Python, NumPy, Pandas",
            "recommended_skills": "Scikit-Learn, Regression, Classification, Model Evaluation",
            "prerequisites": "Introduction to Data Science with Python",
            "duration_hours": 30,
            "language": "English",
            "resource_url": "https://scikit-learn.org/stable/getting_started.html",
        },
        {
            "title": "Supervised Learning, Ensembles, and Hyperparameter Tuning",
            "category": "Machine Learning",
            "difficulty": "Intermediate",
            "description": "Build random forests, gradient boosted trees, and SVMs, and optimize models with grid/random search and ROC-AUC metrics.",
            "required_skills": "Python, Scikit-Learn, Pandas, Statistics",
            "recommended_skills": "Ensemble Methods, Gradient Boosting, Hyperparameter Tuning, Precision-Recall",
            "prerequisites": "Machine Learning Fundamentals with Scikit-Learn",
            "duration_hours": 34,
            "language": "English",
            "resource_url": "https://scikit-learn.org/stable/modules/ensemble.html",
        },
        {
            "title": "Unsupervised Learning, Clustering, and Dimensionality Reduction",
            "category": "Machine Learning",
            "difficulty": "Intermediate",
            "description": "Discover latent structures using K-Means, DBSCAN, hierarchical clustering, PCA, and manifold projection techniques.",
            "required_skills": "Python, NumPy, Scikit-Learn",
            "recommended_skills": "Clustering, PCA, Dimensionality Reduction, Anomaly Detection",
            "prerequisites": "Machine Learning Fundamentals with Scikit-Learn",
            "duration_hours": 26,
            "language": "Bilingual (EN/AR)",
            "resource_url": "https://scikit-learn.org/stable/modules/clustering.html",
        },
        {
            "title": "Content-Based and Hybrid Recommender Systems",
            "category": "Machine Learning",
            "difficulty": "Advanced",
            "description": "Design recommendation engines using TF-IDF vectorization, cosine similarity, matrix factorization, ranking, and cold-start fallbacks.",
            "required_skills": "Python, NumPy, Pandas, Scikit-Learn",
            "recommended_skills": "TF-IDF, Cosine Similarity, Recommender Systems, Ranking Metrics",
            "prerequisites": "Supervised Learning, Ensembles, and Hyperparameter Tuning",
            "duration_hours": 32,
            "language": "English",
            "resource_url": "https://scikit-learn.org/stable/modules/feature_extraction.html",
        },
        {
            "title": "Production Machine Learning Engineering and Scaling",
            "category": "Machine Learning",
            "difficulty": "Expert",
            "description": "Serialize pipelines cleanly, design low-latency inference workflows, audit bias/fairness, and maintain reliable ML services.",
            "required_skills": "Machine Learning, Python, Git, SQL",
            "recommended_skills": "Model Deployment, ML Pipelines, Fairness Auditing, Latency Optimization",
            "prerequisites": "Content-Based and Hybrid Recommender Systems",
            "duration_hours": 38,
            "language": "English",
            "resource_url": "https://scikit-learn.org/stable/model_persistence.html",
        },
        # --- Deep Learning (4) ---
        {
            "title": "Neural Networks and Backpropagation Foundations",
            "category": "Deep Learning",
            "difficulty": "Intermediate",
            "description": "Learn perceptrons, activation functions, gradient descent, loss functions, regularization, and forward/backward passes.",
            "required_skills": "Python, NumPy, Linear Algebra, Machine Learning",
            "recommended_skills": "Neural Networks, Backpropagation, Gradient Descent, Regularization",
            "prerequisites": "Machine Learning Fundamentals with Scikit-Learn",
            "duration_hours": 30,
            "language": "English",
            "resource_url": "https://www.deeplearning.ai/",
        },
        {
            "title": "Modern Deep Learning Architectures and Optimization",
            "category": "Deep Learning",
            "difficulty": "Advanced",
            "description": "Work with batch/layer normalization, Adam/learning-rate schedules, residual blocks, embeddings, and training diagnostics.",
            "required_skills": "Python, NumPy, Neural Networks",
            "recommended_skills": "Deep Neural Networks, Optimizers, Residual Connections, Embeddings",
            "prerequisites": "Neural Networks and Backpropagation Foundations",
            "duration_hours": 34,
            "language": "English",
            "resource_url": "https://d2l.ai/",
        },
        {
            "title": "Sequence Models, RNNs, LSTMs, and Attention",
            "category": "Deep Learning",
            "difficulty": "Advanced",
            "description": "Model sequential and time-series data using recurrent networks, gated architectures, sequence-to-sequence models, and attention.",
            "required_skills": "Python, Neural Networks, NumPy",
            "recommended_skills": "L
    

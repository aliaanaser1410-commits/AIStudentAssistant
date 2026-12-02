"""
nour.py
Advanced Expert Course Recommender System — AI-Powered Personalized Learning Assistant.

Complete, self-contained Streamlit application featuring:
- Built-in sqlite3 database initialization & 54-course dataset across 13 categories
- TF-IDF Vectorization + Cosine Similarity content-based recommendation engine
- Skill-gap analysis, 4-stage learning path generator, favorites & learning history
- High-contrast Dark/Light themes with automatic Arabic RTL support
"""

import re
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np
import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---------------------------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Expert Course Recommender | AI Learning Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

DB_PATH = Path(__file__).parent / "expert_courses_nour.db"

DIFFICULTY_ORDER: Dict[str, int] = {
    "Beginner": 1,
    "Intermediate": 2,
    "Advanced": 3,
    "Expert": 4,
}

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


# ---------------------------------------------------------------------------
# Database Layer (SQLite3 Standard Library)
# ---------------------------------------------------------------------------
def get_connection() -> sqlite3.Connection:
    """Create a SQLite database connection with Row factory enabled."""
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def get_sample_courses_catalog() -> List[Dict[str, Any]]:
    """Return 54 realistic technical courses across 13 categories."""
    return [
        # --- Python Programming (4) ---
        {
            "title": "Python for Everybody: Complete Foundations",
            "category": "Python Programming",
            "difficulty": "Beginner",
            "description": "Learn Python syntax, variables, control flow, functions, file handling, and core data structures from scratch.",
            "required_skills": "Basic Computer Literacy",
            "recommended_skills": "Python, Data Structures, File I/O, Problem Solving",
            "duration_hours": 24,
            "language": "English",
            "learning_style": "Video & Interactive Labs",
            "career_tags": "Software Engineer, Data Analyst, AI Engineer, Full-Stack Developer",
            "url": "https://www.py4e.com/",
        },
        {
            "title": "CS50's Introduction to Programming with Python",
            "category": "Python Programming",
            "difficulty": "Beginner",
            "description": "Comprehensive curriculum covering exceptions, libraries, unit testing, regular expressions, and object-oriented programming in Python.",
            "required_skills": "None",
            "recommended_skills": "Python, Regular Expressions, Unit Testing, OOP, Debugging",
            "duration_hours": 32,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Software Engineer, Machine Learning Engineer, AI Engineer",
            "url": "https://cs50.harvard.edu/python/",
        },
        {
            "title": "أساسيات البرمجة بلغة بايثون للمبتدئين (Python Fundamentals in Arabic)",
            "category": "Python Programming",
            "difficulty": "Beginner",
            "description": "دورة شاملة لتعلم أساسيات لغة بايثون، المتغيرات، الحلقات التكرارية، الدوال، وهياكل البيانات باللغة العربية مع تطبيقات عملية.",
            "required_skills": "مهارات الحاسوب الأساسية",
            "recommended_skills": "Python, Algorithms, Problem Solving, Data Structures",
            "duration_hours": 20,
            "language": "Arabic",
            "learning_style": "Video & Interactive Labs",
            "career_tags": "Software Engineer, Data Analyst, AI Engineer",
            "url": "https://academy.hsoub.com/",
        },
        {
            "title": "Object-Oriented Design and Clean Code in Python",
            "category": "Python Programming",
            "difficulty": "Intermediate",
            "description": "Master SOLID principles, inheritance, composition, design patterns, and maintainable Python architecture.",
            "required_skills": "Python, Basic Functions",
            "recommended_skills": "Python, OOP, Design Patterns, SOLID Principles, Refactoring",
            "duration_hours": 18,
            "language": "English",
            "learning_style": "Reading & Documentation",
            "career_tags": "Software Engineer, Full-Stack Developer, AI Engineer",
            "url": "https://realpython.com/",
        },
        # --- Advanced Python (4) ---
        {
            "title": "Advanced Python: Concurrency, AsyncIO & Metaprogramming",
            "category": "Advanced Python",
            "difficulty": "Advanced",
            "description": "Deep dive into generators, decorators, context managers, multiprocessing, multithreading, and asynchronous I/O.",
            "required_skills": "Python, OOP, Data Structures",
            "recommended_skills": "Python, AsyncIO, Multithreading, Decorators, Memory Management",
            "duration_hours": 28,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Software Engineer, Full-Stack Developer, Data Engineer",
            "url": "https://docs.python.org/3/library/asyncio.html",
        },
        {
            "title": "High-Performance Python & Profiling Optimization",
            "category": "Advanced Python",
            "difficulty": "Expert",
            "description": "Optimize CPU-bound and memory-intensive Python code using profiling, vectorization, Numba, and low-level memory techniques.",
            "required_skills": "Python, NumPy, Algorithms",
            "recommended_skills": "Python, NumPy, Vectorization, Memory Optimization, Performance Profiling",
            "duration_hours": 25,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Machine Learning Engineer, Data Scientist, Software Engineer",
            "url": "https://www.oreilly.com/",
        },
        {
            "title": "Python Packaging, Testing & CI/CD Automation",
            "category": "Advanced Python",
            "difficulty": "Intermediate",
            "description": "Build production-grade Python packages with automated testing, type checking, linting, and continuous integration workflows.",
            "required_skills": "Python, Git",
            "recommended_skills": "Python, Unit Testing, CI/CD, Git, Software Engineering",
            "duration_hours": 16,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Software Engineer, Machine Learning Engineer, Data Engineer",
            "url": "https://packaging.python.org/",
        },
        {
            "title": "Functional Programming & Design Architectures in Python",
            "category": "Advanced Python",
            "difficulty": "Advanced",
            "description": "Apply immutability, iterators, higher-order functions, clean error handling, and modular system design in modern Python.",
            "required_skills": "Python, OOP",
            "recommended_skills": "Python, Design Patterns, Clean Architecture, Data Pipelines",
            "duration_hours": 20,
            "language": "English",
            "learning_style": "Reading & Documentation",
            "career_tags": "Software Engineer, Data Engineer, Full-Stack Developer",
            "url": "https://docs.python.org/3/howto/functional.html",
        },
        # --- Data Science (4) ---
        {
            "title": "Applied Data Science with Python Specialization",
            "category": "Data Science",
            "difficulty": "Intermediate",
            "description": "End-to-end data science workflow covering data wrangling, statistical inference, visualization, and predictive modeling.",
            "required_skills": "Python, Basic Statistics",
            "recommended_skills": "Python, Pandas, NumPy, Data Visualization, Statistics, Data Cleaning",
            "duration_hours": 40,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Data Scientist, Data Analyst, Machine Learning Engineer",
            "url": "https://www.coursera.org/",
        },
        {
            "title": "Statistical Thinking & Probability for Data Science",
            "category": "Data Science",
            "difficulty": "Intermediate",
            "description": "Master hypothesis testing, probability distributions, confidence intervals, A/B testing, and statistical modeling.",
            "required_skills": "Algebra, Basic Python",
            "recommended_skills": "Statistics, Hypothesis Testing, A/B Testing, Python",
            "duration_hours": 26,
            "language": "English",
            "learning_style": "Video & Interactive Labs",
            "career_tags": "Data Scientist, Data Analyst, Machine Learning Engineer",
            "url": "https://www.khanacademy.org/math/statistics-probability",
        },
        {
            "title": "مقدمة في علم البيانات وتحليلها (Introduction to Data Science in Arabic)",
            "category": "Data Science",
            "difficulty": "Beginner",
            "description": "تعرف على مفاهيم علم البيانات، تنظيف البيانات، التحليل الاستكشافي، وبناء النماذج التنبؤية باستخدام بايثون.",
            "required_skills": "Python",
            "recommended_skills": "Pandas, NumPy, Data Cleaning, Exploratory Data Analysis",
            "duration_hours": 22,
            "language": "Arabic",
            "learning_style": "Video & Interactive Labs",
            "career_tags": "Data Scientist, Data Analyst",
            "url": "https://www.edraak.org/",
        },
        {
            "title": "End-to-End Capstone: Real-World Data Science Pipelines",
            "category": "Data Science",
            "difficulty": "Expert",
            "description": "Design reproducible data pipelines, feature engineering workflows, experiment tracking, and analytical reporting.",
            "required_skills": "Python, Pandas, Machine Learning, SQL",
            "recommended_skills": "Data Pipelines, Feature Engineering, Machine Learning, Data Visualization",
            "duration_hours": 36,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Data Scientist, AI Engineer, Data Engineer",
            "url": "https://www.kaggle.com/learn",
        },
        # --- Machine Learning (5) ---
        {
            "title": "Machine Learning Specialization: Supervised & Unsupervised",
            "category": "Machine Learning",
            "difficulty": "Beginner",
            "description": "Foundational ML algorithms including linear/logistic regression, decision trees, clustering, and evaluation metrics.",
            "required_skills": "Python, Basic Math",
            "recommended_skills": "Machine Learning, Scikit-Learn, Statistics, Python",
            "duration_hours": 38,
            "language": "English",
            "learning_style": "Video & Interactive Labs",
            "career_tags": "Machine Learning Engineer, Data Scientist, AI Engineer",
            "url": "https://www.deeplearning.ai/",
        },
        {
            "title": "Practical Machine Learning with Scikit-Learn",
            "category": "Machine Learning",
            "difficulty": "Intermediate",
            "description": "Build classification, regression, and clustering pipelines with cross-validation, preprocessing, and model tuning.",
            "required_skills": "Python, Pandas, NumPy",
            "recommended_skills": "Scikit-Learn, Machine Learning, Feature Engineering, Pandas",
            "duration_hours": 28,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Machine Learning Engineer, Data Scientist",
            "url": "https://scikit-learn.org/stable/tutorial/index.html",
        },
        {
            "title": "Feature Engineering & Gradient Boosted Trees",
            "category": "Machine Learning",
            "difficulty": "Advanced",
            "description": "Solve structured tabular problems with advanced feature engineering, gradient boosting ensembles, and model interpretation.",
            "required_skills": "Python, Scikit-Learn, Statistics",
            "recommended_skills": "Feature Engineering, Machine Learning, Scikit-Learn, Statistics",
            "duration_hours": 30,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Machine Learning Engineer, Data Scientist",
            "url": "https://www.kaggle.com/learn/feature-engineering",
        },
        {
            "title": "MLOps Engineering: Deploying & Monitoring ML Models",
            "category": "Machine Learning",
            "difficulty": "Expert",
            "description": "Containerize models with Docker, serve REST APIs with FastAPI, automate CI/CD pipelines, and monitor model performance.",
            "required_skills": "Python, Scikit-Learn, Git",
            "recommended_skills": "MLOps, Docker, FastAPI, CI/CD, Git",
            "duration_hours": 35,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Machine Learning Engineer, AI Engineer, Software Engineer",
            "url": "https://ml-ops.org/",
        },
        {
            "title": "تعلم الآلة التطبيقي (Applied Machine Learning in Arabic)",
            "category": "Machine Learning",
            "difficulty": "Intermediate",
            "description": "شرح عملي لخوارزميات تعلم الآلة الخاضعة للإشراف وغير الخاضعة للإشراف وتقييم النماذج باستخدام مكتبة Scikit-Learn.",
            "required_skills": "Python, NumPy",
            "recommended_skills": "Machine Learning, Scikit-Learn, Pandas, NumPy",
            "duration_hours": 24,
            "language": "Arabic",
            "learning_style": "Video & Interactive Labs",
            "career_tags": "Machine Learning Engineer, Data Scientist",
            "url": "https://www.rwaq.org/",
        },
        # --- Deep Learning (4) ---
        {
            "title": "Deep Learning Specialization: Neural Networks & Backpropagation",
            "category": "Deep Learning",
            "difficulty": "Intermediate",
            "description": "Understand forward/backward propagation, gradient descent optimizers, regularization, and deep neural network architectures.",
            "required_skills": "Python, NumPy",
            "recommended_skills": "Deep Learning, NumPy, Python, Statistics",
            "duration_hours": 42,
            "language": "English",
            "learning_style": "Video & Interactive Labs",
            "career_tags": "AI Engineer, Machine Learning Engineer, Computer Vision Engineer, NLP Engineer",
            "url": "https://www.deeplearning.ai/",
        },
        {
            "title": "PyTorch for Deep Learning: Tensors to Custom Models",
            "category": "Deep Learning",
            "difficulty": "Intermediate",
            "description": "Build, train, and evaluate neural networks in PyTorch using tensors, automatic differentiation, datasets, and training loops.",
            "required_skills": "Python, NumPy, Machine Learning",
            "recommended_skills": "PyTorch, Deep Learning, NumPy, Python",
            "duration_hours": 34,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "AI Engineer, Machine Learning Engineer, Computer Vision Engineer, NLP Engineer",
            "url": "https://pytorch.org/tutorials/",
        },
        {
            "title": "Neural Networks & Sequence Modeling Fundamentals",
            "category": "Deep Learning",
            "difficulty": "Intermediate",
            "description": "Design multi-layer perceptrons, convolutional layers, and sequence models for structured signals and text.",
            "required_skills": "Python, Basic Machine Learning",
            "recommended_skills": "Deep Learning, PyTorch, Python, Time Series Analysis",
            "duration_hours": 36,
            "language": "English",
            "learning_style": "Video & Interactive Labs",
            "career_tags": "AI Engineer, Machine Learning Engineer, NLP Engineer",
            "url": "https://www.tensorflow.org/tutorials",
        },
        {
            "title": "Generative AI, Autoencoders & Diffusion Architectures",
            "category": "Deep Learning",
            "difficulty": "Expert",
            "description": "Explore representation learning, autoencoders, generative modeling, and modern diffusion workflows in Python.",
            "required_skills": "PyTorch, Deep Learning, NumPy",
            "recommended_skills": "Deep Learning, PyTorch, LLMs, Computer Vision Engineer",
            "duration_hours": 40,
            "language": "English",
            "learning_style": "Reading & Documentation",
            "career_tags": "AI Engineer, Machine Learning Engineer, Computer Vision Engineer",
            "url": "https://huggingface.co/learn/diffusion-course/",
        },
        # --- Artificial Intelligence (4) ---
        {
            "title": "CS50's Introduction to Artificial Intelligence with Python",
            "category": "Artificial Intelligence",
            "difficulty": "Intermediate",
            "description": "Explore search algorithms, logical inference, probabilistic reasoning, optimization, and intelligent decision-making.",
            "required_skills": "Python, Data Structures",
            "recommended_skills": "Algorithms, Python, Machine Learning, Problem Solving",
            "duration_hours": 35,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "AI Engineer, Software Engineer, Machine Learning Engineer",
            "url": "https://cs50.harvard.edu/ai/",
        },
        {
            "title": "Large Language Models (LLMs) & Retrieval-Augmented Generation",
            "category": "Artificial Intelligence",
            "difficulty": "Advanced",
            "description": "Build Retrieval-Augmented Generation (RAG) workflows, vector search indexes, prompt engineering, and AI application APIs.",
            "required_skills": "Python, APIs",
            "recommended_skills": "LLMs, RAG, Vector Databases, Prompt Engineering, Embeddings, APIs",
            "duration_hours": 30,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "AI Engineer, NLP Engineer, Full-Stack Developer",
            "url": "https://www.deeplearning.ai/short-courses/",
        },
        {
            "title": "Autonomous Agents & Decision Intelligence Systems",
            "category": "Artificial Intelligence",
            "difficulty": "Expert",
            "description": "Architect tool-using AI agents, planning loops, evaluation benchmarks, and reliable production guardrails.",
            "required_skills": "Python, LLMs, APIs",
            "recommended_skills": "LLMs, RAG, Prompt Engineering, FastAPI, Docker",
            "duration_hours": 38,
            "language": "English",
            "learning_style": "Reading & Documentation",
            "career_tags": "AI Engineer, Software Engineer",
            "url": "https://huggingface.co/learn/",
        },
        {
            "title": "الذكاء الاصطناعي وتطبيقاته الحديثة (Modern AI & Applications in Arabic)",
            "category": "Artificial Intelligence",
            "difficulty": "Beginner",
            "description": "مقدمة شاملة في الذكاء الاصطناعي، الأنظمة الخبيرة، البحث الذكي، وتطبيقات النماذج اللغوية الكبيرة.",
            "required_skills": "Basic Programming",
            "recommended_skills": "Python, Machine Learning, LLMs, Prompt Engineering",
            "duration_hours": 18,
            "language": "Arabic",
            "learning_style": "Video & Interactive Labs",
            "career_tags": "AI Engineer, Software Engineer, Data Analyst",
            "url": "https://www.edraak.org/",
        },
        # --- Computer Vision (4) ---
        {
            "title": "Computer Vision Fundamentals with OpenCV & Python",
            "category": "Computer Vision",
            "difficulty": "Beginner",
            "description": "Master image filtering, thresholding, edge detection, contour analysis, transformations, and visual feature extraction.",
            "required_skills": "Python, NumPy",
            "recommended_skills": "OpenCV, NumPy, Python, Linear Algebra",
            "duration_hours": 22,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Computer Vision Engineer, AI Engineer",
            "url": "https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html",
        },
        {
            "title": "Convolutional Neural Networks & Object Detection",
            "category": "Computer Vision",
            "difficulty": "Advanced",
            "description": "Train convolutional neural networks for image classification, real-time object detection, and semantic image segmentation.",
            "required_skills": "Python, PyTorch, Deep Learning",
            "recommended_skills": "CNNs, Object Detection, Image Segmentation, PyTorch, Deep Learning",
            "duration_hours": 34,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Computer Vision Engineer, AI Engineer, Machine Learning Engineer",
            "url": "https://pytorch.org/vision/stable/index.html",
        },
        {
            "title": "Geometric Vision, Camera Calibration & 3D Perception",
            "category": "Computer Vision",
            "difficulty": "Expert",
            "description": "Study camera projection geometry, depth estimation, point clouds, and multi-view visual reconstruction.",
            "required_skills": "Python, Linear Algebra, OpenCV",
            "recommended_skills": "Linear Algebra, OpenCV, PyTorch, Object Detection",
            "duration_hours": 40,
            "language": "English",
            "learning_style": "Reading & Documentation",
            "career_tags": "Computer Vision Engineer, AI Engineer",
            "url": "https://www.open3d.org/docs/",
        },
        {
            "title": "Image Segmentation Pipelines for Applied Vision",
            "category": "Computer Vision",
            "difficulty": "Advanced",
            "description": "Build pixel-level segmentation workflows, data augmentation pipelines, and evaluation metrics for visual datasets.",
            "required_skills": "Python, PyTorch, CNNs",
            "recommended_skills": "Image Segmentation, CNNs, PyTorch, NumPy",
            "duration_hours": 28,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Computer Vision Engineer, Deep Learning",
            "url": "https://pytorch.org/tutorials/beginner/blitz/cifar10_tutorial.html",
        },
        # --- Natural Language Processing (4) ---
        {
            "title": "Natural Language Processing with Python & Text Vectorization",
            "category": "Natural Language Processing",
            "difficulty": "Beginner",
            "description": "Learn tokenization, normalization, TF-IDF vectorization, similarity search, and text classification in Python.",
            "required_skills": "Python",
            "recommended_skills": "NLP, Tokenization, TF-IDF, Python, Scikit-Learn",
            "duration_hours": 24,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "NLP Engineer, AI Engineer, Data Scientist",
            "url": "https://scikit-learn.org/stable/modules/feature_extraction.html#text-feature-extraction",
        },
        {
            "title": "Transformers & Hugging Face Ecosystem Mastery",
            "category": "Natural Language Processing",
            "difficulty": "Advanced",
            "description": "Fine-tune transformer architectures for classification, summarization, question answering, and semantic embeddings.",
            "required_skills": "Python, PyTorch, NLP",
            "recommended_skills": "Transformers, Hugging Face, NLP, Embeddings, PyTorch",
            "duration_hours": 32,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "NLP Engineer, AI Engineer, Machine Learning Engineer",
            "url": "https://huggingface.co/learn/nlp-course/",
        },
        {
            "title": "Arabic Natural Language Processing (Arabic NLP)",
            "category": "Natural Language Processing",
            "difficulty": "Advanced",
            "description": "Handle Arabic text preprocessing, normalization, dialect variations, and transformer-based Arabic text classification.",
            "required_skills": "Python, NLP, Deep Learning",
            "recommended_skills": "NLP, Transformers, Hugging Face, Tokenization, Embeddings",
            "duration_hours": 26,
            "language": "Arabic",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "NLP Engineer, AI Engineer",
            "url": "https://huggingface.co/aubmindlab",
        },
        {
            "title": "Information Retrieval, Semantic Search & Embeddings",
            "category": "Natural Language Processing",
            "difficulty": "Expert",
            "description": "Design lexical and dense semantic retrieval systems, vector indexing, ranking pipelines, and knowledge discovery.",
            "required_skills": "Python, NLP",
            "recommended_skills": "Information Retrieval, Embeddings, Vector Databases, TF-IDF, RAG",
            "duration_hours": 30,
            "language": "English",
            "learning_style": "Reading & Documentation",
            "career_tags": "NLP Engineer, AI Engineer, Data Scientist",
            "url": "https://www.sbert.net/",
        },
        # --- Web Development (4) ---
        {
            "title": "Modern Responsive Web Development: HTML5, CSS3 & JavaScript",
            "category": "Web Development",
            "difficulty": "Beginner",
            "description": "Build structured, responsive, and accessible web interfaces using semantic HTML5, modern CSS3 layouts, and JavaScript.",
            "required_skills": "None",
            "recommended_skills": "HTML5, CSS3, JavaScript, REST APIs",
            "duration_hours": 30,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Full-Stack Developer, Software Engineer",
            "url": "https://developer.mozilla.org/en-US/docs/Learn",
        },
        {
            "title": "Full-Stack Python Web Development with FastAPI & React",
            "category": "Web Development",
            "difficulty": "Intermediate",
            "description": "Build fast REST APIs with FastAPI, validate schemas, connect databases, and integrate interactive frontend components.",
            "required_skills": "Python, JavaScript, HTML5",
            "recommended_skills": "FastAPI, React, REST APIs, Python, SQL",
            "duration_hours": 38,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Full-Stack Developer, Software Engineer, AI Engineer",
            "url": "https://fastapi.tiangolo.com/tutorial/",
        },
        {
            "title": "Django Enterprise Web Applications & Security",
            "category": "Web Development",
            "difficulty": "Intermediate",
            "description": "Develop structured web applications using Django ORM, authentication, forms, routing, and relational databases.",
            "required_skills": "Python, HTML5, SQL",
            "recommended_skills": "Django, SQL, REST APIs, Python, Web Security",
            "duration_hours": 34,
            "language": "English",
            "learning_style": "Video & Interactive Labs",
            "career_tags": "Full-Stack Developer, Software Engineer",
            "url": "https://docs.djangoproject.com/en/stable/intro/tutorial01/",
        },
        {
            "title": "Interactive Data Apps & AI Dashboards with Streamlit",
            "category": "Web Development",
            "difficulty": "Beginner",
            "description": "Turn Python data analysis scripts and machine learning models into clean, interactive web applications.",
            "required_skills": "Python, Pandas",
            "recommended_skills": "Python, Pandas, Data Visualization, APIs",
            "duration_hours": 14,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Data Scientist, Data Analyst, Machine Learning Engineer, AI Engineer",
            "url": "https://docs.streamlit.io/",
        },
        # --- Data Analysis (4) ---
        {
            "title": "Data Analysis with Pandas, NumPy & Visualization",
            "category": "Data Analysis",
            "difficulty": "Beginner",
            "description": "Master data cleaning, missing value handling, grouping, aggregations, pivot tables, and exploratory data analysis.",
            "required_skills": "Python",
            "recommended_skills": "Pandas, NumPy, Data Cleaning, Exploratory Data Analysis, Data Visualization",
            "duration_hours": 22,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Data Analyst, Data Scientist, Data Engineer",
            "url": "https://pandas.pydata.org/docs/getting_started/intro_tutorials/",
        },
        {
            "title": "Business Intelligence & KPI Dashboard Storytelling",
            "category": "Data Analysis",
            "difficulty": "Intermediate",
            "description": "Design clear KPI metrics, trend summaries, cohort comparisons, and actionable visual analytics reports.",
            "required_skills": "Data Analysis, SQL",
            "recommended_skills": "KPI Design, Data Visualization, Exploratory Data Analysis, SQL",
            "duration_hours": 20,
            "language": "English",
            "learning_style": "Video & Interactive Labs",
            "career_tags": "Data Analyst, Data Scientist",
            "url": "https://www.storytellingwithdata.com/",
        },
        {
            "title": "Time Series Analysis & Forecasting for Operations",
            "category": "Data Analysis",
            "difficulty": "Advanced",
            "description": "Analyze seasonality, trends, rolling windows, and forecasting models for temporal datasets.",
            "required_skills": "Python, Pandas, Statistics",
            "recommended_skills": "Time Series Analysis, Pandas, Statistics, Exploratory Data Analysis",
            "duration_hours": 26,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Data Analyst, Data Scientist",
            "url": "https://pandas.pydata.org/docs/user_guide/timeseries.html",
        },
        {
            "title": "تحليل البيانات باستخدام بايثون وبانداس (Data Analysis with Python in Arabic)",
            "category": "Data Analysis",
            "difficulty": "Beginner",
            "description": "تعلم استيراد البيانات وتنظيفها وتحليلها واستخراج الرسوم البيانية التوضيحية باستخدام مكتبتي Pandas و NumPy.",
            "required_skills": "Python",
            "recommended_skills": "Pandas, NumPy, Data Cleaning, Data Visualization",
            "duration_hours": 18,
            "language": "Arabic",
            "learning_style": "Video & Interactive Labs",
            "career_tags": "Data Analyst, Data Scientist",
            "url": "https://www.edraak.org/",
        },
        # --- SQL and Databases (4) ---
        {
            "title": "SQL for Data Science & Analytics: Joins to Window Functions",
            "category": "SQL and Databases",
            "difficulty": "Beginner",
            "description": "Write SQL queries using filtering, aggregations, joins, subqueries, CTEs, and window functions for analytical reporting.",
            "required_skills": "None",
            "recommended_skills": "SQL, Exploratory Data Analysis, Data Cleaning",
            "duration_hours": 20,
            "language": "English",
            "learning_style": "Video & Interactive Labs",
            "career_tags": "Data Analyst, Data Scientist, Data Engineer, Full-Stack Developer",
            "url": "https://mode.com/sql-tutorial/",
        },
        {
            "title": "Database Design, Normalization & PostgreSQL Tuning",
            "category": "SQL and Databases",
            "difficulty": "Intermediate",
            "description": "Design normalized relational schemas, indexes, constraints, transactions, and query performance plans in PostgreSQL.",
            "required_skills": "SQL",
            "recommended_skills": "PostgreSQL, SQL, Dimensional Modeling, Data Pipelines",
            "duration_hours": 26,
            "language": "English",
            "learning_style": "Reading & Documentation",
            "career_tags": "Data Engineer, Full-Stack Developer, Software Engineer",
            "url": "https://www.postgresql.org/docs/current/tutorial.html",
        },
        {
            "title": "NoSQL Databases & Vector Storage for AI Systems",
            "category": "SQL and Databases",
            "difficulty": "Advanced",
            "description": "Work with document stores, key-value stores, and vector databases to support high-speed retrieval and AI workloads.",
            "required_skills": "SQL, Python",
            "recommended_skills": "NoSQL, Vector Databases, Embeddings, RAG, Data Pipelines",
            "duration_hours": 24,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "AI Engineer, Data Engineer, Full-Stack Developer",
            "url": "https://www.mongodb.com/docs/",
        },
        {
            "title": "Data Warehousing & Dimensional Modeling Fundamentals",
            "category": "SQL and Databases",
            "difficulty": "Advanced",
            "description": "Build analytical data warehouses using fact and dimension tables, ELT transformations, and automated data quality checks.",
            "required_skills": "SQL, Python, Git",
            "recommended_skills": "Data Warehousing, Dimensional Modeling, ELT, SQL, Data Pipelines",
            "duration_hours": 28,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Data Engineer, Data Analyst",
            "url": "https://docs.getdbt.com/docs/introduction",
        },
        # --- Software Engineering (5) ---
        {
            "title": "Data Structures & Algorithms Masterclass",
            "category": "Software Engineering",
            "difficulty": "Intermediate",
            "description": "Master arrays, linked lists, trees, graphs, hash tables, recursion, dynamic programming, and complexity analysis.",
            "required_skills": "Python",
            "recommended_skills": "Data Structures, Algorithms, Python, Problem Solving",
            "duration_hours": 45,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Software Engineer, Machine Learning Engineer, Full-Stack Developer",
            "url": "https://www.geeksforgeeks.org/data-structures/",
        },
        {
            "title": "Git, GitHub & Collaborative Engineering Workflows",
            "category": "Software Engineering",
            "difficulty": "Beginner",
            "description": "Manage source code with commits, branches, pull requests, merge conflicts, and collaborative team workflows.",
            "required_skills": "Basic Computer Literacy",
            "recommended_skills": "Git, CI/CD, Software Engineering",
            "duration_hours": 12,
            "language": "English",
            "learning_style": "Video & Interactive Labs",
            "career_tags": "Software Engineer, Full-Stack Developer, Machine Learning Engineer, Data Engineer",
            "url": "https://git-scm.com/book/en/v2",
        },
        {
            "title": "System Design & Scalable Backend Architecture",
            "category": "Software Engineering",
            "difficulty": "Expert",
            "description": "Architect scalable software systems using load balancing, caching, queues, database partitioning, and fault tolerance.",
            "required_skills": "SQL, APIs, Data Structures",
            "recommended_skills": "System Design, Design Patterns, Docker, REST APIs, Data Pipelines",
            "duration_hours": 36,
            "language": "English",
            "learning_style": "Reading & Documentation",
            "career_tags": "Software Engineer, Full-Stack Developer, Data Engineer",
            "url": "https://github.com/donnemartin/system-design-primer",
        },
        {
            "title": "Docker Containers & Reproducible Application Deployment",
            "category": "Software Engineering",
            "difficulty": "Advanced",
            "description": "Package applications and dependencies into portable Docker containers and multi-service environments.",
            "required_skills": "Git, Python",
            "recommended_skills": "Docker, CI/CD, MLOps, FastAPI",
            "duration_hours": 30,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Software Engineer, Machine Learning Engineer, AI Engineer, Full-Stack Developer",
            "url": "https://docs.docker.com/get-started/",
        },
        {
            "title": "هندسة البرمجيات وتصميم الأنظمة (Software Engineering Principles in Arabic)",
            "category": "Software Engineering",
            "difficulty": "Intermediate",
            "description": "دراسة دورة حياة تطوير البرمجيات، هندسة المتطلبات، أنماط التصميم، وضمان الجودة واختبار البرمجيات.",
            "required_skills": "Basic Programming",
            "recommended_skills": "Software Engineering, Design Patterns, Unit Testing, OOP",
            "duration_hours": 24,
            "language": "Arabic",
            "learning_style": "Reading & Documentation",
            "career_tags": "Software Engineer, Full-Stack Developer",
            "url": "https://academy.hsoub.com/",
        },
        # --- Cybersecurity (4) ---
        {
            "title": "Cybersecurity Fundamentals & Network Defense",
            "category": "Cybersecurity",
            "difficulty": "Beginner",
            "description": "Learn core security principles, networking protocols, firewalls, cryptography basics, and threat defense concepts.",
            "required_skills": "Basic Computer Literacy",
            "recommended_skills": "Cybersecurity, Network Security, Cryptography",
            "duration_hours": 25,
            "language": "English",
            "learning_style": "Video & Interactive Labs",
            "career_tags": "Cybersecurity Analyst, Software Engineer",
            "url": "https://www.cybrary.it/",
        },
        {
            "title": "Web Application Security & OWASP Top 10",
            "category": "Cybersecurity",
            "difficulty": "Intermediate",
            "description": "Understand common web vulnerabilities, injection flaws, authentication weaknesses, penetration testing basics, and remediation.",
            "required_skills": "HTML5, JavaScript",
            "recommended_skills": "OWASP Top 10, Web Security, Penetration Testing, Cybersecurity",
            "duration_hours": 28,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Cybersecurity Analyst, Full-Stack Developer, Software Engineer",
            "url": "https://portswigger.net/web-security",
        },
        {
            "title": "Python for Cybersecurity Automation & Threat Analysis",
            "category": "Cybersecurity",
            "difficulty": "Intermediate",
            "description": "Automate log analysis, network inspection, security checks, and incident response tasks using Python.",
            "required_skills": "Python",
            "recommended_skills": "Security Automation, Packet Analysis, Python, Cybersecurity",
            "duration_hours": 22,
            "language": "English",
            "learning_style": "Project-Based & Hands-On",
            "career_tags": "Cybersecurity Analyst, Software Engineer",
            "url": "https://owasp.org/",
        },
        {
            "title": "AI Security & Adversarial Robustness Fundamentals",
            "category": "Cybersecurity",
            "difficulty": "Expert",
            "description": "Examine prompt injection risks, data integrity threats, model robustness, and defensive controls for AI systems.",
            "required_skills": "Python, Machine Learning, Cybersecurity",
            "recommended_skills": "AI Security, Cybersecurity, LLMs, Prompt Engineering",
            "duration_hours": 26,
            "language": "English",
            "learning_style": "Reading & Documentation",
            "career_tags": "Cybersecurity Analyst, AI Engineer, Machine Learning Engineer",
            "url": "https://genai.owasp.org/",
        },
    ]


def init_db() -> None:
    """Initialize SQLite tables and seed sample courses and default student profile."""
    conn = get_connection()
    try:
        cur = conn.cursor()

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                academic_field TEXT NOT NULL,
                skill_level TEXT NOT NULL,
                programming_skills TEXT NOT NULL,
                learning_style TEXT NOT NULL,
                career_goal TEXT NOT NULL,
                weekly_hours INTEGER NOT NULL DEFAULT 10,
                preferred_language TEXT NOT NULL DEFAULT 'English',
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS courses (
                course_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL UNIQUE,
                category TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                description TEXT NOT NULL,
                required_skills TEXT NOT NULL,
                recommended_skills TEXT NOT NULL,
                duration_hours INTEGER NOT NULL,
                language TEXT NOT NULL,
                learning_style TEXT NOT NULL,
                career_tags TEXT NOT NULL,
                url TEXT NOT NULL
            );
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS recommendations (
                rec_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                course_id INTEGER NOT NULL,
                match_score REAL NOT NULL,
                explanation TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
                FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE
            );
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS favorites (
                fav_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                course_id INTEGER NOT NULL,
                saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(student_id, course_id),
                FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
                FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE
            );
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS learning_history (
                history_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                course_id INTEGER,
                action_type TEXT NOT NULL,
                details TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'In Progress',
                progress_pct INTEGER NOT NULL DEFAULT 0,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
                FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE SET NULL
            );
            """
        )

        conn.commit()

        cur.execute("SELECT COUNT(*) FROM courses;")
        if cur.fetchone()[0] == 0:
            rows = [
                (
                    c["title"],
                    c["category"],
                    c["difficulty"],
                    c["description"],
                    c["required_skills"],
                    c["recommended_skills"],
                    int(c["duration_hours"]),
                    c["language"],
                    c["learning_style"],
                    c["career_tags"],
                    c["url"],
                )
                for c in get_sample_courses_catalog()
            ]
            cur.executemany(
                """
                INSERT OR IGNORE INTO courses (
                    title, category, difficulty, description, required_skills,
                    recommended_skills, duration_hours, language, learning_style,
                    career_tags, url
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                rows,
            )
            conn.commit()

        cur.execute("SELECT COUNT(*) FROM students;")
        if cur.fetchone()[0] == 0:
            cur.execute(
                """
                INSERT INTO students (
                    name, academic_field, skill_level, programming_skills,
                    learning_style, career_goal, weekly_hours, preferred_language
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    "Nour",
                    "Computer Science",
                    "Intermediate",
                    "Python, SQL, Git, Pandas",
                    "Project-Based & Hands-On",
                    "Machine Learning Engineer",
                    12,
                    "Both (English & Arabic)",
                ),
            )
            conn.commit()
    except sqlite3.Error as exc:
        conn.rollback()
        raise RuntimeError(f"Database initialization error: {exc}") from exc
    finally:
        conn.close()


def get_all_courses() -> List[Dict[str, Any]]:
    """Fetch all courses from SQLite."""
    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM courses ORDER BY category, difficulty, title;").fetchall()
        return [dict(r) for r in rows]
    except sqlite3.Error:
        return []
    finally:
        conn.close()


def get_latest_student() -> Optional[Dict[str, Any]]:
    """Fetch the most recently updated student record."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM students ORDER BY updated_at DESC, student_id DESC LIMIT 1;"
        ).fetchone()
        return dict(row) if row else None
    except sqlite3.Error:
        return None
    finally:
        conn.close()


def save_student_profile(
    name: str,
    academic_field: str,
    skill_level: str,
    programming_skills: str,
    learning_style: str,
    career_goal: str,
    weekly_hours: int,
    preferred_language: str,
) -> int:
    """Insert or update a student profile and log it in learning history."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        clean_name = (name or "").strip() or "Student"
        existing = cur.execute(
            "SELECT student_id FROM students WHERE LOWER(TRIM(name)) = LOWER(TRIM(?));",
            (clean_name,),
        ).fetchone()

        if existing:
            student_id = int(existing["student_id"])
            cur.execute(
                """
                UPDATE students
                SET academic_field = ?,
                    skill_level = ?,
                    programming_skills = ?,
                    learning_style = ?,
                    career_goal = ?,
                    weekly_hours = ?,
                    preferred_language = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE student_id = ?;
                """,
                (
                    academic_field,
                    skill_level,
                    programming_skills,
                    learning_style,
                    career_goal,
                    int(weekly_hours),
                    preferred_language,
                    student_id,
                ),
            )
        else:
            cur.execute(
                """
                INSERT INTO students (
                    name, academic_field, skill_level, programming_skills,
                    learning_style, career_goal, weekly_hours, preferred_language
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    clean_name,
                    academic_field,
                    skill_level,
                    programming_skills,
                    learning_style,
                    career_goal,
                    int(weekly_hours),
                    preferred_language,
                ),
            )
            student_id = int(cur.lastrowid)

        cur.execute(
            """
            INSERT INTO learning_history (student_id, course_id, action_type, details, status, progress_pct)
            VALUES (?, NULL, 'Profile Updated', ?, 'Completed', 100);
            """,
            (
                student_id,
                f"Updated profile for {career_goal} ({skill_level}, {weekly_hours} hrs/wk)",
            ),
        )
        conn.commit()
        return student_id
    except sqlite3.Error as exc:
        conn.rollback()
        raise RuntimeError(f"Failed to save profile: {exc}") from exc
    finally:
        conn.close()


def save_recommendations(student_id: int, recs: List[Dict[str, Any]]) -> None:
    """Save generated course recommendations in SQLite."""
    if not recs:
        return
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM recommendations WHERE student_id = ?;", (student_id,))
        for rec in recs:
            cur.execute(
                """
                INSERT INTO recommendations (student_id, course_id, match_score, explanation)
                VALUES (?, ?, ?, ?);
                """,
                (
                    student_id,
                    int(rec["course_id"]),
                    float(rec["match_score"]),
                    str(rec["explanation"]),
                ),
            )
        cur.execute(
            """
            INSERT INTO learning_history (student_id, course_id, action_type, details, status, progress_pct)
            VALUES (?, ?, 'AI Recommendations Generated', ?, 'Completed', 100);
            """,
            (
                student_id,
                int(recs[0]["course_id"]),
                f"Generated {len(recs)} personalized course matches (Top: {recs[0]['title']})",
            ),
        )
        conn.commit()
    except sqlite3.Error:
        conn.rollback()
    finally:
        conn.close()


def get_saved_recommendations(student_id: int) -> List[Dict[str, Any]]:
    """Retrieve saved recommendations joined with course details."""
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT r.rec_id, r.match_score, r.explanation, r.created_at, c.*
            FROM recommendations r
            JOIN courses c ON r.course_id = c.course_id
            WHERE r.student_id = ?
            ORDER BY r.match_score DESC;
            """,
            (student_id,),
        ).fetchall()
        return [dict(r) for r in rows]
    except sqlite3.Error:
        return []
    finally:
        conn.close()


def add_favorite(student_id: int, course_id: int) -> None:
    """Bookmark a course into favorites."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT OR IGNORE INTO favorites (student_id, course_id) VALUES (?, ?);",
            (student_id, course_id),
        )
        if cur.rowcount > 0:
            course = cur.execute(
                "SELECT title FROM courses WHERE course_id = ?;", (course_id,)
            ).fetchone()
            title = course["title"] if course else f"Course #{course_id}"
            cur.execute(
                """
                INSERT INTO learning_history (student_id, course_id, action_type, details, status, progress_pct)
                VALUES (?, ?, 'Course Bookmarked', ?, 'Saved', 0);
                """,
                (student_id, course_id, f"Saved '{title}' to Favorites"),
            )
        conn.commit()
    except sqlite3.Error:
        conn.rollback()
    finally:
        conn.close()


def remove_favorite(student_id: int, course_id: int) -> None:
    """Remove a course from favorites."""
    conn = get_connection()
    try:
        conn.execute(
            "DELETE FROM favorites WHERE student_id = ? AND course_id = ?;",
            (student_id, course_id),
        )
        conn.commit()
    except sqlite3.Error:
        conn.rollback()
    finally:
        conn.close()


def get_favorites(student_id: int) -> List[Dict[str, Any]]:
    """Fetch favorite courses for a student."""
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT f.fav_id, f.saved_at, c.*
            FROM favorites f
            JOIN courses c ON f.course_id = c.course_id
            WHERE f.student_id = ?
            ORDER BY f.saved_at DESC;
            """,
            (student_id,),
        ).fetchall()
        return [dict(r) for r in rows]
    except sqlite3.Error:
        return []
    finally:
        conn.close()


def log_course_progress(
    student_id: int,
    course_id: int,
    course_title: str,
    status: str,
    progress_pct: int,
) -> None:
    """Insert or update course progress inside learning history."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        existing = cur.execute(
            """
            SELECT history_id FROM learning_history
            WHERE student_id = ? AND course_id = ? AND action_type = 'Course Enrollment';
            """,
            (student_id, course_id),
        ).fetchone()
        if existing:
            cur.execute(
                """
                UPDATE learning_history
                SET status = ?, progress_pct = ?, details = ?, timestamp = CURRENT_TIMESTAMP
                WHERE history_id = ?;
                """,
                (
                    status,
                    int(progress_pct),
                    f"Progress for '{course_title}': {status} ({progress_pct}%)",
                    existing["history_id"],
                ),
            )
        else:
            cur.execute(
                """
                INSERT INTO learning_history (student_id, course_id, action_type, details, status, progress_pct)
                VALUES (?, ?, 'Course Enrollment', ?, ?, ?);
                """,
                (
                    student_id,
                    course_id,
                    f"Started '{course_title}' ({status} - {progress_pct}%)",
                    status,
                    int(progress_pct),
                ),
            )
        conn.commit()
    except sqlite3.Error:
        conn.rollback()
    finally:
        conn.close()


def get_learning_history(student_id: int) -> List[Dict[str, Any]]:
    """Fetch chronological learning history records."""
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT h.*, c.title AS course_title, c.category, c.difficulty, c.duration_hours
            FROM learning_history h
            LEFT JOIN courses c ON h.course_id = c.course_id
            WHERE h.student_id = ?
            ORDER BY h.timestamp DESC, h.history_id DESC;
            """,
            (student_id,),
        ).fetchall()
        return [dict(r) for r in rows]
    except sqlite3.Error:
        return []
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Machine Learning Recommendation Engine (TF-IDF + Cosine Similarity)
# ---------------------------------------------------------------------------
def _tokenize_lower(text: str) -> Set[str]:
    if not text:
        return set()
    return {
        t.strip().lower()
        for t in str(text).split(",")
        if t.strip() and t.strip().lower() not in {"none", "n/a"}
    }


def _tokenize_clean(text: str) -> List[str]:
    if not text:
        return []
    return [
        t.strip()
        for t in str(text).split(",")
        if t.strip() and t.strip().lower() not in {"none", "n/a"}
    ]


class ExpertCourseRecommender:
    """Content-based ML course recommender with TF-IDF, Cosine Similarity, and domain scoring."""

    def __init__(self, courses: List[Dict[str, Any]]) -> None:
        self.courses = courses or []
        self.df = pd.DataFrame(self.courses)
        self.vectorizer: TfidfVectorizer | None = None
        self.matrix = None
        self._fit()

    def _course_doc(self, row: pd.Series) -> str:
        return (
            f"{row.get('title', '')} {row.get('title', '')} "
            f"{row.get('category', '')} {row.get('category', '')} "
            f"{row.get('recommended_skills', '')} {row.get('recommended_skills', '')} {row.get('recommended_skills', '')} "
            f"{row.get('career_tags', '')} {row.get('career_tags', '')} "
            f"{row.get('difficulty', '')} {row.get('description', '')}"
        )

    def _fit(self) -> None:
        if self.df.empty:
            return
        corpus = self.df.apply(self._course_doc, axis=1).tolist()
        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=3500,
            sublinear_tf=True,
        )
        self.matrix = self.vectorizer.fit_transform(corpus)

    def _student_doc(self, student: Dict[str, Any]) -> str:
        goal = str(student.get("career_goal", ""))
        skills = str(student.get("programming_skills", ""))
        field = str(student.get("academic_field", ""))
        level = str(student.get("skill_level", ""))
        style = str(student.get("learning_style", ""))
        goal_skills = " ".join(CAREER_COMPETENCY_MAP.get(goal, []))
        return f"{goal} {goal} {goal} {skills} {skills} {goal_skills} {field} {level} {style}".strip()

    def recommend(
        self,
        student: Dict[str, Any],
        top_n: int = 10,
        category_filter: str = "All Categories",
        difficulty_filter: str = "All Levels",
    ) -> List[Dict[str, Any]]:
        if self.df.empty:
            return []

        sub_df = self.df.copy()
        if category_filter and category_filter != "All Categories":
            sub_df = sub_df[sub_df["category"] == category_filter]
        if difficulty_filter and difficulty_filter != "All Levels":
            sub_df = sub_df[sub_df["difficulty"] == difficulty_filter]

        if sub_df.empty:
            return []

        query_text = self._student_doc(student)
        fallback = False
        try:
            if self.vectorizer is None or self.matrix is None or not query_text:
                fallback = True
            else:
                q_vec = self.vectorizer.transform([query_text])
                if q_vec.nnz == 0:
                    fallback = True
                else:
                    sub_mat = self.matrix[sub_df.index.tolist()]
                    raw_sim = cosine_similarity(q_vec, sub_mat).flatten()
        except Exception:
            fallback = True

        if fallback:
            raw_sim = np.full(len(sub_df), 0.35, dtype=float)

        max_s = float(np.max(raw_sim)) if len(raw_sim) > 0 else 0.0
        norm_sim = 0.25 + 0.75 * (raw_sim / max_s) if max_s > 0 else np.full(len(sub_df), 0.45)

        student_lvl = DIFFICULTY_ORDER.get(str(student.get("skill_level", "Beginner")), 1)
        student_skills = _tokenize_lower(str(student.get("programming_skills", "")))
        goal = str(student.get("career_goal", "")).strip()
        lang = str(student.get("preferred_language", "English")).strip()
        style = str(student.get("learning_style", "")).strip()
        weekly_hrs = max(1, int(student.get("weekly_hours", 10)))

        results: List[Dict[str, Any]] = []
        for idx, (_, row) in enumerate(sub_df.iterrows()):
            reasons: List[str] = []
            sim_val = float(norm_sim[idx])
            score = 0.50 * sim_val

            if sim_val >= 0.72:
                reasons.append(f"High TF-IDF & Cosine similarity ({int(round(sim_val * 100))}%) with your profile")

            career_tags = str(row.get("career_tags", ""))
            taught_tokens = _tokenize_lower(str(row.get("recommended_skills", "")))
            gained = taught_tokens - student_skills

            if goal and goal.lower() in career_tags.lower():
                score += 0.16
                reasons.append(f"Aligned with your {goal} career track")

            if gained:
                score += min(0.06, 0.02 * len(gained))
                sample_gained = ", ".join(
                    [s for s in _tokenize_clean(str(row.get("recommended_skills", ""))) if s.lower() in gained][:3]
                )
                if sample_gained:
                    reasons.append(f"Teaches new skills: {sample_gained}")

            c_diff = str(row.get("difficulty", "Beginner"))
            c_lvl = DIFFICULTY_ORDER.get(c_diff, 1)
            delta = c_lvl - student_lvl
            if delta == 0:
                score += 0.13
                reasons.append(f"Matches your {c_diff} level")
            elif delta == 1:
                score += 0.11
                reasons.append(f"Natural step up to {c_diff}")
            elif delta == -1:
                score += 0.06
            else:
                score += 0.02

            c_lang = str(row.get("language", "English"))
            if lang == "Both (English & Arabic)" or c_lang.lower() == lang.lower():
                score += 0.06
                if c_lang.lower() == lang.lower():
                    reasons.append(f"Matches preferred language ({c_lang})")
            else:
                score -= 0.05

            c_style = str(row.get("learning_style", ""))
            if style and style.lower() in c_style.lower():
                score += 0.04
                reasons.append(f"Fits {style} style")

            dur = max(1, int(row.get("duration_hours", 20)))
            est_wks = round(dur / weekly_hrs, 1)
            if est_wks <= 4.0:
                score += 0.05
                reasons.append(f"~{est_wks} weeks at {weekly_hrs} hrs/week")
            elif est_wks <= 8.0:
                score += 0.03
            else:
                score += 0.01

            if fallback:
                reasons.insert(0, "Fallback curriculum ranking applied")
            if not reasons:
                reasons.append(f"Core course in {row.get('category', 'Technology')}")

            item = row.to_dict()
            item["match_score"] = round(float(np.clip(score * 100.0, 42.0, 99.4)), 1)
            item["est_weeks"] = est_wks
            item["explanation"] = " • ".join(reasons[:3])
            results.append(item)

        results.sort(key=lambda x: (x["match_score"], -x["duration_hours"]), reverse=True)
        return results[:top_n]

    def analyze_skill_gap(self, student: Dict[str, Any]) -> Dict[str, Any]:
        goal = str(student.get("career_goal", "Machine Learning Engineer"))
        target_skills = CAREER_COMPETENCY_MAP.get(goal, CAREER_COMPETENCY_MAP["Machine Learning Engineer"])
        have_raw = _tokenize_clean(str(student.get("programming_skills", "")))
        have_low = {s.lower() for s in have_raw}

        existing: List[str] = []
        missing: List[str] = []
        for req in target_skills:
            rl = req.lower()
            if any(rl == h or rl in h or h in rl for h in have_low):
                existing.append(req)
            else:
                missing.append(req)

        extra = [
            s
            for s in have_raw
            if not any(s.lower() == t.lower() or s.lower() in t.lower() for t in target_skills)
        ]

        readiness = round((len(existing) / len(target_skills)) * 100.0, 1) if target_skills else 0.0

        suggested: List[Dict[str, Any]] = []
        if not self.df.empty and missing:
            miss_low = {m.lower() for m in missing}
            scored: List[Tuple[int, Dict[str, Any]]] = []
            for _, row in self.df.iterrows():
                taught_list = _tokenize_clean(str(row.get("recommended_skills", "")))
                covered = [
                    sk
                    for sk in taught_list
                    if any(m == sk.lower() or m in sk.lower() or sk.lower() in m for m in miss_low)
                ]
                if covered:
                    d = row.to_dict()
                    d["skills_covered"] = covered
                    scored.append((len(covered), d))
            scored.sort(
                key=lambda x: (x[0], -DIFFICULTY_ORDER.get(str(x[1].get("difficulty", "Beginner")), 1)),
                reverse=True,
            )
            suggested = [x[1] for x in scored[:6]]

        return {
            "career_goal": goal,
            "target_skills": target_skills,
            "existing_skills": existing,
            "extra_skills": extra,
            "missing_skills": missing,
            "readiness_pct": readiness,
            "suggested_courses": suggested,
        }

    def generate_learning_path(self, student: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
        stages: Dict[str, List[Dict[str, Any]]] = {
            "Beginner": [],
            "Intermediate": [],
            "Advanced": [],
            "Expert": [],
        }
        ranked = self.recommend(student, top_n=len(self.df) if not self.df.empty else 54)
        weekly_hrs = max(1, int(student.get("weekly_hours", 10)))

        for stage in stages:
            matches = [c for c in ranked if c.get("difficulty") == stage][:3]
            for i, c in enumerate(matches, start=1):
                item = dict(c)
                item["step_number"] = i
                item["est_weeks"] = round(max(1, int(c.get("duration_hours", 20))) / weekly_hrs, 1)
                stages[stage].append(item)
        return stages


# ---------------------------------------------------------------------------
# UI Helpers & High-Contrast Styling
# ---------------------------------------------------------------------------
ARABIC_RE = re.compile(r"[\u0600-\u06FF]")


def rtl_wrap(text: str) -> str:
    s = str(text or "")
    if ARABIC_RE.search(s):
        return f'<span dir="rtl" style="unicode-bidi: isolate; display: inline-block; text-align: right;">{s}</span>'
    return s


def apply_theme(dark_mode: bool) -> None:
    if dark_mode:
        bg_main, bg_side, bg_card, bg_alt = "#0B1120", "#111827", "#1E293B", "#162032"
        border, txt_main, txt_sub = "#334155", "#F8FAFC", "#CBD5E1"
        accent, accent_hover, btn_txt, badge_bg, inp_bg = "#38BDF8", "#0284C7", "#0B1120", "#0F172A", "#0F172A"
    else:
        bg_main, bg_side, bg_card, bg_alt = "#F8FAFC", "#EFF6FF", "#FFFFFF", "#F1F5F9"
        border, txt_main, txt_sub = "#CBD5E1", "#0F172A", "#334155"
        accent, accent_hover, btn_txt, badge_bg, inp_bg = "#1D4ED8", "#1E40AF", "#FFFFFF", "#E2E8F0", "#FFFFFF"

    st.markdown(
        f"""
        <style>
        .stApp {{ background-color: {bg_main}; color: {txt_main}; font-family: 'Inter', 'Segoe UI', Tahoma, sans-serif; }}
        section[data-testid="stSidebar"] {{ background-color: {bg_side}; border-right: 1px solid {border}; }}
        section[data-testid="stSidebar"] * {{ color: {txt_main} !important; }}
        h1, h2, h3, h4, h5, h6, p, li, label, span {{ color: {txt_main}; }}
        .subtext {{ color: {txt_sub} !important; font-size: 0.95rem; line-height: 1.55; }}
        div[data-baseweb="input"] > div, div[data-baseweb="select"] > div, textarea {{
            background-color: {inp_bg} !important; color: {txt_main} !important; border: 1px solid {border} !important;
        }}
        input, textarea {{ color: {txt_main} !important; }}
        .stButton > button {{
            background-color: {accent} !important; color: {btn_txt} !important;
            border: none !important; border-radius: 8px !important; font-weight: 700 !important;
        }}
        .stButton > button:hover {{ background-color: {accent_hover} !important; color: #FFFFFF !important; }}
        .stButton > button p, .stButton > button span {{ color: {btn_txt} !important; font-weight: 700 !important; }}
        .stButton > button:hover p, .stButton > button:hover span {{ color: #FFFFFF !important; }}
        a[data-testid="stLinkButton"] {{
            background-color: {badge_bg} !important; color: {accent} !important;
            border: 1px solid {accent} !important; border-radius: 8px !important; font-weight: 600 !important;
        }}
        .pro-card {{
            background-color: {bg_card}; border: 1px solid {border}; border-radius: 14px;
            padding: 1.3rem 1.45rem; margin-bottom: 1.05rem; box-shadow: 0 4px 14px rgba(0, 0, 0, 0.14);
        }}
        .hero-box {{
            background: linear-gradient(135deg, {bg_card} 0%, {bg_alt} 100%);
            border: 1px solid {accent}; border-left: 6px solid {accent};
            border-radius: 14px; padding: 1.7rem; margin-bottom: 1.3rem;
        }}
        .kpi-box {{
            background-color: {bg_card}; border: 1px solid {border}; border-top: 4px solid {accent};
            border-radius: 12px; padding: 1.1rem; text-align: center; margin-bottom: 0.75rem;
        }}
        .kpi-num {{ font-size: 1.85rem; font-weight: 800; color: {accent} !important; margin: 0.2rem 0; }}
        .kpi-lbl {{ font-size: 0.85rem; font-weight: 700; color: {txt_sub} !important; text-transform: uppercase; }}
        .badge {{
            display: inline-block; background-color: {badge_bg}; color: {accent} !important;
            border: 1px solid {border}; border-radius: 999px; padding: 0.2rem 0.7rem;
            font-size: 0.80rem; font-weight: 700; margin-right: 0.35rem; margin-bottom: 0.35rem;
        }}
        .pill-have {{
            display: inline-block; background-color: #064E3B; color: #ECFDF5 !important;
            border: 1px solid #10B981; border-radius: 8px; padding: 0.25rem 0.7rem;
            font-size: 0.84rem; font-weight: 600; margin: 0.2rem;
        }}
        .pill-miss {{
            display: inline-block; background-color: #7F1D1D; color: #FEF2F2 !important;
            border: 1px solid #EF4444; border-radius: 8px; padding: 0.25rem 0.7rem;
            font-size: 0.84rem; font-weight: 600; margin: 0.2rem;
        }}
        .explain-box {{
            background-color: {bg_alt}; border-left: 4px solid {accent};
            border-radius: 8px; padding: 0.7rem 0.95rem; margin-top: 0.7rem; font-size: 0.90rem;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_course_card(
    course: Dict[str, Any],
    student_id: int,
    fav_ids: Set[int],
    key_prefix: str,
    show_match: bool = True,
) -> None:
    cid = int(course["course_id"])
    match_score = float(course.get("match_score", 0.0))
    est_weeks = course.get("est_weeks", "")
    wks_str = f" (~{est_weeks} wks)" if est_weeks else ""
    match_badge = (
        f"<span class='badge' style='font-size:0.95rem;'>🎯 {match_score:.1f}% Match</span>"
        if show_match and match_score > 0
        else ""
    )
    reason_box = (
        f"<div class='explain-box'><strong>💡 Why Recommended:</strong> {course['explanation']}</div>"
        if show_match and course.get("explanation")
        else ""
    )

    st.markdown(
        f"""
        <div class="pro-card">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:0.5rem;">
                <div>
                    <h3 style="margin:0 0 0.4rem 0;">{rtl_wrap(course['title'])}</h3>
                    <div>
                        <span class="badge">📂 {course['category']}</span>
                        <span class="badge">📈 {course['difficulty']}</span>
                        <span class="badge">⏱️ {course['duration_hours']} hrs{wks_str}</span>
                        <span class="badge">🌐 {course['language']}</span>
                        <span class="badge">🧠 {course['learning_style']}</span>
                    </div>
                </div>
                <div>{match_badge}</div>
            </div>
            <p class="subtext" style="margin-top:0.7rem;">{rtl_wrap(course['description'])}</p>
            <p style="margin:0.3rem 0;"><strong>Prerequisites:</strong> <span class="subtext">{course['required_skills']}</span></p>
            <p style="margin:0.3rem 0;"><strong>Recommended Skills:</strong> <span class="subtext">{course['recommended_skills']}</span></p>
            {reason_box}
        </div>
        """,
        unsafe_allow_html=True,
    )

    if show_match and match_score > 0:
        st.progress(min(100, max(0, int(round(match_score)))) / 100.0)

    c1, c2, c3 = st.columns([1.2, 1.3, 1.5])
    with c1:
        if cid in fav_ids:
            if st.button("💔 Remove Favorite", key=f"{key_prefix}_rm_{cid}", use_container_width=True):
                remove_favorite(student_id, cid)
                st.rerun()
        else:
            if st.button("⭐ Save to Favorites", key=f"{key_prefix}_add_{cid}", use_container_width=True):
                add_favorite(student_id, cid)
                st.toast("Saved to Favorites!")
                st.rerun()
    with c2:
        if st.button("📘 Mark In-Progress", key=f"{key_prefix}_prog_{cid}", use_container_width=True):
            log_course_progress(student_id, cid, course["title"], "In Progress", 25)
            st.toast("Logged in Learning History!")
    with c3:
        url = str(course.get("url", "")).strip()
        if url:
            st.link_button("🔗 Open Course Resource", url, use_container_width=True)


# ---------------------------------------------------------------------------
# Boot & State Initialization
# ---------------------------------------------------------------------------
try:
    init_db()
except Exception as exc:
    st.error(f"Database initialization failed: {exc}")
    st.stop()

if "active_page" not in st.session_state:
    st.session_state.active_page = "Home Dashboard"
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True
if "current_recs" not in st.session_state:
    st.session_state.current_recs = []

courses_data = get_all_courses()
student_profile = get_latest_student()
recommender = ExpertCourseRecommender(courses_data)

if student_profile and not st.session_state.current_recs:
    saved = get_saved_recommendations(int(student_profile["student_id"]))
    if saved:
        st.session_state.current_recs = saved
    else:
        initial = recommender.recommend(student_profile, top_n=10)
        save_recommendations(int(student_profile["student_id"]), initial)
        st.session_state.current_recs = initial

with st.sidebar:
    st.markdown("## 🎓 AI Course Recommender")
    st.markdown('<p class="subtext">Personalized Learning Assistant</p>', unsafe_allow_html=True)
    dark_toggle = st.toggle("🌙 Dark Mode", value=st.session_state.dark_mode)
    if dark_toggle != st.session_state.dark_mode:
        st.session_state.dark_mode = dark_toggle
        st.rerun()

    st.divider()
    nav_items = [
        ("Home Dashboard", "🏠"),
        ("Student Profile", "👤"),
        ("AI Course Recommendation", "🤖"),
        ("Learning Path Generator", "🗺️"),
        ("Skill Gap Analysis", "🎯"),
        ("Analytics Dashboard", "📊"),
        ("Favorites", "⭐"),
        ("Learning History", "📜"),
    ]
    for page_label, icon in nav_items:
        if st.button(f"{icon}  {page_label}", key=f"nav_{page_label}", use_container_width=True):
            st.session_state.active_page = page_label
            st.rerun()

    st.divider()
    if student_profile:
        st.markdown(f"**Student:** {student_profile['name']}")
        st.markdown(f"**Goal:** {student_profile['career_goal']}")
        st.markdown(f"**Level:** {student_profile['skill_level']}")

apply_theme(st.session_state.dark_mode)

if not student_profile:
    st.error("Unable to load student profile.")
    st.stop()

student_id = int(student_profile["student_id"])
favorites_list = get_favorites(student_id)
favorite_ids = {int(f["course_id"]) for f in favorites_list}
history_list = get_learning_history(student_id)
page = st.session_state.active_page


# ---------------------------------------------------------------------------
# Pages A - H
# ---------------------------------------------------------------------------
if page == "Home Dashboard":
    st.markdown(
        f"""
        <div class="hero-box">
            <h1 style="margin:0;">🎓 Advanced Expert Course Recommender System</h1>
            <h4 style="margin:0.35rem 0 0.75rem 0;">AI-Powered Personalized Learning Assistant</h4>
            <p class="subtext" style="margin:0;">
                Welcome, <strong>{student_profile['name']}</strong>! Powered by <strong>TF-IDF Vectorization</strong>,
                <strong>Cosine Similarity</strong>, and <strong>SQLite3</strong> to recommend tailored courses,
                4-stage learning roadmaps, and career skill-gap insights.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    gap = recommender.analyze_skill_gap(student_profile)
    m1, m2, m3, m4 = st.columns(4)
    m1.markdown(
        f'<div class="kpi-box"><div class="kpi-lbl">Total Courses</div><div class="kpi-num">{len(courses_data)}</div><div class="subtext">Across 13 Domains</div></div>',
        unsafe_allow_html=True,
    )
    m2.markdown(
        f'<div class="kpi-box"><div class="kpi-lbl">Recommended</div><div class="kpi-num">{len(st.session_state.current_recs)}</div><div class="subtext">Personalized Matches</div></div>',
        unsafe_allow_html=True,
    )
    m3.markdown(
        f'<div class="kpi-box"><div class="kpi-lbl">Career Readiness</div><div class="kpi-num">{gap["readiness_pct"]:.0f}%</div><div class="subtext">{student_profile["career_goal"]}</div></div>',
        unsafe_allow_html=True,
    )
    m4.markdown(
        f'<div class="kpi-box"><div class="kpi-lbl">Saved / Logs</div><div class="kpi-num">{len(favorites_list)} / {len(history_list)}</div><div class="subtext">Favorites & History</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown("### 📋 Student Overview")
    o1, o2 = st.columns(2)
    with o1:
        st.markdown(
            f"""
            <div class="pro-card">
                <p><strong>Name:</strong> {student_profile['name']}</p>
                <p><strong>Academic Field:</strong> {student_profile['academic_field']}</p>
                <p><strong>Current Level:</strong> {student_profile['skill_level']}</p>
                <p><strong>Career Goal:</strong> {student_profile['career_goal']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with o2:
        st.markdown(
            f"""
            <div class="pro-card">
                <p><strong>Skills:</strong> {student_profile['programming_skills']}</p>
                <p><strong>Learning Style:</strong> {student_profile['learning_style']}</p>
                <p><strong>Weekly Study Time:</strong> {student_profile['weekly_hours']} hrs/week</p>
                <p><strong>Preferred Language:</strong> {student_profile['preferred_language']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### 🚀 Quick Navigation")
    n1, n2, n3 = st.columns(3)
    with n1:
        st.markdown('<div class="pro-card"><h4>🤖 AI Recommendations</h4><p class="subtext">Explore ranked courses with match percentages.</p></div>', unsafe_allow_html=True)
        if st.button("Go to Recommendations →", key="h_rec", use_container_width=True):
            st.session_state.active_page = "AI Course Recommendation"
            st.rerun()
    with n2:
        st.markdown('<div class="pro-card"><h4>🗺️ Learning Path</h4><p class="subtext">View Beginner to Expert study stages.</p></div>', unsafe_allow_html=True)
        if st.button("Go to Learning Path →", key="h_path", use_container_width=True):
            st.session_state.active_page = "Learning Path Generator"
            st.rerun()
    with n3:
        st.markdown('<div class="pro-card"><h4>🎯 Skill Gap Analysis</h4><p class="subtext">Identify missing skills for your role.</p></div>', unsafe_allow_html=True)
        if st.button("Go to Skill Gap →", key="h_gap", use_container_width=True):
            st.session_state.active_page = "Skill Gap Analysis"
            st.rerun()

elif page == "Student Profile":
    st.title("👤 Student Profile Configuration")
    st.markdown('<p class="subtext">Update your academic background, skills, learning preferences, and career goal.</p>', unsafe_allow_html=True)

    fields = [
        "Computer Science",
        "Artificial Intelligence & Data Science",
        "Software Engineering",
        "Computer Engineering",
        "Information Systems",
        "Mathematics & Statistics",
        "Cybersecurity",
        "Other",
    ]
    levels = ["Beginner", "Intermediate", "Advanced", "Expert"]
    styles = ["Project-Based & Hands-On", "Video & Interactive Labs", "Reading & Documentation"]
    goals = list(CAREER_COMPETENCY_MAP.keys())
    langs = ["English", "Arabic", "Both (English & Arabic)"]

    with st.form("profile_form"):
        left, right = st.columns(2)
        with left:
            p_name = st.text_input("Student Name", value=str(student_profile["name"]))
            p_field = st.selectbox(
                "Academic Field",
                fields,
                index=fields.index(student_profile["academic_field"]) if student_profile["academic_field"] in fields else 0,
            )
            p_level = st.selectbox(
                "Current Skill Level",
                levels,
                index=levels.index(student_profile["skill_level"]) if student_profile["skill_level"] in levels else 1,
            )
            p_hours = st.slider("Weekly Study Hours", min_value=2, max_value=45, value=int(student_profile["weekly_hours"]))
        with right:
            p_goal = st.selectbox(
                "Career Goal",
                goals,
                index=goals.index(student_profile["career_goal"]) if student_profile["career_goal"] in goals else 0,
            )
            p_style = st.selectbox(
                "Preferred Learning Style",
                styles,
                index=styles.index(student_profile["learning_style"]) if student_profile["learning_style"] in styles else 0,
            )
            p_lang = st.selectbox(
                "Preferred Course Language",
                langs,
                index=langs.index(student_profile["preferred_language"]) if student_profile["preferred_language"] in langs else 0,
            )
            p_skills = st.text_area(
                "Programming & Technical Skills (comma-separated)",
                value=str(student_profile["programming_skills"]),
                height=100,
            )

        if st.form_submit_button("💾 Save Profile & Generate Recommendations", use_container_width=True):
            sid = save_student_profile(
                name=p_name,
                academic_field=p_field,
                skill_level=p_level,
                programming_skills=p_skills,
                learning_style=p_style,
                career_goal=p_goal,
                weekly_hours=p_hours,
                preferred_language=p_lang,
            )
            updated = get_latest_student()
            if updated:
                new_recs = recommender.recommend(updated, top_n=10)
                save_recommendations(sid, new_recs)
                st.session_state.current_recs = new_recs
            st.success("Profile saved and recommendations refreshed!")
            st.rerun()

elif page == "AI Course Recommendation":
    st.title("🤖 AI Course Recommendations")
    st.markdown('<p class="subtext">Personalized recommendations powered by TF-IDF Vectorization and Cosine Similarity.</p>', unsafe_allow_html=True)

    cat_opts = ["All Categories"] + sorted({c["category"] for c in courses_data})
    diff_opts = ["All Levels", "Beginner", "Intermediate", "Advanced", "Expert"]

    c1, c2, c3, c4 = st.columns([1.4, 1.2, 1.0, 1.2])
    with c1:
        sel_cat = st.selectbox("Category", cat_opts)
    with c2:
        sel_diff = st.selectbox("Difficulty", diff_opts)
    with c3:
        sel_top = st.selectbox("Results Count", [5, 10, 15, 25], index=1)
    with c4:
        st.markdown("<div style='height:1.72rem;'></div>", unsafe_allow_html=True)
        clicked = st.button("⚡ Generate Matches", use_container_width=True)

    recs = recommender.recommend(
        student_profile,
        top_n=int(sel_top),
        category_filter=sel_cat,
        difficulty_filter=sel_diff,
    )
    if clicked and sel_cat == "All Categories" and sel_diff == "All Levels":
        save_recommendations(student_id, recs)
        st.session_state.current_recs = recs

    if not recs:
        st.warning("No matching courses found for the selected filters.")
    else:
        for r in recs:
            render_course_card(r, student_id, favorite_ids, key_prefix="ai_rec", show_match=True)

elif page == "Learning Path Generator":
    st.title("🗺️ Learning Path Generator")
    st.markdown('<p class="subtext">Structured progression across Beginner, Intermediate, Advanced, and Expert stages.</p>', unsafe_allow_html=True)

    path_map = recommender.generate_learning_path(student_profile)
    total_hrs = sum(int(c["duration_hours"]) for grp in path_map.values() for c in grp)
    est_total_wks = round(total_hrs / max(1, int(student_profile["weekly_hours"])), 1)

    p1, p2, p3 = st.columns(3)
    p1.metric("Roadmap Courses", sum(len(v) for v in path_map.values()))
    p2.metric("Total Study Hours", f"{total_hrs} hrs")
    p3.metric("Estimated Duration", f"~{est_total_wks} weeks")
    st.divider()

    for stage_name in ["Beginner", "Intermediate", "Advanced", "Expert"]:
        st.subheader(f"📌 {stage_name} Stage")
        items = path_map.get(stage_name, [])
        if not items:
            st.info(f"No {stage_name} courses matched.")
            continue
        for item in items:
            st.markdown(
                f"""
                <div class="pro-card">
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">
                        <h4 style="margin:0;">Step {item['step_number']}: {rtl_wrap(item['title'])}</h4>
                        <span class="badge">🎯 {item['match_score']:.1f}% • ⏱️ {item['duration_hours']} hrs (~{item['est_weeks']} wks)</span>
                    </div>
                    <p class="subtext" style="margin:0.5rem 0;">{rtl_wrap(item['description'])}</p>
                    <p style="margin:0.2rem 0;"><strong>Prerequisites:</strong> <span class="subtext">{item['required_skills']}</span></p>
                    <p style="margin:0.2rem 0;"><strong>Skills Gained:</strong> <span class="subtext">{item['recommended_skills']}</span></p>
                </div>
                """,
                unsafe_allow_html=True,
            )

elif page == "Skill Gap Analysis":
    st.title("🎯 Skill Gap Analysis")
    st.markdown('<p class="subtext">Compare your current skills with target career competencies and discover courses to close gaps.</p>', unsafe_allow_html=True)

    gap = recommender.analyze_skill_gap(student_profile)
    g1, g2, g3 = st.columns(3)
    g1.metric("Career Goal", gap["career_goal"])
    g2.metric("Readiness Score", f"{gap['readiness_pct']:.1f}%")
    g3.metric("Missing Core Skills", len(gap["missing_skills"]))

    st.progress(min(100, max(0, int(round(gap["readiness_pct"])))) / 100.0)

    col_e, col_m = st.columns(2)
    with col_e:
        pills_e = "".join(f'<span class="pill-have">✅ {s}</span>' for s in gap["existing_skills"]) or '<span class="subtext">None yet</span>'
        st.markdown(f'<div class="pro-card"><h4>✅ Existing Matched Skills</h4><div>{pills_e}</div></div>', unsafe_allow_html=True)
    with col_m:
        pills_m = "".join(f'<span class="pill-miss">⚠️ {s}</span>' for s in gap["missing_skills"]) or '<span class="pill-have">🎉 Complete!</span>'
        st.markdown(f'<div class="pro-card"><h4>⚠️ Missing Skills</h4><div>{pills_m}</div></div>', unsafe_allow_html=True)

    st.markdown("### 📚 Suggested Courses to Close Skill Gaps")
    for sc in gap["suggested_courses"]:
        copy_sc = dict(sc)
        copy_sc["explanation"] = f"Covers missing skills: {', '.join(sc.get('skills_covered', []))}"
        copy_sc["match_score"] = min(98.0, round(65.0 + 10.0 * len(sc.get("skills_covered", [])), 1))
        render_course_card(copy_sc, student_id, favorite_ids, key_prefix="gap_rec", show_match=True)

elif page == "Analytics Dashboard":
    st.title("📊 Analytics Dashboard")
    st.markdown('<p class="subtext">Overview of catalog courses, difficulty tiers, match scores, and learning activity.</p>', unsafe_allow_html=True)

    cdf = pd.DataFrame(courses_data)
    rdf = pd.DataFrame(st.session_state.current_recs)
    hdf = pd.DataFrame(history_list)

    avg_m = round(float(rdf["match_score"].mean()), 1) if not rdf.empty else 0.0
    comp_cnt = int((hdf["status"] == "Completed").sum()) if not hdf.empty and "status" in hdf.columns else 0

    a1, a2, a3, a4 = st.columns(4)
    a1.metric("Available Courses", len(cdf))
    a2.metric("Recommended Courses", len(rdf))
    a3.metric("Avg. Match %", f"{avg_m}%")
    a4.metric("Completed Activities", comp_cnt)

    st.divider()
    left_c, right_c = st.columns(2)
    with left_c:
        st.subheader("📂 Courses by Category")
        if not cdf.empty:
            cat_df = cdf["category"].value_counts().rename_axis("Category").reset_index(name="Courses")
            st.bar_chart(cat_df.set_index("Category"), color="#38BDF8")
    with right_c:
        st.subheader("📈 Courses by Difficulty")
        if not cdf.empty:
            order = ["Beginner", "Intermediate", "Advanced", "Expert"]
            diff_df = cdf["difficulty"].value_counts().reindex(order, fill_value=0).rename_axis("Difficulty").reset_index(name="Courses")
            st.bar_chart(diff_df.set_index("Difficulty"), color="#10B981")

    st.divider()
    st.subheader("🎯 Top Recommended Course Match Scores (%)")
    if not rdf.empty:
        top_df = rdf[["title", "match_score"]].head(8).copy()
        top_df["Course"] = top_df["title"].apply(lambda x: str(x)[:36] + "..." if len(str(x)) > 39 else str(x))
        st.bar_chart(top_df.set_index("Course")["match_score"], color="#F59E0B")

elif page == "Favorites":
    st.title("⭐ Favorite Courses")
    if not favorites_list:
        st.info("No favorite courses saved yet.")
    else:
        for fav in favorites_list:
            render_course_card(fav, student_id, favorite_ids, key_prefix="fav_list", show_match=False)

elif page == "Learning History":
    st.title("📜 Learning History")
    course_map = {c["title"]: int(c["course_id"]) for c in courses_data}
    if course_map:
        with st.expander("➕ Log Course Progress", expanded=True):
            u1, u2, u3, u4 = st.columns([2.2, 1.2, 1.2, 1.0])
            with u1:
                t_sel = st.selectbox("Course", list(course_map.keys()))
            with u2:
                s_sel = st.selectbox("Status", ["In Progress", "Completed", "Planned"])
            with u3:
                p_sel = st.slider("Progress %", 0, 100, 50)
            with u4:
                st.markdown("<div style='height:1.72rem;'></div>", unsafe_allow_html=True)
                if st.button("Save Log", use_container_width=True):
                    log_course_progress(student_id, course_map[t_sel], t_sel, s_sel, p_sel)
                    st.success("Progress saved!")
                    st.rerun()

    st.divider()
    if not history_list:
        st.info("No learning history logs yet.")
    else:
        for h in history_list:
            pct = int(h.get("progress_pct", 0))
            st.markdown(
                f"""
                <div class="pro-card">
                    <div style="display:flex; justify-content:space-between; flex-wrap:wrap;">
                        <div>
                            <span class="badge">📌 {h.get('action_type', 'Activity')}</span>
                            <span class="badge">Status: {h.get('status', 'Completed')}</span>
                        </div>
                        <span class="subtext">🕒 {h.get('timestamp', '')}</span>
                    </div>
                    <p style="margin:0.55rem 0 0.25rem 0;">{rtl_wrap(h.get('details', ''))}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if h.get("action_type") == "Course Enrollment":
                st.progress(min(100, max(0, pct)) / 100.0)

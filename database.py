"""
database.py
SQLite Database Management & Seed Dataset Module
for Advanced Expert Course Recommender System.

Uses Python's built-in sqlite3 module with thread-safe connection handling,
automatic schema creation, and an initial catalog of 54 realistic courses.
"""

import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

DB_PATH = Path(__file__).parent / "course_recommender.db"


def get_connection() -> sqlite3.Connection:
    """Create and return a SQLite database connection with Row factory enabled."""
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db() -> None:
    """Initialize all database tables if they do not exist and seed sample courses."""
    conn = get_connection()
    try:
        cursor = conn.cursor()

        # 1. Students Table
        cursor.execute(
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

        # 2. Courses Table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS courses (
                course_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL UNIQUE,
                category TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                description TEXT NOT NULL,
                required_skills TEXT NOT NULL,
                skills_taught TEXT NOT NULL,
                duration_hours INTEGER NOT NULL,
                language TEXT NOT NULL,
                learning_style TEXT NOT NULL,
                career_tags TEXT NOT NULL,
                url TEXT NOT NULL
            );
            """
        )

        # 3. Recommendations Table
        cursor.execute(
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

        # 4. Favorites Table
        cursor.execute(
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

        # 5. Learning History Table
        cursor.execute(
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

        # Seed courses if table is empty
        cursor.execute("SELECT COUNT(*) FROM courses;")
        if cursor.fetchone()[0] == 0:
            _seed_courses(cursor)
            conn.commit()

        # Create a default student profile if none exists so first-time users can explore immediately
        cursor.execute("SELECT COUNT(*) FROM students;")
        if cursor.fetchone()[0] == 0:
            cursor.execute(
                """
                INSERT INTO students (
                    name, academic_field, skill_level, programming_skills,
                    learning_style, career_goal, weekly_hours, preferred_language
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    "Alex Morgan",
                    "Computer Science",
                    "Intermediate",
                    "Python, SQL, Git, Statistics",
                    "Project-Based & Hands-On",
                    "Machine Learning Engineer",
                    12,
                    "English",
                ),
            )
            conn.commit()

    except sqlite3.Error as exc:
        conn.rollback()
        raise RuntimeError(f"Database initialization error: {exc}") from exc
    finally:
        conn.close()


def _seed_courses(cursor: sqlite3.Cursor) -> None:
    """Populate the database with 54 curated technical courses across 13 categories."""
    sample_courses = [
        # --- Python Programming (4) ---
        (
            "Python for Everybody: Complete Foundations",
            "Python Programming",
            "Beginner",
            "Learn Python syntax, variables, control flow, functions, file handling, and core data structures from scratch.",
            "Basic Computer Literacy",
            "Python, Data Structures, File I/O, Problem Solving",
            24,
            "English",
            "Video & Interactive Labs",
            "Software Engineer, Data Analyst, AI Engineer, Backend Developer",
            "https://www.py4e.com/",
        ),
        (
            "CS50's Introduction to Programming with Python",
            "Python Programming",
            "Beginner",
            "Comprehensive Harvard curriculum covering exceptions, libraries, unit testing, regular expressions, and OOP in Python.",
            "None",
            "Python, Regular Expressions, Unit Testing, OOP, Debugging",
            32,
            "English",
            "Project-Based & Hands-On",
            "Software Engineer, Python Developer, Machine Learning Engineer",
            "https://cs50.harvard.edu/python/",
        ),
        (
            "أساسيات البرمجة بلغة بايثون للمبتدئين (Python Fundamentals in Arabic)",
            "Python Programming",
            "Beginner",
            "دورة شاملة لتعلم أساسيات لغة بايثون، المتغيرات، الحلقات التكرارية، الدوال، وهياكل البيانات باللغة العربية مع تطبيقات عملية.",
            "مهارات الحاسوب الأساسية",
            "Python, Algorithms, Problem Solving, Data Structures",
            20,
            "Arabic",
            "Video & Interactive Labs",
            "Software Engineer, Data Analyst, Python Developer",
            "https://academy.hsoub.com/",
        ),
        (
            "Object-Oriented Design and Clean Code in Python",
            "Python Programming",
            "Intermediate",
            "Master SOLID principles, inheritance, composition, design patterns, and maintainable Python architecture.",
            "Python, Basic Functions",
            "Python, OOP, Design Patterns, SOLID Principles, Refactoring",
            18,
            "English",
            "Reading & Documentation",
            "Software Engineer, Backend Developer, AI Engineer",
            "https://realpython.com/",
        ),
        # --- Advanced Python (4) ---
        (
            "Advanced Python: Concurrency, AsyncIO & Metaprogramming",
            "Advanced Python",
            "Advanced",
            "Deep dive into generators, decorators, context managers, multiprocessing, multithreading, and asynchronous I/O.",
            "Python, OOP, Data Structures",
            "Python, AsyncIO, Multithreading, Decorators, Memory Management",
            28,
            "English",
            "Project-Based & Hands-On",
            "Backend Developer, Software Engineer, MLOps Engineer",
            "https://docs.python.org/3/library/asyncio.html",
        ),
        (
            "High-Performance Python & Profiling Optimization",
            "Advanced Python",
            "Expert",
            "Optimize CPU-bound and memory-intensive Python code using cProfile, Cython, Numba, and vectorized operations.",
            "Python, NumPy, Algorithms",
            "Python, Performance Profiling, Cython, Vectorization, Memory Optimization",
            25,
            "English",
            "Project-Based & Hands-On",
            "Machine Learning Engineer, Quantitative Developer, Software Engineer",
            "https://www.oreilly.com/",
        ),
        (
            "Python Packaging, Testing & CI/CD Automation",
            "Advanced Python",
            "Intermediate",
            "Build production-grade Python packages with pytest, type hints (mypy), poetry, linters, and GitHub Actions.",
            "Python, Git",
            "Python, Pytest, Type Hinting, CI/CD, Git, Software Packaging",
            16,
            "English",
            "Project-Based & Hands-On",
            "Software Engineer, MLOps Engineer, Backend Developer",
            "https://packaging.python.org/",
        ),
        (
            "Functional Programming & Design Architectures in Python",
            "Advanced Python",
            "Advanced",
            "Apply immutability, itertools, functools, monadic error handling, and event-driven patterns in modern Python.",
            "Python, OOP",
            "Python, Functional Programming, Itertools, Clean Architecture",
            20,
            "English",
            "Reading & Documentation",
            "Software Engineer, Data Engineer, Backend Developer",
            "https://docs.python.org/3/howto/functional.html",
        ),
        # --- Data Science (4) ---
        (
            "Applied Data Science with Python Specialization",
            "Data Science",
            "Intermediate",
            "End-to-end data science workflow covering data wrangling, statistical inference, visualization, and predictive modeling.",
            "Python, Basic Statistics",
            "Python, Pandas, NumPy, Matplotlib, Statistical Inference, Data Wrangling",
            40,
            "English",
            "Project-Based & Hands-On",
            "Data Scientist, Data Analyst, Machine Learning Engineer",
            "https://www.coursera.org/",
        ),
        (
            "Statistical Thinking & Probability for Data Science",
            "Data Science",
            "Intermediate",
            "Master hypothesis testing, Bayesian inference, A/B testing, probability distributions, and confidence intervals.",
            "Algebra, Basic Python",
            "Statistics, Probability, Hypothesis Testing, A/B Testing, Python",
            26,
            "English",
            "Video & Interactive Labs",
            "Data Scientist, Quantitative Analyst, Data Analyst",
            "https://www.khanacademy.org/math/statistics-probability",
        ),
        (
            "مقدمة في علم البيانات وتحليلها (Introduction to Data Science in Arabic)",
            "Data Science",
            "Beginner",
            "تعرف على مفاهيم علم البيانات، تنظيف البيانات، التحليل الاستكشافي، وبناء النماذج التنبؤية باستخدام بايثون.",
            "Python",
            "Data Science, Pandas, Data Cleaning, Exploratory Data Analysis",
            22,
            "Arabic",
            "Video & Interactive Labs",
            "Data Scientist, Data Analyst",
            "https://www.edraak.org/",
        ),
        (
            "End-to-End Capstone: Real-World Data Science Pipelines",
            "Data Science",
            "Expert",
            "Design reproducible data pipelines, feature stores, experiment tracking, and business KPI storytelling.",
            "Python, Pandas, Machine Learning, SQL",
            "Data Pipelines, Feature Engineering, Experiment Tracking, Data Storytelling",
            36,
            "English",
            "Project-Based & Hands-On",
            "Data Scientist, Lead Data Analyst, AI Engineer",
            "https://www.kaggle.com/learn",
        ),
        # --- Machine Learning (5) ---
        (
            "Machine Learning Specialization (Supervised & Unsupervised)",
            "Machine Learning",
            "Beginner",
            "Foundational ML algorithms including linear/logistic regression, decision trees, clustering, and recommender systems.",
            "Python, High School Math",
            "Machine Learning, Linear Regression, Logistic Regression, Clustering, Scikit-Learn",
            38,
            "English",
            "Video & Interactive Labs",
            "Machine Learning Engineer, Data Scientist, AI Engineer",
            "https://www.deeplearning.ai/",
        ),
        (
            "Practical Machine Learning with Scikit-Learn",
            "Machine Learning",
            "Intermediate",
            "Build classification, regression, and dimensionality reduction pipelines with cross-validation and hyperparameter tuning.",
            "Python, Pandas, NumPy",
            "Scikit-Learn, Random Forest, Gradient Boosting, Cross-Validation, Feature Selection",
            28,
            "English",
            "Project-Based & Hands-On",
            "Machine Learning Engineer, Data Scientist",
            "https://scikit-learn.org/stable/tutorial/index.html",
        ),
        (
            "Feature Engineering & Gradient Boosted Trees (XGBoost & LightGBM)",
            "Machine Learning",
            "Advanced",
            "Win tabular data competitions and solve enterprise forecasting problems using XGBoost, LightGBM, CatBoost, and SHAP.",
            "Python, Scikit-Learn, Statistics",
            "XGBoost, LightGBM, Feature Engineering, Model Interpretability, SHAP",
            30,
            "English",
            "Project-Based & Hands-On",
            "Machine Learning Engineer, Data Scientist, Quantitative Analyst",
            "https://www.kaggle.com/learn/feature-engineering",
        ),
        (
            "MLOps Engineering: Deploying & Monitoring ML Models",
            "Machine Learning",
            "Expert",
            "Containerize models with Docker, serve REST APIs with FastAPI, automate retraining, and detect data drift in production.",
            "Python, Scikit-Learn, Git, Linux",
            "MLOps, Docker, FastAPI, Model Deployment, Drift Monitoring, CI/CD",
            35,
            "English",
            "Project-Based & Hands-On",
            "Machine Learning Engineer, MLOps Engineer, AI Architect",
            "https://ml-ops.org/",
        ),
        (
            "تعلم الآلة التطبيقي (Applied Machine Learning in Arabic)",
            "Machine Learning",
            "Intermediate",
            "شرح عملي لخوارزميات تعلم الآلة الخاضعة للإشراف وغير الخاضعة للإشراف وتقييم النماذج باستخدام مكتبة Scikit-Learn.",
            "Python, NumPy",
            "Machine Learning, Scikit-Learn, Classification, Regression, Model Evaluation",
            24,
            "Arabic",
            "Video & Interactive Labs",
            "Machine Learning Engineer, Data Scientist",
            "https://www.rwaq.org/",
        ),
        # --- Deep Learning (4) ---
        (
            "Deep Learning Specialization: Neural Networks & Backpropagation",
            "Deep Learning",
            "Intermediate",
            "Understand forward/backward propagation, optimization algorithms (Adam, RMSprop), regularization, and deep architectures.",
            "Python, NumPy, Linear Algebra",
            "Deep Learning, Neural Networks, Backpropagation, Optimization, Regularization",
            42,
            "English",
            "Video & Interactive Labs",
            "Deep Learning Engineer, AI Engineer, Research Scientist",
            "https://www.deeplearning.ai/",
        ),
        (
            "PyTorch for Deep Learning: From Tensors to Custom Architectures",
            "Deep Learning",
            "Intermediate",
            "Build, train, and debug custom neural networks in PyTorch with GPU acceleration, DataLoaders, and TorchScript.",
            "Python, NumPy, Machine Learning",
            "PyTorch, Tensors, Autograd, CNNs, RNNs, GPU Training",
            34,
            "English",
            "Project-Based & Hands-On",
            "Deep Learning Engineer, Machine Learning Engineer, Computer Vision Engineer",
            "https://pytorch.org/tutorials/",
        ),
        (
            "TensorFlow Developer Professional Certificate",
            "Deep Learning",
            "Intermediate",
            "Train convolutional, recurrent, and time-series deep neural networks using TensorFlow 2 and Keras APIs.",
            "Python, Basic Machine Learning",
            "TensorFlow, Keras, Neural Networks, Time Series Forecasting",
            36,
            "English",
            "Project-Based & Hands-On",
            "AI Engineer, Deep Learning Engineer, Machine Learning Engineer",
            "https://www.tensorflow.org/tutorials",
        ),
        (
            "Generative AI, Diffusion Models & Variational Autoencoders",
            "Deep Learning",
            "Expert",
            "Master latent space representations, VAEs, GANs, and denoising diffusion probabilistic models from mathematical principles.",
            "PyTorch, Calculus, Linear Algebra, Deep Learning",
            "Generative AI, Diffusion Models, VAEs, PyTorch, Latent Representations",
            40,
            "English",
            "Reading & Documentation",
            "AI Research Scientist, Deep Learning Engineer, Generative AI Engineer",
            "https://huggingface.co/learn/diffusion-course/",
        ),
        # --- Artificial Intelligence (4) ---
        (
            "CS50's Introduction to Artificial Intelligence with Python",
            "Artificial Intelligence",
            "Intermediate",
            "Explore graph search algorithms, adversarial minimax, knowledge representation, Bayesian networks, and reinforcement learning.",
            "Python, Data Structures",
            "Search Algorithms, Knowledge Representation, Bayesian Networks, Reinforcement Learning",
            35,
            "English",
            "Project-Based & Hands-On",
            "AI Engineer, Software Engineer, Research Scientist",
            "https://cs50.harvard.edu/ai/",
        ),
        (
            "Large Language Models (LLMs) & Retrieval-Augmented Generation",
            "Artificial Intelligence",
            "Advanced",
            "Build enterprise RAG pipelines, vector databases, prompt orchestration, fine-tuning (LoRA/QLoRA), and AI agent workflows.",
            "Python, Deep Learning, APIs",
            "LLMs, RAG, Embeddings, Vector Databases, Prompt Engineering, Fine-Tuning",
            30,
            "English",
            "Project-Based & Hands-On",
            "AI Engineer, NLP Engineer, Generative AI Engineer",
            "https://www.deeplearning.ai/short-courses/",
        ),
        (
            "Reinforcement Learning: MDPs, Q-Learning & Policy Gradients",
            "Artificial Intelligence",
            "Expert",
            "Implement Markov Decision Processes, Deep Q-Networks (DQN), PPO, and multi-agent simulation environments.",
            "Python, PyTorch, Probability",
            "Reinforcement Learning, DQN, PPO, Markov Decision Processes, Gymnasium",
            38,
            "English",
            "Reading & Documentation",
            "AI Research Scientist, Robotics Engineer, Machine Learning Engineer",
            "https://spinningup.openai.com/",
        ),
        (
            "الذكاء الاصطناعي وتطبيقاته الحديثة (Modern AI & Applications in Arabic)",
            "Artificial Intelligence",
            "Beginner",
            "مقدمة شاملة في الذكاء الاصطناعي، الأنظمة الخبيرة، البحث الذكي، وتطبيقات النماذج اللغوية الكبيرة.",
            "Basic Programming",
            "Artificial Intelligence, Expert Systems, Search Algorithms, AI Ethics",
            18,
            "Arabic",
            "Video & Interactive Labs",
            "AI Engineer, Technical Consultant, Software Engineer",
            "https://sdaia.gov.sa/",
        ),
        # --- Computer Vision (4) ---
        (
            "Computer Vision Fundamentals with OpenCV & Python",
            "Computer Vision",
            "Beginner",
            "Master image processing, filtering, edge detection, morphological transformations, contour analysis, and feature matching.",
            "Python, NumPy",
            "OpenCV, Image Processing, Edge Detection, Feature Extraction, Python",
            22,
            "English",
            "Project-Based & Hands-On",
            "Computer Vision Engineer, Robotics Engineer, AI Engineer",
            "https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html",
        ),
        (
            "Convolutional Neural Networks & Object Detection (YOLO & Faster R-CNN)",
            "Computer Vision",
            "Advanced",
            "Train real-time object detectors, semantic segmentation models, and Vision Transformers (ViT) on custom image datasets.",
            "Python, PyTorch, Deep Learning",
            "CNNs, Object Detection, YOLO, Image Segmentation, Vision Transformers",
            34,
            "English",
            "Project-Based & Hands-On",
            "Computer Vision Engineer, Autonomous Systems Engineer, Deep Learning Engineer",
            "https://cs231n.github.io/",
        ),
        (
            "3D Computer Vision, SLAM & Depth Estimation",
            "Computer Vision",
            "Expert",
            "Understand camera calibration, epipolar geometry, stereo vision, point clouds, and Visual SLAM for robotics.",
            "Python, Linear Algebra, OpenCV, C++ or PyTorch",
            "3D Vision, Camera Calibration, Point Clouds, Visual SLAM, Stereo Geometry",
            40,
            "English",
            "Reading & Documentation",
            "Computer Vision Engineer, Robotics Engineer, AR/VR Developer",
            "https://www.open3d.org/docs/",
        ),
        (
            "Medical Image Analysis with Deep Learning",
            "Computer Vision",
            "Advanced",
            "Apply U-Net architectures, DICOM processing, and 3D volumetric segmentation to radiology and pathology diagnostics.",
            "Python, PyTorch, CNNs",
            "Medical Imaging, U-Net, Image Segmentation, DICOM, PyTorch",
            28,
            "English",
            "Project-Based & Hands-On",
            "Computer Vision Engineer, Biomedical AI Scientist",
            "https://monai.io/",
        ),
        # --- Natural Language Processing (4) ---
        (
            "Natural Language Processing with Python & NLTK/spaCy",
            "Natural Language Processing",
            "Beginner",
            "Learn tokenization, lemmatization, POS tagging, named entity recognition, TF-IDF vectorization, and text classification.",
            "Python",
            "NLP, Tokenization, TF-IDF, spaCy, NLTK, Text Classification",
            24,
            "English",
            "Project-Based & Hands-On",
            "NLP Engineer, Data Scientist, AI Engineer",
            "https://course.spacy.io/",
        ),
        (
            "Transformers & Hugging Face Ecosystem Mastery",
            "Natural Language Processing",
            "Advanced",
            "Fine-tune BERT, RoBERTa, T5, and Llama models for text summarization, sentiment analysis, QA, and multilingual tasks.",
            "Python, PyTorch, NLP",
            "Transformers, Hugging Face, BERT, Fine-Tuning, Tokenizers, Attention Mechanism",
            32,
            "English",
            "Project-Based & Hands-On",
            "NLP Engineer, Generative AI Engineer, Machine Learning Engineer",
            "https://huggingface.co/learn/nlp-course/",
        ),
        (
            "Arabic Natural Language Processing (Arabic NLP)",
            "Natural Language Processing",
            "Advanced",
            "Tackle morphological richness, dialect identification, diacritization, and AraBERT fine-tuning for Arabic text analytics.",
            "Python, NLP, Deep Learning",
            "Arabic NLP, AraBERT, Morphological Analysis, Transformers, Text Mining",
            26,
            "Arabic",
            "Project-Based & Hands-On",
            "NLP Engineer, AI Researcher, Computational Linguist",
            "https://huggingface.co/aubmindlab",
        ),
        (
            "Information Retrieval, Semantic Search & Knowledge Graphs",
            "Natural Language Processing",
            "Expert",
            "Build dense vector retrieval engines, BM25 hybrid rankers, cross-encoder rerankers, and entity-relation knowledge graphs.",
            "Python, NLP, Linear Algebra",
            "Information Retrieval, Semantic Search, Dense Embeddings, Reranking, Knowledge Graphs",
            30,
            "English",
            "Reading & Documentation",
            "NLP Engineer, Search Relevance Engineer, AI Architect",
            "https://www.sbert.net/",
        ),
        # --- Web Development (4) ---
        (
            "Modern Responsive Web Development: HTML5, CSS3 & JavaScript",
            "Web Development",
            "Beginner",
            "Build accessible, responsive web interfaces using semantic HTML, CSS Grid/Flexbox, and modern ES6+ JavaScript.",
            "None",
            "HTML5, CSS3, JavaScript, Responsive Design, DOM Manipulation",
            30,
            "English",
            "Project-Based & Hands-On",
            "Frontend Developer, Full-Stack Developer, UI/UX Engineer",
            "https://developer.mozilla.org/en-US/docs/Learn",
        ),
        (
            "Full-Stack Python Web Development with FastAPI & React",
            "Web Development",
            "Intermediate",
            "Architect high-speed asynchronous REST APIs with FastAPI, Pydantic, JWT auth, and interactive React frontends.",
            "Python, JavaScript, HTML5",
            "FastAPI, React, REST APIs, JWT Authentication, Full-Stack Architecture",
            38,
            "English",
            "Project-Based & Hands-On",
            "Full-Stack Developer, Backend Developer, Software Engineer",
            "https://fastapi.tiangolo.com/tutorial/",
        ),
        (
            "Django Enterprise Web Applications & Security",
            "Web Development",
            "Intermediate",
            "Develop scalable database-driven web platforms with Django ORM, class-based views, caching, and role-based permissions.",
            "Python, HTML5, SQL",
            "Django, ORM, MVC Architecture, Web Security, PostgreSQL",
            34,
            "English",
            "Video & Interactive Labs",
            "Backend Developer, Full-Stack Developer, Software Engineer",
            "https://docs.djangoproject.com/en/stable/intro/tutorial01/",
        ),
        (
            "Interactive Data Apps & AI Dashboards with Streamlit",
            "Web Development",
            "Beginner",
            "Transform Python data science scripts and ML models into shareable, interactive web applications rapidly.",
            "Python, Pandas",
            "Streamlit, Interactive UI, Data Visualization, App Deployment",
            14,
            "English",
            "Project-Based & Hands-On",
            "Data Scientist, Machine Learning Engineer, Data Analyst",
            "https://docs.streamlit.io/",
        ),
        # --- Data Analysis (4) ---
        (
            "Data Analysis with Pandas, NumPy & Jupyter",
            "Data Analysis",
            "Beginner",
            "Master data cleaning, missing value imputation, groupby aggregations, pivot tables, and exploratory data analysis.",
            "Python",
            "Pandas, NumPy, Data Cleaning, Exploratory Data Analysis, Jupyter",
            22,
            "English",
            "Project-Based & Hands-On",
            "Data Analyst, Business Intelligence Analyst, Data Scientist",
            "https://pandas.pydata.org/docs/getting_started/intro_tutorials/",
        ),
        (
            "Business Intelligence & Executive Dashboard Storytelling",
            "Data Analysis",
            "Intermediate",
            "Design high-impact KPI dashboards, cohort retention analyses, and visual narratives for executive decision-making.",
            "Data Analysis, Spreadsheets or SQL",
            "Data Visualization, KPI Design, Cohort Analysis, Business Intelligence",
            20,
            "English",
            "Video & Interactive Labs",
            "Data Analyst, Business Intelligence Analyst, Product Analyst",
            "https://www.storytellingwithdata.com/",
        ),
        (
            "Time Series Analysis & Forecasting for Business Operations",
            "Data Analysis",
            "Advanced",
            "Decompose trends and seasonality using ARIMA, SARIMA, Prophet, and exponential smoothing for demand forecasting.",
            "Python, Pandas, Statistics",
            "Time Series Analysis, ARIMA, Forecasting, Seasonality Decomposition",
            26,
            "English",
            "Project-Based & Hands-On",
            "Data Analyst, Data Scientist, Operations Research Analyst",
            "https://otexts.com/fpp3/",
        ),
        (
            "تحليل البيانات باستخدام بايثون وبانداس (Data Analysis with Python in Arabic)",
            "Data Analysis",
            "Beginner",
            "تعلم استيراد البيانات وتنظيفها وتحليلها واستخراج الرسوم البيانية التوضيحية باستخدام مكتبتي Pandas و NumPy.",
            "Python",
            "Pandas, NumPy, Data Analysis, Data Visualization",
            18,
            "Arabic",
            "Video & Interactive Labs",
            "Data Analyst, Business Intelligence Analyst",
            "https://www.edraak.org/",
        ),
        # --- SQL and Databases (4) ---
        (
            "SQL for Data Science & Analytics: From Basics to Window Functions",
            "SQL and Databases",
            "Beginner",
            "Write complex SELECT queries, JOINs, CTEs, subqueries, and analytical window functions for relational databases.",
            "None",
            "SQL, Relational Databases, Joins, CTEs, Window Functions, Data Querying",
            20,
            "English",
            "Video & Interactive Labs",
            "Data Analyst, Data Scientist, Backend Developer, Data Engineer",
            "https://mode.com/sql-tutorial/",
        ),
        (
            "Database Design, Normalization & PostgreSQL Performance Tuning",
            "SQL and Databases",
            "Intermediate",
            "Design 3NF relational schemas, B-tree/GIN indexes, transactions, ACID isolation levels, and EXPLAIN ANALYZE optimization.",
            "SQL",
            "PostgreSQL, Database Design, Indexing, Query Optimization, ACID Transactions",
            26,
            "English",
            "Reading & Documentation",
            "Backend Developer, Data Engineer, Database Administrator",
            "https://www.postgresql.org/docs/current/tutorial.html",
        ),
        (
            "NoSQL Databases & Vector Storage for AI Systems",
            "SQL and Databases",
            "Advanced",
            "Compare document stores (MongoDB), key-value caches (Redis), and vector databases (pgvector/FAISS) for AI retrieval

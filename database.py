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
            "Compare document stores (MongoDB), key-value caches (Redis), and vector databases (pgvector/FAISS) for AI retrieval.",
            "SQL, Python",
            "NoSQL, MongoDB, Redis, Vector Databases, Embeddings Storage",
            24,
            "English",
            "Project-Based & Hands-On",
            "AI Engineer, Data Engineer, Backend Developer",
            "https://www.mongodb.com/docs/",
        ),
        (
            "Data Warehousing & Modern ELT with dbt and Dimensional Modeling",
            "SQL and Databases",
            "Advanced",
            "Implement Kimball star schemas, slowly changing dimensions, modular SQL transformations, and automated data tests.",
            "SQL, Python, Git",
            "Data Warehousing, Dimensional Modeling, ELT, dbt, Data Engineering",
            28,
            "English",
            "Project-Based & Hands-On",
            "Data Engineer, Analytics Engineer, BI Architect",
            "https://docs.getdbt.com/docs/introduction",
        ),
        # --- Software Engineering (5) ---
        (
            "Data Structures & Algorithms Masterclass",
            "Software Engineering",
            "Intermediate",
            "Master arrays, linked lists, trees, graphs, hash maps, dynamic programming, and Big-O complexity analysis.",
            "Python or Java or C++",
            "Algorithms, Data Structures, Big-O Complexity, Dynamic Programming, Graph Theory",
            45,
            "English",
            "Project-Based & Hands-On",
            "Software Engineer, Backend Developer, Machine Learning Engineer",
            "https://www.geeksforgeeks.org/data-structures/",
        ),
        (
            "Git, GitHub & Collaborative Software Engineering Workflows",
            "Software Engineering",
            "Beginner",
            "Master branching strategies, pull requests, rebasing, conflict resolution, and open-source collaboration standards.",
            "Basic Command Line",
            "Git, GitHub, Version Control, Code Review, Collaboration",
            12,
            "English",
            "Video & Interactive Labs",
            "Software Engineer, Data Scientist, Web Developer, MLOps Engineer",
            "https://git-scm.com/book/en/v2",
        ),
        (
            "System Design & Distributed Microservices Architecture",
            "Software Engineering",
            "Expert",
            "Architect fault-tolerant distributed systems using load balancers, message queues, caching, sharding, and CAP theorem.",
            "Backend Development, Databases, Networking",
            "System Design, Microservices, Distributed Systems, Scalability, Caching",
            36,
            "English",
            "Reading & Documentation",
            "Senior Software Engineer, Solutions Architect, Backend Developer",
            "https://github.com/donnemartin/system-design-primer",
        ),
        (
            "Docker, Containers & Kubernetes Orchestration",
            "Software Engineering",
            "Advanced",
            "Build multi-stage Docker images, compose multi-service stacks, and deploy resilient workloads on Kubernetes clusters.",
            "Linux Basics, Git",
            "Docker, Kubernetes, Containers, DevOps, Cloud Deployment",
            30,
            "English",
            "Project-Based & Hands-On",
            "DevOps Engineer, MLOps Engineer, Backend Developer, Software Engineer",
            "https://docs.docker.com/get-started/",
        ),
        (
            "هندسة البرمجيات وتصميم الأنظمة (Software Engineering Principles in Arabic)",
            "Software Engineering",
            "Intermediate",
            "دراسة دورة حياة تطوير البرمجيات، هندسة المتطلبات، أنماط التصميم، وضمان الجودة واختبار البرمجيات.",
            "Basic Programming",
            "Software Engineering, SDLC, Software Testing, UML, Requirements Engineering",
            24,
            "Arabic",
            "Reading & Documentation",
            "Software Engineer, Systems Analyst",
            "https://academy.hsoub.com/",
        ),
        # --- Cybersecurity (4) ---
        (
            "Cybersecurity Fundamentals & Network Defense",
            "Cybersecurity",
            "Beginner",
            "Understand the CIA triad, TCP/IP networking, firewalls, VPNs, cryptography basics, and threat landscape fundamentals.",
            "Basic Computer Networking",
            "Cybersecurity, Network Security, Cryptography, Firewalls, Risk Assessment",
            25,
            "English",
            "Video & Interactive Labs",
            "Cybersecurity Analyst, Network Engineer, Security Engineer",
            "https://www.cybrary.it/",
        ),
        (
            "Web Application Security & OWASP Top 10",
            "Cybersecurity",
            "Intermediate",
            "Identify, exploit in sandbox labs, and remediate SQL injection, XSS, CSRF, SSRF, and broken authentication flaws.",
            "HTML5, JavaScript, HTTP Basics",
            "OWASP Top 10, Web Security, Penetration Testing, Secure Coding, Vulnerability Assessment",
            28,
            "English",
            "Project-Based & Hands-On",
            "Application Security Engineer, Penetration Tester, Full-Stack Developer",
            "https://portswigger.net/web-security",
        ),
        (
            "Python for Cybersecurity Automation & Threat Analysis",
            "Cybersecurity",
            "Intermediate",
            "Automate log parsing, packet sniffing, port scanning, and threat intelligence enrichment using Python scripts.",
            "Python, Networking Basics",
            "Python, Security Automation, Packet Analysis, Log Forensics, Scripting",
            22,
            "English",
            "Project-Based & Hands-On",
            "Cybersecurity Analyst, SOC Engineer, Security Automation Engineer",
            "https://owasp.org/",
        ),
        (
            "AI Security & Adversarial Machine Learning Defense",
            "Cybersecurity",
            "Expert",
            "Protect ML/LLM systems against prompt injection, data poisoning, model inversion, and adversarial evasion attacks.",
            "Machine Learning, Python, Cybersecurity Basics",
            "AI Security, Adversarial ML, Prompt Injection Defense, Model Hardening",
            26,
            "English",
            "Reading & Documentation",
            "AI Security Engineer, Machine Learning Engineer, Security Architect",
            "https://genai.owasp.org/",
        ),
    ]

    cursor.executemany(
        """
        INSERT OR IGNORE INTO courses (
            title, category, difficulty, description, required_skills,
            skills_taught, duration_hours, language, learning_style,
            career_tags, url
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """,
        sample_courses,
    )


# ---------------------------------------------------------------------------
# CRUD Operations for Students, Courses, Recommendations, Favorites & History
# ---------------------------------------------------------------------------


def get_all_courses() -> List[Dict[str, Any]]:
    """Return all courses from the SQLite database as a list of dictionaries."""
    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM courses ORDER BY category, difficulty, title;").fetchall()
        return [dict(row) for row in rows]
    except sqlite3.Error:
        return []
    finally:
        conn.close()


def get_latest_student() -> Optional[Dict[str, Any]]:
    """Retrieve the most recently updated student profile."""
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
    """Insert or update a student profile and log the action in learning history."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        existing = cursor.execute(
            "SELECT student_id FROM students WHERE LOWER(TRIM(name)) = LOWER(TRIM(?));",
            (name,),
        ).fetchone()

        if existing:
            student_id = int(existing["student_id"])
            cursor.execute(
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
            cursor.execute(
                """
                INSERT INTO students (
                    name, academic_field, skill_level, programming_skills,
                    learning_style, career_goal, weekly_hours, preferred_language
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    name.strip() or "Student",
                    academic_field,
                    skill_level,
                    programming_skills,
                    learning_style,
                    career_goal,
                    int(weekly_hours),
                    preferred_language,
                ),
            )
            student_id = int(cursor.lastrowid)

        cursor.execute(
            """
            INSERT INTO learning_history (student_id, course_id, action_type, details, status, progress_pct)
            VALUES (?, NULL, 'Profile Updated', ?, 'Completed', 100);
            """,
            (
                student_id,
                f"Updated profile for career goal: {career_goal} ({skill_level}, {weekly_hours} hrs/wk)",
            ),
        )
        conn.commit()
        return student_id
    except sqlite3.Error as exc:
        conn.rollback()
        raise RuntimeError(f"Failed to save student profile: {exc}") from exc
    finally:
        conn.close()


def save_recommendations(student_id: int, recs: List[Dict[str, Any]]) -> None:
    """Persist generated recommendations for a student and record an activity entry."""
    if not recs:
        return
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM recommendations WHERE student_id = ?;", (student_id,))
        for rec in recs:
            cursor.execute(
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

        top_title = recs[0].get("title", "Courses")
        cursor.execute(
            """
            INSERT INTO learning_history (student_id, course_id, action_type, details, status, progress_pct)
            VALUES (?, ?, 'AI Recommendations Generated', ?, 'Completed', 100);
            """,
            (
                student_id,
                int(recs[0]["course_id"]),
                f"Generated {len(recs)} personalized course matches (Top match: {top_title})",
            ),
        )
        conn.commit()
    except sqlite3.Error:
        conn.rollback()
    finally:
        conn.close()


def get_saved_recommendations(student_id: int) -> List[Dict[str, Any]]:
    """Fetch previously stored recommendations joined with course metadata."""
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
        return [dict(row) for row in rows]
    except sqlite3.Error:
        return []
    finally:
        conn.close()


def add_favorite(student_id: int, course_id: int) -> bool:
    """Bookmark a course into the student's favorites table."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR IGNORE INTO favorites (student_id, course_id) VALUES (?, ?);",
            (student_id, course_id),
        )
        inserted = cursor.rowcount > 0
        if inserted:
            course = cursor.execute(
                "SELECT title FROM courses WHERE course_id = ?;", (course_id,)
            ).fetchone()
            title = course["title"] if course else f"Course #{course_id}"
            cursor.execute(
                """
                INSERT INTO learning_history (student_id, course_id, action_type, details, status, progress_pct)
                VALUES (?, ?, 'Course Bookmarked', ?, 'Saved', 0);
                """,
                (student_id, course_id, f"Added '{title}' to Favorites"),
            )
        conn.commit()
        return inserted
    except sqlite3.Error:
        conn.rollback()
        return False
    finally:
        conn.close()


def remove_favorite(student_id: int, course_id: int) -> None:
    """Remove a bookmarked course from favorites."""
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
    """Retrieve all favorite courses for a student."""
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
        return [dict(row) for row in rows]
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
    """Log or update a student's learning progress on a specific course."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        existing = cursor.execute(
            """
            SELECT history_id FROM learning_history
            WHERE student_id = ? AND course_id = ? AND action_type = 'Course Enrollment';
            """,
            (student_id, course_id),
        ).fetchone()

        if existing:
            cursor.execute(
                """
                UPDATE learning_history
                SET status = ?,
                    progress_pct = ?,
                    details = ?,
                    timestamp = CURRENT_TIMESTAMP
                WHERE history_id = ?;
                """,
                (
                    status,
                    int(progress_pct),
                    f"Learning progress for '{course_title}': {status} ({progress_pct}%)",
                    existing["history_id"],
                ),
            )
        else:
            cursor.execute(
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
    """Retrieve chronological learning history for a student."""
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
        return [dict(row) for row in rows]
    except sqlite3.Error:
        return []
    finally:
        conn.close()

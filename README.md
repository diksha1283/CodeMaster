CodeMaster – Online Coding Practice Platform

A web-based coding practice platform developed using Python and Django. CodeMaster helps students improve their programming and problem-solving skills through coding questions, online code execution, daily challenges, and progress tracking.

About the Project

CodeMaster is designed for students and beginner programmers who want to practice coding, improve their logical thinking, and monitor their programming progress.

Features

- User Registration and Login
- Coding Questions with Easy, Medium and Hard difficulty levels
- Search and Filter Coding Questions
- Online Code Execution using Judge0 API
- Automated Test Case Evaluation
- Automatic Solved Question Tracking
- Daily Coding Challenges
- Coding Calendar
- Coding Streak Tracking
- Points and Achievement Badges
- User Profile and Progress Tracking
- Leaderboard
- Notification System

Technologies Used

Technology| Purpose
Python| Programming language
Django| Web framework
HTML| Web page structure
CSS| Styling and user interface
JavaScript| Frontend functionality
SQLite| Database
Judge0 API| Online code execution
Git and GitHub| Version control

Project Structure

CodeMaster/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── practice/
│   ├── migrations/
│   ├── templates/
│   ├── static/
│   ├── models.py
│   ├── views.py
│   └── urls.py
│
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md

Installation and Setup

1. Clone the Repository

git clone https://github.com/diksha1283/CodeMaster.git

2. Open the Project Folder

cd CodeMaster

3. Create a Virtual Environment

python -m venv venv

4. Activate Virtual Environment (Windows PowerShell)

venv\Scripts\Activate.ps1

5. Install Dependencies

python -m pip install -r requirements.txt

6. Configure Environment Variables

Create a ".env" file in the project root directory and add:

DJANGO_SECRET_KEY=your-generated-secret-key

Generate a new secret key for your own local setup. Never upload your ".env" file to GitHub.

7. Apply Database Migrations

python manage.py migrate

8. Run the Development Server

python manage.py runserver

Open your browser:

http://127.0.0.1:8000/

Learning Outcomes

- Practical experience with Python and Django.
- Understanding of database management.
- Implementation of user authentication.
- Working with external APIs.
- Understanding of CRUD operations.
- Experience with Git and GitHub.
- Development of a full-stack web application.

Future Improvements

- Deploy the platform online.
- Add more coding problems.
- Add additional programming languages.
- Improve analytics and performance tracking.
- Introduce additional learning resources.

Author

Diksha Misal

Computer Engineering Student

GitHub: https://github.com/diksha1283

---

Developed as a learning and portfolio project to improve programming and software development skills.

🌐 Live Demo

CodeMaster is deployed on Render.

🚀 Live Website: https://codemaster-1-nf00.onrender.com

💻 GitHub Repository: https://github.com/diksha1283/CodeMaster

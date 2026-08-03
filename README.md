# 📄 HireHub: AI-Powered Job Portal System

An intelligent Job Portal web application built with **Django** and powered by **LLMs / Groq AI API** for dynamic candidate-job matching and skill gap analysis.

---

## ✨ Features

* 👤 **Candidate & Recruiter Dashboards**
* 💼 **Job Posting & Application Management**
* 🤖 **AI Match Score Calculation**
* 🎯 **Skill Gap Detection & Suggestions**
* 🏷️ **Dynamic Tag-based Skill Filtering**
* 🔐 **Secure Authentication System**
* ⚡ **Fast Real-time AI Analysis**

---

## 🛠️ Tech Stack

### Frontend
* **HTML5 / CSS3**
* **Tailwind CSS / Crispy Forms**

### Backend
* **Python 3.12**
* **Django Framework**

### AI / Intelligence Engine
* **Groq API / OpenAI SDK**
* **LLaMA 3.3 70B Versatile Model**

### Database
* **SQLite / PostgreSQL**

---

## 🏗️ Project Architecture

```text
User / Candidate
       │
       ▼
  Django Views (job_detail)
       │
       ├──► Candidate Profile Skills
       ├──► Job Requirements & Description
       │
       ▼
   AI Engine (Groq / LLaMA-3.3)
       │
       ├──► Match Score Calculation (%)
       ├──► Missing Skill Detection
       └──► Recommendations
       │
       ▼
 Rendered Job Detail Dashboard 
```
---

## 📁 Project Structure
```
job_portal/
│
├── accounts/          # User authentication & Profile management
│   ├── models.py      # Custom User & Candidate Profile models
│   └── views.py
│
├── jobs/              # Job creation, listing, & AI logic
│   ├── models.py      # Job and Skill models
│   ├── utils.py       # AI Match Analysis integration
│   └── views.py       # Job view functions
│
├── templates/         # HTML Layouts & Views
│   └── jobs/
│       └── job_detail.html
│
├── manage.py
├── requirements.txt
└── README.md
```
---

## ⚙️ Installation

### 1. Clone the repository
git clone [https://github.com/bhardwajdev046/Job-Portal-System](https://github.com/bhardwajdev046/Job-Portal-System)

### 2. Go to the project directory
cd job-portal

### 3. Create virtual environment
python3 -m venv venv

### 4. Activate virtual environment
source venv/bin/activate

### 5. Install dependencies
pip install -r requirements.txt

---

## 🔑 Environment Variables

Create or update your settings.py or .env file with your Groq API key:

OPENAI_API_KEY = "gsk_your_groq_api_key_here"

---

## ▶️ Run the Project
```
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```
---

## 📌 Current Features

* Dynamic Candidate Skill Fetching
* Real-time AI Profile-to-Job Matching
* Missing Skill Badges Recommendation
* Fallback handling for API stability

---

## 🚀 Upcoming Features

* 📄 Automated Resume Parsing (PDF Extraction)
* 📊 Recruiter ATS Scoring System
* ✉️ Automated Email Notifications

---

## 👤 Author

**Your Name**
* GitHub: [https://github.com/bhardwajdev046](https://github.com/bhardwajdev046)
* LinkedIn: [https://linkedin.com/in/dev-bhardwaj-23338a294/](https://linkedin.com/in/dev-bhardwaj-23338a294/)

---

⭐ **If you found this project useful, consider giving it a star!**

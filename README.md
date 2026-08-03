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

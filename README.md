# 🚀 CampusFlow AI

## AI-Powered Student Grievance & Academic-Service Orchestration System

> **Turning campus problems into intelligent, trackable, and actionable solutions.**

CampusFlow AI is an AI-driven platform designed to streamline student grievances and academic-service requests through intelligent orchestration, structured workflows, and centralized communication.

Instead of students navigating multiple disconnected processes, CampusFlow AI brings requests into a unified system where they can be submitted, tracked, prioritized, and routed toward the appropriate resolution.

---

## Try the request classifier offline

The backend can ask Gemini to classify a student request. If no key is configured or the call fails, [the classifier](backend/app/services/ai/classifier.py) uses local keyword rules and marks the result with `fallback_used=True`. The rules assign a category, a department and a priority. Their fixed confidence values are heuristic scores.

Run the [offline tests](backend/tests/test_classifier.py) in a fresh Python environment from the project root.

```bash
cd backend
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

| Example | Expected local result | What it checks |
|---|---|---|
| Placement | Placement | The letters “ac” inside a longer word should never route a placement request to hostel maintenance. |
| I have feedback | General | The letters “fee” inside “feedback” should never trigger a finance request. |
| Urgent fee refund | HIGH | The local score is 0.85. |
| Fee emergency | CRITICAL | The 0.90 threshold takes precedence over HIGH. |

These are synthetic regression cases. They verify known routing and priority failures. They do not measure accuracy on real student requests or call the hosted model. A useful next benchmark would compare the local rules with the hosted classifier on a separate labelled set, including mixed requests and paraphrases.

---

## 🌟 Why CampusFlow AI?

Students often face difficulties when dealing with:

- 📢 Academic grievances
- 🏫 Campus service requests
- 👨‍🏫 Faculty or department-related issues
- 📋 Tracking the status of submitted requests
- 🔄 Following up with multiple departments
- ⏳ Delays caused by disconnected workflows

### Our Vision

> **One platform. One workflow. Smarter campus services.**

---

## ✨ Key Features

- 🤖 **AI-Assisted Intelligence** — Helps understand and process student requests.
- 🎫 **Smart Grievance Management** — Submit and track grievances through structured workflows.
- 🔄 **Service Orchestration** — Organizes and routes requests toward appropriate services.
- 📊 **Centralized Dashboard** — Provides a unified view of requests, statuses, and activities.
- 👥 **Role-Based Experience** — Supports different campus stakeholders and responsibilities.
- 🔐 **Secure Configuration** — Uses environment variables for sensitive credentials.
- 🗄️ **Structured Backend** — Handles APIs, application logic, data models, and services.

---

## 🧠 How It Works

**Submit → Understand → Route → Resolve → Track**

1. Student submits a grievance or service request.
2. CampusFlow AI processes and understands the request.
3. The request is classified and organized.
4. The workflow is routed toward the relevant department or service.
5. The request is processed toward resolution.
6. The student can track the progress.

---

## 🏗️ System Architecture

```text
                 ┌────────────────────┐
                 │      Students      │
                 └─────────┬──────────┘
                           │
                           ▼
                 ┌────────────────────┐
                 │   Frontend Web App │
                 │ React + TypeScript │
                 └─────────┬──────────┘
                           │
                           ▼
                 ┌────────────────────┐
                 │    Backend API     │
                 │      FastAPI       │
                 └─────────┬──────────┘
                           │
             ┌─────────────┼─────────────┐
             ▼             ▼             ▼
        Database      AI Services    Core Services
             │             │             │
             └─────────────┼─────────────┘
                           ▼
                  Campus Service Flow
```

## Technology stack

- React, TypeScript, Vite and Tailwind CSS for the frontend
- Python, FastAPI and SQLite for request handling and persistence
- Optional Gemini classification and a local keyword fallback

## Repository structure

```text
Campusflow-AI/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── database/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── config.py
│   │   └── main.py
│   │
│   ├── requirements.txt
│   └── seed.py
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.ts
│
├── .gitignore
└── README.md
```

### 🚀 CampusFlow AI Approach
```text
Student ➔ CampusFlow AI ➔ Understand Request ➔ Orchestrate Workflow ➔ Track Progress ➔ Resolution
```
# 💡 What Makes CampusFlow AI Different?

**CampusFlow AI is not designed simply as a chatbot.**  
The goal is to use AI as part of an end-to-end workflow.

## 🔄 Workflow Comparison

### ❌ Traditional Approach
```mermaid
graph TD
    A[Student] --> B[Find Department]
    B --> C[Submit Request]
    C --> D[Wait]
    D --> E[Follow Up]
    E --> F[Find Status]
    F --> G[Resolution]
```

### 🚀 CampusFlow AI Approach
```mermaid
graph TD
    A[Student] --> B[CampusFlow AI]
    B --> C[Understand Request]
    C --> D[Orchestrate Workflow]
    D --> E[Track Progress]
    E --> F[Resolution]
```
# 🤝 Team Philosophy

> **Ideas + Technology + Collaboration + Execution**

We believe meaningful technology is built when people combine different perspectives, skills, and ideas to solve real-world problems.

---

# 🔮 Future Scope

*   **🎙️ Voice-based grievance submission**
*   **🌐 Multilingual student support**
*   **📱 Dedicated mobile application**
*   **📈 Advanced administrative analytics**
*   **🔔 Intelligent notifications**
*   **🧠 Advanced AI-based classification**
*   **🔗 Integration with existing campus systems**
*   **📊 Predictive analysis of recurring campus issues**

---

# 🔐 Security

This repository is intended for development and demonstration purposes.

> ⚠️ **Critical Rule:** Never commit the following sensitive files or credentials to version control:
*   `.env` files
*   API Keys
*   Secret Keys
*   Passwords
*   Private Credentials

*Note: Always use `.env.example` as your configuration template.*

---

# 🌱 Our Vision

CampusFlow AI is more than a software prototype. 

Our goal is to explore how AI can become a practical layer between students and the complex systems they interact with every day.

*   **Build smarter campuses.**
*   **Simplify student experiences.**
*   **Turn problems into actionable workflows.**

---

# ⭐ Support the Project

If you find CampusFlow AI interesting, consider supporting us by taking these actions:

*   **⭐ Star** the repository
*   **🍴 Fork** the project
*   **💡 Share** new ideas
*   **🐛 Report** outstanding issues
*   **🤝 Contribute** high-impact improvements

---

# 👨‍💻 Lead Custodians

### 👤 Rahul Teja
*   **Role:** Team Lead & Developer
*   **Focus:** AI/ML • Full-Stack Development • Team Leadership

### 👤 Sudeeksha
*   **Role:** Lead Custodian
*   **Focus:** Project Development • Collaboration

### 👤 Prachetha
*   **Role:** Lead Custodian
*   **Focus:** Project Development • Collaboration

### 👤 Srujan
*   **Role:** Lead Custodian
*   **Focus:** Project Development • Collaboration

---

# 📜 License

This project is currently intended for educational, experimental, and demonstration purposes.


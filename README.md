# 🎯 PlacementPro — Placement Preparation Tracker

A full-featured, modern web application for CSE students to track their campus placement preparation. Built with Flask + SQLite + Chart.js.

---

## ✨ Features

| Feature | Description |
|---|---|
| **Dashboard** | Stats overview: total problems, difficulty split, streak, today's study hours |
| **DSA Problem Tracker** | Add/edit/delete problems with platform, topic, difficulty filters |
| **Study Hours Tracker** | Log daily hours per subject, weekly & monthly summaries |
| **Progress Analytics** | 5 interactive Chart.js charts (weekly, topic, difficulty, hours, platform) |
| **Streak System** | Auto-calculated current & longest study streak |
| **Goal Tracker** | Set targets, track progress with animated progress bars |
| **Responsive UI** | Dark theme, sidebar nav, mobile-ready |

---

## 🗂 Project Structure

```
placement_tracker/
├── app.py              # Flask routes & business logic
├── database.py         # SQLite init, seed data, db helpers
├── requirements.txt    # Python dependencies
├── instance/
│   └── placement.db    # SQLite database (auto-created)
├── static/
│   ├── css/style.css   # Full custom dark theme CSS
│   └── js/main.js      # Sidebar toggle, animations
└── templates/
    ├── base.html        # Layout: sidebar + topbar
    ├── dashboard.html   # Home dashboard
    ├── problems.html    # DSA problem list with filters
    ├── add_problem.html # Add new problem form
    ├── edit_problem.html# Edit problem form
    ├── study_hours.html # Log & view study hours
    ├── analytics.html   # Chart.js analytics page
    └── goals.html       # Goal setting & tracking
```

---

## 🗄 Database Schema

```sql
-- DSA Problems
CREATE TABLE problems (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    problem_name TEXT NOT NULL,
    platform     TEXT NOT NULL,   -- LeetCode, CodeChef, HackerRank, etc.
    difficulty   TEXT NOT NULL,   -- Easy, Medium, Hard
    topic        TEXT NOT NULL,   -- Array, Tree, DP, etc.
    date_solved  TEXT NOT NULL,   -- YYYY-MM-DD
    created_at   TEXT DEFAULT (datetime('now'))
);

-- Daily Study Hours
CREATE TABLE study_hours (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    study_date    TEXT NOT NULL UNIQUE,
    dsa           REAL DEFAULT 0,
    aptitude      REAL DEFAULT 0,
    python        REAL DEFAULT 0,
    core_subjects REAL DEFAULT 0,
    created_at    TEXT DEFAULT (datetime('now'))
);

-- Goals
CREATE TABLE goals (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT NOT NULL,
    target     INTEGER NOT NULL,
    current    INTEGER DEFAULT 0,
    category   TEXT DEFAULT 'General',
    created_at TEXT DEFAULT (datetime('now'))
);
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8+
- pip

### Steps

```bash
# 1. Clone / unzip the project
cd placement_tracker

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

Open your browser at **http://localhost:5000**

The SQLite database is auto-created with sample data on first run.

---

## 📊 API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Dashboard |
| `/problems` | GET | Problem list (supports `?topic=&difficulty=&search=`) |
| `/problems/add` | GET/POST | Add problem |
| `/problems/edit/<id>` | GET/POST | Edit problem |
| `/problems/delete/<id>` | POST | Delete problem |
| `/study-hours` | GET/POST | Study hours log |
| `/analytics` | GET | Analytics page |
| `/api/analytics` | GET | JSON data for charts |
| `/api/streak` | GET | Current & longest streak |
| `/goals` | GET/POST | Goals management |

---

## 🔧 Extending the App

- **Authentication**: Add Flask-Login + User model to support multiple students
- **Export**: Add CSV/PDF export of problems and study logs
- **Notifications**: Email/browser reminders for daily goals
- **Company Tracker**: Add a module to track applied companies and interview status
- **Deploy**: Use Gunicorn + Nginx on any Linux VPS, or deploy to Railway/Render

---

## 🛠 Tech Stack

- **Backend**: Python 3, Flask 3.0
- **Database**: SQLite (via Python's built-in `sqlite3`)
- **Frontend**: Vanilla HTML/CSS/JavaScript
- **Charts**: Chart.js 4.4
- **Fonts**: Inter + JetBrains Mono (Google Fonts)

---

## 👨‍💻 Author

Built as a final-year CSE placement preparation project. Resume-worthy full-stack project demonstrating Flask, SQLite, REST APIs, and data visualization skills.

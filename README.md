# EIS School Platform — Screening Assignment

A small piece of a school management platform for Euro International School, Sikar — built with Django REST Framework, PostgreSQL, and React. Covers importing messy real-world student marks data, cleaning it per defined rules, exposing it through a REST API, and applying corrections after the fact.

## Tech Stack

- **Backend:** Django
- **Database:** PostgreSQL
- **Frontend:** React (Vite)

## Project Structure

```
eis-school-platform/
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── config/              # Django project settings, urls
│   ├── students/             # App: models, serializers, views, import commands
│   │   └── management/commands/
│   │       ├── import_marks.py         # Cleans + imports students_marks.csv
│   │       └── apply_corrections.py    # Applies corrections.json via the API
│   └── data/
│       ├── students_marks.csv
│       └── corrections.json
├── frontend/
│   ├── src/
│   │   ├── api/client.js     # Axios instance pointing at the Django API
│   │   └── pages/             # StudentsList, StudentDetail, Summary
│   └── package.json
└── README.md
```

## Data Cleaning Rules

The import command applies the following rules while loading `students_marks.csv`:

| Rule | Behavior |
|---|---|
| Duplicates | Same `admission_no` + `subject` → kept once, higher mark wins if they disagree |
| Names | Trimmed, single-spaced, converted to Title Case |
| Absents | Blank marks stored as `null` (never `0`), excluded from totals/averages, shown as `"Absent"` |
| Dates | Normalized from mixed formats (`DD-MM-YYYY`, `DD-Mon-YY`, etc.) to `YYYY-MM-DD` |
| Averages | Mean of subjects actually taken, rounded to 1 decimal place |

## Database Schema

Two related tables, connected via foreign key:

**`Student`**
| Field | Type | Notes |
|---|---|---|
| admission_no | CharField | Unique, e.g. `EIS-1012` |
| name | CharField | Cleaned to Title Case |
| student_class | CharField | e.g. `6` |
| section | CharField | e.g. `A` |
| dob | DateField | Normalized `YYYY-MM-DD` |

**`Mark`**
| Field | Type | Notes |
|---|---|---|
| student | ForeignKey → Student | `related_name='marks'` |
| subject | CharField | One of: Maths, English, Science, Hindi, Social Science |
| marks_obtained | IntegerField (nullable) | `null` = Absent |

`unique_together = ('student', 'subject')` enforces one mark per subject per student at the database level.

Totals and averages are **never stored** — they're computed live on every request from the current `Mark` rows, so corrections are reflected immediately with no caching.

## Setup Instructions

### 0. Prerequisites
 
Make sure you have the following installed on your system before starting:
- **Python** — check with `python3 --version`
- **PostgreSQL** — check with `psql --version`
- **Node.js  and npm** — check with `node --version` and `npm --version`
- **Git** — check with `git --version`
### 1. Clone the repository
 
```bash
git clone https://github.com/Tanvi-Sharmaaa/eis-school-platform.git
cd eis-school-platform
```
 
### 2. Database
 
Create a PostgreSQL database:
```bash
psql -U postgres -h localhost
CREATE DATABASE eis_school;
\q
```
 
### 3. Backend
 
```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```
 
Create a `.env` file inside `backend/` (see `.env.example`):
```
DB_NAME=eis_school
DB_USER=postgres
DB_PASSWORD=your_password_here
DB_HOST=localhost
DB_PORT=5432
```
 
Run migrations:
```bash
python manage.py migrate
```
 
Import and clean the data (safe to re-run any time — it resets to a clean baseline before reloading):
```bash
python manage.py import_marks
```
 
Start the server:
```bash
python manage.py runserver
```
API available at `http://localhost:8000/api/`.
 
### 4. Apply corrections
 
With the server running, in a separate terminal:
```bash
python manage.py apply_corrections
```
This loops through `data/corrections.json` and submits each entry through the `POST /api/marks/corrections/` endpoint — invalid entries are rejected with a 400 and a specific error message, valid ones are applied immediately.
 
### 5. Frontend
 
In a separate terminal:
```bash
cd frontend
npm install
npm run dev
```
App available at `http://localhost:5173/`.
 

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/students/?search=<text>` | List students, case-insensitive substring search on name |
| GET | `/api/students/<admission_no>/` | Single student's full mark breakdown, total, average |
| GET | `/api/summary/` | Class average per subject + top student by total marks |
| POST | `/api/marks/corrections/` | Submit a correction: `{"admission_no", "subject", "marks"}` |

### Correction validation rules
- `admission_no` must exist → else `400`
- `subject` must be one of the 5 valid subjects → else `400`
- `marks` must be an integer between 0–100 → else `400`
- Valid corrections return `200` and overwrite the stored mark (including filling in a previously absent mark)

## Resetting to a clean state

Since some verification questions require the "before corrections" state, the import command is fully re-runnable:
```bash
python manage.py import_marks       # wipes and reloads clean baseline
python manage.py apply_corrections  # re-applies corrections.json
```


# KPRIET Intelligent Student Academic Monitoring & Support System

## What is included

- Futuristic animated KPRIET CSE interface
- Student, Professor and Administrator roles
- 60 demo students including the names requested by the project owner
- Course management (add/edit/delete)
- Student and professor profiles
- Enrollment workflow
- Advanced attendance screen with 75% threshold
- Basic marks: Quiz, Assignment, Midterm, Final
- Interactive assignments
- Animated timetable
- Academic Risk Center (transparent rule-based prototype)
- Notification Center
- Analytics Center + CSV export
- Audio-assisted mark entry using browser SpeechRecognition when supported
- Responsive desktop/tablet/mobile UI
- Browser localStorage for the instant demo
- Optional FastAPI + SQLite backend for real persistence

## Important curriculum note

The project is configured for **KPRIET B.E. Computer Science and Engineering, Regulations 2025, 1st Year / Semester 1**. KPRIET's official site lists the CSE program and Regulations 2025, and its Center for Academic Courses lists the R-2025 curriculum resources. The course cards in this prototype are marked as `core/demo` or `demo course` because the official R2025 PDF was not reliably retrievable during generation. Before a formal academic submission, verify the exact course codes/titles against the official R2025 CSE syllabus.

## Fastest way to open in Chrome

1. Open `frontend/index.html`.
2. Double-click it or right-click -> Open With -> Google Chrome.
3. Use Demo Student / Demo Professor / Demo Administrator.
4. Changes such as added courses, students, marks and assignments persist in the browser via localStorage.

## Run the real backend

Requires Python 3.10+.

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
uvicorn main:app --reload
```

Then open http://127.0.0.1:8000

Demo credentials:
- Student: dipu@kpriet.ac.in / demo123
- Professor: priya@kpriet.ac.in / demo123
- Administrator: admin@kpriet.ac.in / demo123

The backend stores users, courses, marks, assignments, attendance-ready tables and notifications in SQLite (`kpriet.db`). The frontend currently has a localStorage-first demo so it can also be opened directly without a server.

## Sources used for institutional context

- KPRIET CSE department page: https://www.kpriet.ac.in/computer-science-engineering
- KPRIET Center for Academic Courses: https://www.kpriet.ac.in/student-services/cfac
- KPRIET R2025 CSE curriculum resource: https://www.kpriet.ac.in/pdf/cfac/curriculum%20and%20syllabi/R2025_CS.pdf

This is a project prototype and is not an official KPRIET information system.

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from passlib.context import CryptContext
import sqlite3, os
from pathlib import Path

BASE = Path(__file__).resolve().parent
DB = BASE / "kpriet.db"
pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")

app = FastAPI(title="KPRIET Academic Intelligence API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

def db():
    c=sqlite3.connect(DB)
    c.row_factory=sqlite3.Row
    return c

def init():
    c=db()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS users(
      id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
      password_hash TEXT NOT NULL, role TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS courses(
      id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT UNIQUE NOT NULL, name TEXT NOT NULL,
      credits INTEGER NOT NULL, professor TEXT, room TEXT, semester INTEGER DEFAULT 1);
    CREATE TABLE IF NOT EXISTS attendance(
      id INTEGER PRIMARY KEY AUTOINCREMENT, student_email TEXT, course_code TEXT,
      class_date TEXT, status TEXT);
    CREATE TABLE IF NOT EXISTS marks(
      id INTEGER PRIMARY KEY AUTOINCREMENT, student_email TEXT, course_code TEXT,
      assessment TEXT, score REAL, maximum REAL, mark_date TEXT);
    CREATE TABLE IF NOT EXISTS assignments(
      id INTEGER PRIMARY KEY AUTOINCREMENT, course_code TEXT, title TEXT, due_date TEXT,
      maximum REAL, status TEXT DEFAULT 'Active');
    CREATE TABLE IF NOT EXISTS notifications(
      id INTEGER PRIMARY KEY AUTOINCREMENT, user_email TEXT, kind TEXT, title TEXT,
      message TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP, is_read INTEGER DEFAULT 0);
    """)
    demo=[
      ("Dipu Kumar Kushwaha","dipu@kpriet.ac.in","demo123","student"),
      ("Dr. Priya V","priya@kpriet.ac.in","demo123","professor"),
      ("Administrator","admin@kpriet.ac.in","demo123","admin")]
    for name,email,pw,role in demo:
        try:c.execute("INSERT INTO users(name,email,password_hash,role) VALUES(?,?,?,?)",(name,email,pwd.hash(pw),role))
        except sqlite3.IntegrityError:pass
    c.commit();c.close()
init()

class Login(BaseModel): email:str; password:str
class CourseIn(BaseModel): code:str; name:str; credits:int; professor:str=""; room:str=""; semester:int=1
class MarkIn(BaseModel): student_email:str; course_code:str; assessment:str; score:float; maximum:float; mark_date:str
class AssignmentIn(BaseModel): course_code:str; title:str; due_date:str; maximum:float

@app.get("/api/health")
def health(): return {"ok":True,"service":"KPRIET Academic Intelligence API"}

@app.post("/api/login")
def login(x:Login):
    c=db();u=c.execute("SELECT * FROM users WHERE email=?",(x.email,)).fetchone();c.close()
    if not u or not pwd.verify(x.password,u["password_hash"]): raise HTTPException(401,"Invalid credentials")
    return {"id":u["id"],"name":u["name"],"email":u["email"],"role":u["role"]}

@app.get("/api/courses")
def courses():
    c=db();rows=[dict(x) for x in c.execute("SELECT * FROM courses ORDER BY code")];c.close();return rows

@app.post("/api/courses")
def add_course(x:CourseIn):
    c=db()
    try:
        c.execute("INSERT INTO courses(code,name,credits,professor,room,semester) VALUES(?,?,?,?,?,?)",
                  (x.code,x.name,x.credits,x.professor,x.room,x.semester));c.commit()
    except sqlite3.IntegrityError: raise HTTPException(409,"Course code already exists")
    finally:c.close()
    return {"ok":True}

@app.get("/api/marks")
def marks():
    c=db();rows=[dict(x) for x in c.execute("SELECT * FROM marks ORDER BY id DESC")];c.close();return rows

@app.post("/api/marks")
def add_mark(x:MarkIn):
    if x.maximum<=0 or x.score<0 or x.score>x.maximum: raise HTTPException(400,"Invalid score")
    c=db();c.execute("""INSERT INTO marks(student_email,course_code,assessment,score,maximum,mark_date)
                        VALUES(?,?,?,?,?,?)""",(x.student_email,x.course_code,x.assessment,x.score,x.maximum,x.mark_date))
    c.execute("""INSERT INTO notifications(user_email,kind,title,message) VALUES(?,?,?,?,?)""",
              (x.student_email,"info","New marks published",f"{x.assessment} for {x.course_code}: {x.score}/{x.maximum}"))
    c.commit();c.close();return {"ok":True}

@app.get("/api/assignments")
def assignments():
    c=db();rows=[dict(x) for x in c.execute("SELECT * FROM assignments ORDER BY due_date")];c.close();return rows

@app.post("/api/assignments")
def add_assignment(x:AssignmentIn):
    c=db();c.execute("INSERT INTO assignments(course_code,title,due_date,maximum) VALUES(?,?,?,?)",
                     (x.course_code,x.title,x.due_date,x.maximum));c.commit();c.close();return {"ok":True}

@app.get("/api/notifications/{email}")
def notifications(email:str):
    c=db();rows=[dict(x) for x in c.execute("SELECT * FROM notifications WHERE user_email=? ORDER BY id DESC",(email,))];c.close();return rows

# Serve the same animated frontend from the backend.
frontend = BASE.parent / "frontend"
if frontend.exists():
    app.mount("/", StaticFiles(directory=frontend, html=True), name="frontend")

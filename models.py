"""数据库模型 — SQLite"""

import sqlite3
from datetime import datetime

DB_PATH = 'grades.db'


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.executescript('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            class_name TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id TEXT UNIQUE NOT NULL,
            course_name TEXT NOT NULL,
            credit REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS grades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            score REAL NOT NULL CHECK(score >= 0 AND score <= 100),
            exam_type TEXT DEFAULT '期末考试',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
            FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
            UNIQUE(student_id, course_id)
        );
    ''')
    conn.commit()
    conn.close()


# ====== 学生 ======
def get_all_students():
    db = get_db()
    rows = db.execute('SELECT * FROM students ORDER BY student_id').fetchall()
    db.close()
    return rows


def add_student(student_id, name, class_name=''):
    db = get_db()
    db.execute('INSERT INTO students (student_id, name, class_name) VALUES (?, ?, ?)',
               (student_id, name, class_name))
    db.commit()
    db.close()


def update_student(id, student_id, name, class_name=''):
    db = get_db()
    db.execute('UPDATE students SET student_id=?, name=?, class_name=? WHERE id=?',
               (student_id, name, class_name, id))
    db.commit()
    db.close()


def delete_student(id):
    db = get_db()
    db.execute('DELETE FROM students WHERE id=?', (id,))
    db.commit()
    db.close()


# ====== 课程 ======
def get_all_courses():
    db = get_db()
    rows = db.execute('SELECT * FROM courses ORDER BY course_id').fetchall()
    db.close()
    return rows


def add_course(course_id, course_name, credit=0):
    db = get_db()
    db.execute('INSERT INTO courses (course_id, course_name, credit) VALUES (?, ?, ?)',
               (course_id, course_name, credit))
    db.commit()
    db.close()


def update_course(id, course_id, course_name, credit=0):
    db = get_db()
    db.execute('UPDATE courses SET course_id=?, course_name=?, credit=? WHERE id=?',
               (course_id, course_name, credit, id))
    db.commit()
    db.close()


def delete_course(id):
    db = get_db()
    db.execute('DELETE FROM courses WHERE id=?', (id,))
    db.commit()
    db.close()


# ====== 成绩 ======
def get_all_grades():
    db = get_db()
    rows = db.execute('''
        SELECT g.id, g.score, g.exam_type, g.created_at,
               s.student_id, s.name as student_name, s.class_name,
               c.course_id as course_code, c.course_name, c.credit
        FROM grades g
        JOIN students s ON g.student_id = s.id
        JOIN courses c ON g.course_id = c.id
        ORDER BY s.student_id, c.course_id
    ''').fetchall()
    db.close()
    return rows


def add_grade(student_db_id, course_db_id, score, exam_type='期末考试'):
    db = get_db()
    db.execute('INSERT OR REPLACE INTO grades (student_id, course_id, score, exam_type) VALUES (?, ?, ?, ?)',
               (student_db_id, course_db_id, score, exam_type))
    db.commit()
    db.close()


def update_grade(id, score, exam_type='期末考试'):
    db = get_db()
    db.execute('UPDATE grades SET score=?, exam_type=? WHERE id=?', (score, exam_type, id))
    db.commit()
    db.close()


def delete_grade(id):
    db = get_db()
    db.execute('DELETE FROM grades WHERE id=?', (id,))
    db.commit()
    db.close()


# ====== 统计 ======
def get_stats_by_student():
    db = get_db()
    rows = db.execute('''
        SELECT s.student_id, s.name, s.class_name,
               ROUND(AVG(g.score), 1) as avg_score,
               COUNT(g.id) as course_count,
               MAX(g.score) as max_score,
               MIN(g.score) as min_score
        FROM students s
        LEFT JOIN grades g ON s.id = g.student_id
        GROUP BY s.id
        ORDER BY avg_score DESC
    ''').fetchall()
    db.close()
    return rows


def get_stats_by_course():
    db = get_db()
    rows = db.execute('''
        SELECT c.course_id, c.course_name,
               ROUND(AVG(g.score), 1) as avg_score,
               COUNT(g.id) as student_count,
               MAX(g.score) as max_score,
               MIN(g.score) as min_score,
               ROUND(SUM(CASE WHEN g.score >= 90 THEN 1 ELSE 0 END) * 100.0 / COUNT(g.id), 1) as excellent_rate,
               ROUND(SUM(CASE WHEN g.score < 60 THEN 1 ELSE 0 END) * 100.0 / COUNT(g.id), 1) as fail_rate
        FROM courses c
        LEFT JOIN grades g ON c.id = g.course_id
        GROUP BY c.id
        ORDER BY c.course_id
    ''').fetchall()
    db.close()
    return rows


def get_score_distribution():
    """各分数段人数统计"""
    db = get_db()
    rows = db.execute('''
        SELECT
            SUM(CASE WHEN score >= 90 THEN 1 ELSE 0 END) as excellent,
            SUM(CASE WHEN score >= 80 AND score < 90 THEN 1 ELSE 0 END) as good,
            SUM(CASE WHEN score >= 70 AND score < 80 THEN 1 ELSE 0 END) as medium,
            SUM(CASE WHEN score >= 60 AND score < 70 THEN 1 ELSE 0 END) as pass,
            SUM(CASE WHEN score < 60 THEN 1 ELSE 0 END) as fail
        FROM grades
    ''').fetchone()
    db.close()
    return rows


def get_total_counts():
    db = get_db()
    students = db.execute('SELECT COUNT(*) as n FROM students').fetchone()['n']
    courses = db.execute('SELECT COUNT(*) as n FROM courses').fetchone()['n']
    grades = db.execute('SELECT COUNT(*) as n FROM grades').fetchone()['n']
    db.close()
    return students, courses, grades

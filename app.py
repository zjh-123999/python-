"""Flask 成绩管理系统 — 主应用"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import models

app = Flask(__name__)
app.secret_key = 'grade_management_secret_key_2024'


# ==================== 首页仪表盘 ====================
@app.route('/')
def index():
    students, courses, grades = models.get_total_counts()
    dist = dict(models.get_score_distribution())
    top = models.get_stats_by_student()[:5]
    return render_template('index.html',
                           students=students, courses=courses, grades=grades,
                           dist=dist, top=top)


# ==================== 学生管理 ====================
@app.route('/students')
def students():
    all_students = models.get_all_students()
    return render_template('students.html', students=all_students)


@app.route('/students/add', methods=['POST'])
def add_student():
    try:
        models.add_student(
            request.form['student_id'],
            request.form['name'],
            request.form.get('class_name', '')
        )
        flash('学生添加成功', 'success')
    except Exception as e:
        flash(f'添加失败: {e}', 'danger')
    return redirect(url_for('students'))


@app.route('/students/edit/<int:id>', methods=['POST'])
def edit_student(id):
    try:
        models.update_student(
            id,
            request.form['student_id'],
            request.form['name'],
            request.form.get('class_name', '')
        )
        flash('学生信息更新成功', 'success')
    except Exception as e:
        flash(f'更新失败: {e}', 'danger')
    return redirect(url_for('students'))


@app.route('/students/delete/<int:id>', methods=['POST'])
def delete_student(id):
    try:
        models.delete_student(id)
        flash('学生已删除', 'success')
    except Exception as e:
        flash(f'删除失败: {e}', 'danger')
    return redirect(url_for('students'))


# ==================== 课程管理 ====================
@app.route('/courses')
def courses():
    all_courses = models.get_all_courses()
    return render_template('courses.html', courses=all_courses)


@app.route('/courses/add', methods=['POST'])
def add_course():
    try:
        models.add_course(
            request.form['course_id'],
            request.form['course_name'],
            float(request.form.get('credit', 0))
        )
        flash('课程添加成功', 'success')
    except Exception as e:
        flash(f'添加失败: {e}', 'danger')
    return redirect(url_for('courses'))


@app.route('/courses/edit/<int:id>', methods=['POST'])
def edit_course(id):
    try:
        models.update_course(
            id,
            request.form['course_id'],
            request.form['course_name'],
            float(request.form.get('credit', 0))
        )
        flash('课程更新成功', 'success')
    except Exception as e:
        flash(f'更新失败: {e}', 'danger')
    return redirect(url_for('courses'))


@app.route('/courses/delete/<int:id>', methods=['POST'])
def delete_course(id):
    try:
        models.delete_course(id)
        flash('课程已删除', 'success')
    except Exception as e:
        flash(f'删除失败: {e}', 'danger')
    return redirect(url_for('courses'))


# ==================== 成绩管理 ====================
@app.route('/grades')
def grades():
    all_students = models.get_all_students()
    all_courses = models.get_all_courses()
    all_grades = models.get_all_grades()
    return render_template('grades.html',
                           students=all_students, courses=all_courses,
                           grades=all_grades)


@app.route('/grades/add', methods=['POST'])
def add_grade():
    try:
        models.add_grade(
            int(request.form['student_db_id']),
            int(request.form['course_db_id']),
            float(request.form['score']),
            request.form.get('exam_type', '期末考试')
        )
        flash('成绩录入成功', 'success')
    except Exception as e:
        flash(f'录入失败: {e}', 'danger')
    return redirect(url_for('grades'))


@app.route('/grades/edit/<int:id>', methods=['POST'])
def edit_grade(id):
    try:
        models.update_grade(
            id,
            float(request.form['score']),
            request.form.get('exam_type', '期末考试')
        )
        flash('成绩更新成功', 'success')
    except Exception as e:
        flash(f'更新失败: {e}', 'danger')
    return redirect(url_for('grades'))


@app.route('/grades/delete/<int:id>', methods=['POST'])
def delete_grade(id):
    try:
        models.delete_grade(id)
        flash('成绩已删除', 'success')
    except Exception as e:
        flash(f'删除失败: {e}', 'danger')
    return redirect(url_for('grades'))


# ==================== 统计分析 ====================
@app.route('/stats')
def stats():
    by_student = models.get_stats_by_student()
    by_course = [dict(row) for row in models.get_stats_by_course()]
    dist = dict(models.get_score_distribution())
    return render_template('stats.html',
                           by_student=by_student, by_course=by_course, dist=dist)


# ==================== API ====================
@app.route('/api/stats/student')
def api_student_stats():
    data = models.get_stats_by_student()
    return jsonify([dict(row) for row in data])


@app.route('/api/stats/course')
def api_course_stats():
    data = models.get_stats_by_course()
    return jsonify([dict(row) for row in data])


@app.route('/api/stats/distribution')
def api_distribution():
    row = models.get_score_distribution()
    return jsonify(dict(row))


if __name__ == '__main__':
    models.init_db()
    app.run(debug=True, port=5000)

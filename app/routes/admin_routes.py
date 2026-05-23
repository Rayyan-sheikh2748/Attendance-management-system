from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from app import db
from app.models import Department, Subject, Teacher, Student

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    from functools import wraps

    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not current_user.get_id().startswith('admin:'):
            flash('Admin access required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)

    return decorated


@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    stats = {
        'departments': Department.query.count(),
        'teachers': Teacher.query.count(),
        'students': Student.query.count(),
        'subjects': Subject.query.count(),
    }
    return render_template('admin/dashboard.html', stats=stats)


@admin_bp.route('/departments', methods=['GET', 'POST'])
@admin_required
def departments():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        if name and not Department.query.filter_by(name=name).first():
            db.session.add(Department(name=name))
            db.session.commit()
            flash(f'Department "{name}" added.', 'success')
        else:
            flash('Department already exists or name is empty.', 'warning')
    return render_template('admin/departments.html', departments=Department.query.all())


@admin_bp.route('/teachers', methods=['GET', 'POST'])
@admin_required
def teachers():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        dept_id = request.form.get('department_id', type=int)
        password = request.form.get('password', '')
        if name and email and dept_id and password:
            if not Teacher.query.filter_by(email=email).first():
                t = Teacher(name=name, email=email, department_id=dept_id)
                t.set_password(password)
                db.session.add(t)
                db.session.commit()
                flash('Teacher created.', 'success')
            else:
                flash('Email already registered.', 'warning')
    return render_template(
        'admin/teachers.html',
        teachers=Teacher.query.all(),
        departments=Department.query.all(),
    )


@admin_bp.route('/students', methods=['GET', 'POST'])
@admin_required
def students():
    if request.method == 'POST':
        roll = request.form.get('roll_number', '').strip()
        name = request.form.get('name', '').strip()
        dept_id = request.form.get('department_id', type=int)
        email = request.form.get('email', '').strip() or None
        if roll and name and dept_id:
            if not Student.query.filter_by(roll_number=roll).first():
                db.session.add(Student(roll_number=roll, name=name, email=email, department_id=dept_id))
                db.session.commit()
                flash('Student added.', 'success')
            else:
                flash('Roll number already exists.', 'warning')
    return render_template(
        'admin/students.html',
        students=Student.query.all(),
        departments=Department.query.all(),
    )


@admin_bp.route('/subjects', methods=['GET', 'POST'])
@admin_required
def subjects():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        dept_id = request.form.get('department_id', type=int)
        teacher_id = request.form.get('teacher_id', type=int) or None
        if name and dept_id:
            db.session.add(Subject(name=name, department_id=dept_id, teacher_id=teacher_id))
            db.session.commit()
            flash('Subject added.', 'success')
    return render_template(
        'admin/subjects.html',
        subjects=Subject.query.all(),
        departments=Department.query.all(),
        teachers=Teacher.query.all(),
    )

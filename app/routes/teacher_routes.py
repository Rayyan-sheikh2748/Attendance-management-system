import os
from datetime import date

from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from app import db
from app.models import Subject, Student, AttendanceSession, AttendanceRecord
from app.utils.face_utils import FACE_RECOGNITION_AVAILABLE, encode_face_from_image, match_face

teacher_bp = Blueprint('teacher', __name__)


def teacher_required(f):
    from functools import wraps

    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not current_user.get_id().startswith('teacher:'):
            flash('Teacher access required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)

    return decorated


@teacher_bp.route('/dashboard')
@teacher_required
def dashboard():
    subjects = Subject.query.filter_by(teacher_id=current_user.id).all()
    sessions = AttendanceSession.query.filter_by(teacher_id=current_user.id).order_by(
        AttendanceSession.created_at.desc()
    ).limit(10).all()
    return render_template(
        'teacher/dashboard.html',
        subjects=subjects,
        sessions=sessions,
        face_available=FACE_RECOGNITION_AVAILABLE,
    )


@teacher_bp.route('/attendance/<int:subject_id>', methods=['GET', 'POST'])
@teacher_required
def take_attendance(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    if subject.teacher_id != current_user.id:
        flash('You are not assigned to this subject.', 'danger')
        return redirect(url_for('teacher.dashboard'))

    students = Student.query.filter_by(department_id=subject.department_id).all()
    session = AttendanceSession.query.filter_by(
        subject_id=subject.id,
        teacher_id=current_user.id,
        session_date=date.today(),
    ).first()

    if request.method == 'POST':
        if not session:
            session = AttendanceSession(
                subject_id=subject.id,
                teacher_id=current_user.id,
                session_date=date.today(),
            )
            db.session.add(session)
            db.session.flush()

        present_ids = {int(sid) for sid in request.form.getlist('present')}
        for student in students:
            record = AttendanceRecord.query.filter_by(
                session_id=session.id, student_id=student.id
            ).first()
            status = 'present' if student.id in present_ids else 'absent'
            if record:
                record.status = status
            else:
                db.session.add(
                    AttendanceRecord(session_id=session.id, student_id=student.id, status=status)
                )
        db.session.commit()
        flash('Attendance saved.', 'success')
        return redirect(url_for('teacher.take_attendance', subject_id=subject_id))

    present_ids = set()
    if session:
        present_ids = {
            r.student_id
            for r in AttendanceRecord.query.filter_by(session_id=session.id, status='present').all()
        }

    return render_template(
        'teacher/attendance.html',
        subject=subject,
        students=students,
        present_ids=present_ids,
        session=session,
    )


@teacher_bp.route('/students/<int:student_id>/register-face', methods=['POST'])
@teacher_required
def register_face(student_id):
    student = Student.query.get_or_404(student_id)
    file = request.files.get('photo')
    if not file or not file.filename:
        flash('Please upload a photo.', 'warning')
        return redirect(request.referrer or url_for('teacher.dashboard'))

    upload_dir = os.path.join(current_app.instance_path, 'uploads')
    os.makedirs(upload_dir, exist_ok=True)
    filename = secure_filename(f'{student.roll_number}_{file.filename}')
    path = os.path.join(upload_dir, filename)
    file.save(path)

    encoding, error = encode_face_from_image(path)
    if error:
        flash(error, 'warning')
    elif encoding:
        student.set_face_encoding(encoding)
        db.session.commit()
        flash(f'Face registered for {student.name}.', 'success')
    try:
        os.remove(path)
    except OSError:
        pass

    return redirect(request.referrer or url_for('teacher.dashboard'))

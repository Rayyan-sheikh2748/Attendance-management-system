from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user

from app import db
from app.models import Admin, Teacher

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        role = request.form.get('role', 'admin')
        if role == 'admin':
            user = Admin.query.filter_by(username=request.form.get('username', '').strip()).first()
            if user and user.check_password(request.form.get('password', '')):
                login_user(user)
                return redirect(url_for('admin.dashboard'))
        else:
            user = Teacher.query.filter_by(email=request.form.get('email', '').strip()).first()
            if user and user.check_password(request.form.get('password', '')):
                login_user(user)
                return redirect(url_for('teacher.dashboard'))
        flash('Invalid credentials.', 'danger')

    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))

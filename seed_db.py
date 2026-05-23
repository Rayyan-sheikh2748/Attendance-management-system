import os
from app import create_app, db, bcrypt
from app.models import Admin, Department, Subject, Teacher

def seed():
    app = create_app()
    with app.app_context():
        # Create database tables
        db.create_all()

        # 1. Create Departments
        depts = ['Computer Science', 'Information Technology', 'Electronics', 'Mechanical']
        for name in depts:
            if not Department.query.filter_by(name=name).first():
                db.session.add(Department(name=name))
        db.session.commit()
        print("[INFO] Departments seeded.")

        # 2. Create Default Admin
        if not Admin.query.filter_by(username='admin').first():
            admin = Admin(username='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("[INFO] Default admin created (admin/admin123).")

        # 3. Create a Test Teacher
        cs_dept = Department.query.filter_by(name='Computer Science').first()
        if not Teacher.query.filter_by(email='teacher@test.com').first():
            teacher = Teacher(
                name='Dr. Smith',
                email='teacher@test.com',
                department_id=cs_dept.id
            )
            teacher.set_password('teacher123')
            db.session.add(teacher)
            db.session.commit()
            print("[INFO] Test teacher created (teacher@test.com/teacher123).")

        # 4. Create Subjects for CS Dept
        teacher = Teacher.query.filter_by(email='teacher@test.com').first()
        subjects = ['Artificial Intelligence', 'Data Structures', 'Database Systems', 'Software Engineering']
        for sub_name in subjects:
            if not Subject.query.filter_by(name=sub_name).first():
                db.session.add(
                    Subject(name=sub_name, department_id=cs_dept.id, teacher_id=teacher.id if teacher else None)
                )
        db.session.commit()
        print("[INFO] Subjects seeded for CS department.")

        print("\n[SUCCESS] Database seeded successfully!")

if __name__ == "__main__":
    seed()

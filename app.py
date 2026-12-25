import os
from flask import flash, url_for
from flask import redirect
from flask import Flask
from flask import Flask,request,render_template
from flask_login import LoginManager
from flask_login import login_required, login_user ,logout_user
from model import db, User
from model import Course , Examination,ExaminationRubric,ExaminerProfile,ExaminationSlot,Booking,SystemSetting,ExaminerAssignment,Evaluation,ExaminerProfile
from werkzeug.security import check_password_hash
from werkzeug.security import generate_password_hash
from flask_login import current_user
from datetime import datetime, timedelta

app = Flask(__name__)
app.config["SECRET_KEY"]= os.environ.get("SECRET_KEY","emp-development.secret")
app.config["SQLALCHEMY_DATABASE_URI"]= "sqlite:///emp.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"]= False
db.init_app(app)
login_manager=LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User,int(user_id))
from werkzeug.security import generate_password_hash
def create_admin():
    admin = User.query.filter_by(Role="Admin").first()
    if admin:
        admin.Password_hash = generate_password_hash("admin2007")
        admin.Email = "admin@gmail.com"
        admin.Role = "Admin"
    else:
        admin = User(
            Name="Administrator",
            Email="admin@gmail.com",
            Password_hash=generate_password_hash("admin2007"),
            Role="Admin",
            Account_Status="Approved"
        )
        db.session.add(admin)
    db.session.commit()
    print("ADMIN PASSWORD UPDATED")
with app.app_context():
    db.create_all()
    setting=SystemSetting.query.first()

    if setting is None:
        setting = SystemSetting(
            examiner_slot_creation=False,
            student_slot_booking=False
        )
        db.session.add(setting)
        db.session.commit()
    create_admin()
@app.route("/")
def welcome():
    return render_template("welcome.html")
@app.route('/login', methods=["GET", "POST"])
def login():

    if request.method == "GET":
        return render_template('Login.html')
    Email = request.form.get('Email')
    Password = request.form.get("Password")
    user = User.query.filter_by(Email=Email).first()
    if user and user.Password_hash:
        if check_password_hash(user.Password_hash, Password):

            if user.Account_Status != "Approved":
                flash("Your account is not active. Contact Admin.", "danger")
                return redirect(url_for("login"))

            if user.Role == "Examiner":
                examiner = ExaminerProfile.query.filter_by(
                    user_id=user.user_id
                ).first()
                if not examiner or examiner.approval_status != "Approved":
                    flash("Your examiner account is not approved by Admin.", "danger")
                    return redirect(url_for("login"))
            login_user(user)
            if user.Role == "Admin":
                return redirect(url_for("Admindashboard"))
            elif user.Role == "Examiner":
                return redirect(url_for("examiner_dashboard"))
            elif user.Role == "Student":
                return redirect(url_for("student_dashboard"))
    flash("Invalid email or password.", "danger")
    return redirect(url_for("login"))
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        Name = request.form.get("Name")
        Email = request.form.get("Email")
        Password = request.form.get("Password")
        Role = request.form.get("Role")
        if Role not in ["Student", "Examiner"]:#only student and examiner
            flash("Please select a valid role.", "danger")
            return redirect(url_for("register"))
        existing_user = User.query.filter_by(Email=Email).first()
        if existing_user:
            flash("Email already registered.", "danger")
            return redirect(url_for("register"))
        user = User(
            Name=Name,
            Email=Email,
            Password_hash=generate_password_hash(Password),
            Role=Role
        )
        db.session.add(user)
        db.session.commit()
        if Role == "Examiner":
            examiner_profile = ExaminerProfile(
                user_id=user.user_id,
                approval_status="Pending"
            )
            db.session.add(examiner_profile)
            db.session.commit()
        flash("Registration successful! Please login.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")
@app.route("/admin_dashboard")
@login_required
def Admindashboard():
    if current_user.Role != "Admin":
        flash("Access denied! Admin only.", "danger")
        return redirect(url_for("login"))
    total_courses = Course.query.count()
    total_examinations = Examination.query.count()
    total_examiners = ExaminerProfile.query.count()
    total_student = User.query.filter_by(Role="Student").count()
    total_Examinations_slot = ExaminationSlot.query.count()
    total_bookings = Booking.query.count()
    return render_template(
        "admin/Admindashboard.html",
        total_courses=total_courses,
        total_examinations=total_examinations,
        total_examiners=total_examiners,
        total_student=total_student,
        total_Examinations_slot=total_Examinations_slot,
        total_bookings=total_bookings
    )
@app.route("/add_courses", methods=["GET", "POST"])
@login_required
def add_courses():
    if current_user.Role != "Admin":
        flash("Only admin can access this page.", "danger")
        return redirect(url_for("login"))
    if request.method == "POST":
        course_id = request.form.get("course_id", "").strip()
        course_code = request.form.get("course_code", "").strip()
        course_name = request.form.get("course_name", "").strip()
        if not course_code or not course_name:
            flash("Course code and name are required", "danger")
            return redirect(url_for("add_courses"))
        course = Course(
            course_id=course_id,
            course_name=course_name,
            course_code=course_code,
            created_by_admin_id=current_user.user_id
        )
        db.session.add(course)
        db.session.commit()
        flash("Course added successfully", "success")
        return redirect(url_for("view_course"))
    return render_template("admin/Add_course.html")
@app.route("/view_course", methods=["GET", "POST"])
@login_required
def view_course():
    if current_user.Role != "Admin":
        flash("Only admin can view this page.", "danger")
        return redirect(url_for("login"))
    courses = Course.query.all()
    return render_template("admin/View_courses.html", courses=courses)
@app.route('/edit_course/<int:course_id>', methods=['GET', 'POST'])
@login_required
def edit_course(course_id):
    if current_user.Role != "Admin":
        flash("Only admin can edit courses.", "danger")
        return redirect(url_for("login"))
    course = Course.query.get_or_404(course_id)
    if request.method == 'POST':
        course_code = request.form.get('course_code')
        course_name = request.form.get('course_name')
        description = request.form.get('description')
        status = request.form.get('status')
        if not course_code or not course_name:
            flash("Course code and course name are required.", "danger")
            return render_template('admin/Edit_Course.html', course=course)
        existing_course = Course.query.filter_by(
            course_code=course_code
        ).first()
        if existing_course and existing_course.course_id != course_id:
            flash("This course code already exists.", "danger")
            return render_template('admin/Edit_Course.html', course=course)
        course.course_code = course_code
        course.course_name = course_name
        course.description = description
        course.status = status
        db.session.commit()
        flash("Course updated successfully!", "success")
        return redirect(url_for('view_course'))
    return render_template('admin/Edit_Course.html', course=course)
@app.route('/delete_course/<int:course_id>', methods=['POST'])
@login_required
def delete_course(course_id):
    if current_user.Role != "Admin":
        flash("Only admin can delete courses.", "danger")
        return redirect(url_for("login"))
    course = Course.query.get_or_404(course_id)
    if course.examination:
        flash("Cannot delete course because examinations are linked.", "danger")
        return redirect(url_for('view_course'))
    db.session.delete(course)
    db.session.commit()
    flash("Course deleted successfully!", "success")
    return redirect(url_for('view_course'))
@app.route("/add_examination", methods=["GET", "POST"])
@login_required
def add_examination():
    if current_user.Role != "Admin":
        flash("Only admin can add examinations.", "danger")
        return redirect(url_for("login"))
    courses = Course.query.all()
    if request.method == "POST":
        title = request.form.get("title")
        course_id = request.form.get("course_id")
        examination_date = request.form.get("examination_date")
        examination_time = request.form.get("examination_time")
        duration = request.form.get("duration")
        location = request.form.get("location")
        max_marks = request.form.get("max_marks")
        status = request.form.get("status")
        registration_deadline = request.form.get("registration_deadline")
        evaluation_deadline = request.form.get("evaluation_deadline")
        if (title and course_id and examination_date and
            examination_time and duration and location and
            max_marks and status and registration_deadline and
            evaluation_deadline):
            course = Course.query.get(course_id)
            if course is None:
                flash("Please select a valid course.", "danger")
                return redirect(url_for("add_examination"))
            registration_deadline = datetime.strptime(
                registration_deadline, "%Y-%m-%dT%H:%M"
            )
            evaluation_deadline = datetime.strptime(
                evaluation_deadline, "%Y-%m-%dT%H:%M"
            )
            if evaluation_deadline < registration_deadline:
                flash("Evaluation deadline cannot be before registration deadline!", "danger")
                return redirect(url_for("add_examination"))
            examination = Examination(
                title=title,
                course_id=int(course_id),
                examination_date=datetime.strptime(
                    examination_date, "%Y-%m-%d"
                ),
                examination_time=datetime.strptime(
                    examination_time, "%H:%M"
                ).time(),
                duration=timedelta(minutes=int(duration)),
                location=location,
                max_marks=float(max_marks),
                status=status,
                registration_deadline=registration_deadline,
                evaluation_deadline=evaluation_deadline
            )
            db.session.add(examination)
            db.session.commit()
            flash("Examination added successfully!", "success")
            return redirect(url_for("view_examinations"))
        else:
            flash("Please fill all the fields.", "danger")
    return render_template("admin/Add_Examination.html", courses=courses)
@app.route("/view_examinations")
@login_required
def view_examinations():
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    search = request.args.get("search", "").strip()
    query = Examination.query
    if search:
        if search.isdigit():
            query = query.filter(
                db.or_(
                    Examination.examination_id == int(search),
                    Examination.title.ilike(f"%{search}%")
                )
            )
        else:
            query = query.filter(
                Examination.title.ilike(f"%{search}%")
            )
    examinations = query.all()
    return render_template(
        "admin/View_Examination.html",
        examinations=examinations,
        search=search
    )
@app.route("/assign_examiner", methods=["GET", "POST"])
@login_required
def assign_examiner():
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    examinations = Examination.query.all()
    examiners = ExaminerProfile.query.join(
        User,
        ExaminerProfile.user_id == User.user_id
    ).filter(
        ExaminerProfile.approval_status == "Approved",
        User.Account_Status == "Approved"
    ).all()
    if request.method == "POST":
        examination_id = request.form.get("examination_id", type=int)
        examiner_profile_id = request.form.get(
            "examiner_profile_id", type=int
        )
        if not examination_id or not examiner_profile_id:
            flash("Please select an examination and examiner.", "danger")
            return redirect(url_for("assign_examiner"))
        examination = Examination.query.get(examination_id)
        examiner = ExaminerProfile.query.filter_by(
            examiner_profile_id=examiner_profile_id,
            approval_status="Approved"
        ).first()
        if examination is None or examiner is None:
            flash("Invalid examination or examiner selected.", "danger")
            return redirect(url_for("assign_examiner"))
        if examiner.user.Account_Status != "Approved":
            flash("This examiner account is not active.", "danger")
            return redirect(url_for("assign_examiner"))
        existing_assignment = ExaminerAssignment.query.filter_by(
            examination_id=examination_id,
            examiner_profile_id=examiner_profile_id
        ).first()
        if existing_assignment:
            flash("This examiner is already assigned to this examination.", "warning")
            return redirect(url_for("assign_examiner"))
        assignment = ExaminerAssignment(
            examination_id=examination_id,
            examiner_profile_id=examiner_profile_id,
            assigned_by_admin_id=current_user.user_id
        )
        db.session.add(assignment)
        db.session.commit()
        flash("Examiner assigned successfully!", "success")
        return redirect(url_for("assign_examiner"))
    assignments = ExaminerAssignment.query.all()
    return render_template(
        "admin/Assign_Examiner.html",
        examinations=examinations,
        examiners=examiners,
        assignments=assignments
    )
@app.route("/edit_examination/<int:examination_id>", methods=["GET", "POST"])
@login_required
def edit_examination(examination_id):
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    exam = Examination.query.get_or_404(examination_id)
    courses = Course.query.all()
    if request.method == "POST":
        registration_deadline = datetime.strptime(
            request.form.get("registration_deadline"),
            "%Y-%m-%dT%H:%M"
        )

        evaluation_deadline = datetime.strptime(
            request.form.get("evaluation_deadline"),
            "%Y-%m-%dT%H:%M"
        )
        if evaluation_deadline < registration_deadline:
            flash(
                "Evaluation deadline cannot be before registration deadline!",
                "danger"
            )
            return redirect(
                url_for("edit_examination", examination_id=examination_id)
            )
        exam.title = request.form.get("title")
        exam.course_id = int(request.form.get("course_id"))
        exam.examination_date = datetime.strptime(
            request.form.get("examination_date"), "%Y-%m-%d"
        )
        exam.examination_time = datetime.strptime(
            request.form.get("examination_time"), "%H:%M"
        ).time()
        exam.duration = timedelta(
            minutes=int(request.form.get("duration"))
        )
        exam.location = request.form.get("location")
        exam.max_marks = float(request.form.get("max_marks"))
        exam.status = request.form.get("status")
        exam.registration_deadline = registration_deadline
        exam.evaluation_deadline = evaluation_deadline
        db.session.commit()
        flash("Examination updated successfully!", "success")
        return redirect(url_for("view_examinations"))
    return render_template("admin/Edit_Examination.html", exam=exam,courses=courses)
@app.route("/delete_examination/<int:examination_id>", methods=["POST"])
@login_required
def delete_examination(examination_id):
    print("DELETE ROUTE CALLED:", examination_id)
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    exam = Examination.query.get_or_404(examination_id)
    print("EXAM FOUND:", exam.title)
    existing_booking = Booking.query.filter_by(
        examination_id=examination_id
    ).first()
    print("EXISTING BOOKING:", existing_booking)
    if existing_booking:
        flash("Cannot delete examination because booking records exist!", "danger")
        return redirect(url_for("view_examinations"))
    if exam.status in ["Completed", "Closed"]:
        flash("Completed or closed examinations cannot be deleted!", "danger")
        return redirect(url_for("view_examinations"))
    db.session.delete(exam)
    db.session.commit()
    print("EXAMINATION DELETED SUCCESSFULLY")
    flash("Examination deleted successfully!", "success")
    return redirect(url_for("view_examinations"))
@app.route("/add_rubric", methods=["GET", "POST"])
@login_required
def add_rubric():
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    examinations = Examination.query.all()
    if request.method == "POST":
        examination_id = request.form.get("examination_id")
        criterion_name = request.form.get("criterion_name", "").strip()
        description = request.form.get("description", "").strip()
        max_marks = request.form.get("max_marks")
        if not examination_id or not criterion_name or not max_marks:
            flash("Please fill all required fields!", "danger")
            return redirect(url_for("add_rubric"))
        examination = Examination.query.get(examination_id)
        if examination is None:
            flash("Please select a valid examination!", "danger")
            return redirect(url_for("add_rubric"))
        try:
            marks = float(max_marks)
            if marks <= 0:
                flash("Maximum marks must be greater than zero!", "danger")
                return redirect(url_for("add_rubric"))
            existing_rubric = ExaminationRubric.query.filter_by(
                examination_id=int(examination_id),
                criterion_name=criterion_name
            ).first()
            if existing_rubric:
                flash(
                    "This criterion already exists for this examination!",
                    "danger"
                )
                return redirect(url_for("add_rubric"))
            rubric = ExaminationRubric(
                examination_id=int(examination_id),
                criterion_name=criterion_name,
                description=description,
                max_marks=marks
            )
            db.session.add(rubric)
            db.session.commit()
            flash("Rubric added successfully!", "success")
            return redirect(url_for("view_rubrics"))
        except ValueError:
            flash("Please enter valid maximum marks!", "danger")
    return render_template("admin/Add_Rubrics.html", examinations=examinations )
@app.route("/view_rubrics")
@login_required
def view_rubrics():
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    rubrics = ExaminationRubric.query.all()
    return render_template( "admin/View_Rubrics.html",rubrics=rubrics)
@app.route("/edit_rubric/<int:rubric_id>", methods=["GET", "POST"])
@login_required
def edit_rubric(rubric_id):
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    rubric = ExaminationRubric.query.get_or_404(rubric_id)
    if request.method == "POST":
        criterion_name = request.form.get("criterion_name", "").strip()
        description = request.form.get("description", "").strip()
        max_marks = request.form.get("max_marks")
        if not criterion_name or not max_marks:
            flash("Please fill all required fields!", "danger")
            return redirect(url_for("edit_rubric", rubric_id=rubric_id))
        try:
            marks = float(max_marks)
            if marks <= 0:
                flash("Maximum marks must be greater than zero!", "danger")
                return redirect(url_for("edit_rubric", rubric_id=rubric_id))
            existing_rubric = ExaminationRubric.query.filter(
                ExaminationRubric.examination_id == rubric.examination_id,
                ExaminationRubric.criterion_name == criterion_name,
                ExaminationRubric.rubric_id != rubric_id
            ).first()
            if existing_rubric:
                flash(
                    "This criterion already exists for this examination!",
                    "danger"
                )
                return redirect(url_for("edit_rubric", rubric_id=rubric_id))
            rubric.criterion_name = criterion_name
            rubric.description = description
            rubric.max_marks = marks
            db.session.commit()
            flash("Rubric updated successfully!", "success")
            return redirect(url_for("view_rubrics"))
        except ValueError:
            flash("Please enter valid maximum marks!", "danger")
    return render_template( "admin/Edit_Rubric.html", rubric=rubric)
@app.route("/delete_rubric/<int:rubric_id>", methods=["POST"])
@login_required
def delete_rubric(rubric_id):
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    rubric = ExaminationRubric.query.get_or_404(rubric_id)
    if rubric.evaluations:
        flash(
            "Cannot delete rubric because evaluations already exist.",
            "danger"
        )
        return redirect(url_for("view_rubrics"))
    db.session.delete(rubric)
    db.session.commit()
    flash("Rubric deleted successfully!", "success")
    return redirect(url_for("view_rubrics"))
@app.route("/add_examiner", methods=["GET", "POST"])
@login_required
def add_examiner():
    if current_user.Role != "Admin":
        flash("Only admin can add examiners.", "danger")
        return redirect(url_for("login"))
    if request.method == "POST":
        Name = request.form.get("Name", "").strip()
        Email = request.form.get("Email", "").strip()
        Password = request.form.get("Password", "").strip()
        department = request.form.get("department", "").strip()
        qualification = request.form.get("qualification", "").strip()
        if not all([Name, Email, Password, department, qualification]):
            flash("All fields are required!", "danger")
            return redirect(url_for("add_examiner"))
        existing_user = User.query.filter_by(Email=Email).first()
        if existing_user:
            flash("Email already registered!", "danger")
            return redirect(url_for("add_examiner"))
        user = User(
            Name=Name,
            Email=Email,
            Password_hash=generate_password_hash(Password),
            Role="Examiner"
        )
        db.session.add(user)
        db.session.commit()
        examiner = ExaminerProfile(
            user_id=user.user_id,
            department=department,
            qualification=qualification,
            approval_status="Pending"
        )
        db.session.add(examiner)
        db.session.commit()
        flash("Examiner added successfully!", "success")
        return redirect(url_for("view_examiners"))
    return render_template("admin/Add_Examiner.html")
@app.route("/view_examiners")
@login_required
def view_examiners():
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    search = request.args.get("search", "").strip()
    query = ExaminerProfile.query.join(User)
    if search:
        if search.isdigit():
            query = query.filter(
                db.or_(
                    ExaminerProfile.examiner_profile_id == int(search),
                    User.Name.ilike(f"%{search}%")
                )
            )
        else:
            query = query.filter(
                User.Name.ilike(f"%{search}%")
            )
    examiners = query.all()
    return render_template("admin/View_Examiner.html", examiners=examiners, search=search)

@app.route("/approve_examiner/<int:examiner_id>", methods=["POST"])
@login_required
def approve_examiner(examiner_id):
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    examiner = ExaminerProfile.query.get_or_404(examiner_id)
    examiner.approval_status = "Approved"
    examiner.user.Account_Status = "Approved"
    db.session.commit()
    flash("Examiner approved successfully!", "success")
    return redirect(url_for("view_examiners"))
@app.route("/reject_examiner/<int:examiner_id>", methods=["POST"])
@login_required
def reject_examiner(examiner_id):
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    examiner = ExaminerProfile.query.get_or_404(examiner_id)
    examiner.approval_status = "Rejected"
    db.session.commit()
    flash("Examiner rejected successfully!", "success")
    return redirect(url_for("view_examiners"))
@app.route("/deactivate_examiner/<int:examiner_id>", methods=["POST"])
@login_required
def deactivate_examiner(examiner_id):
    if current_user.Role != "Admin":
        flash("Only admin can deactivate examiners.", "danger")
        return redirect(url_for("login"))
    examiner = ExaminerProfile.query.get_or_404(examiner_id)
    examiner.user.Account_Status = "Deactivated"
    db.session.commit()
    flash("Examiner deactivated successfully!", "success")
    return redirect(url_for("view_examiners"))
@app.route("/activate_examiner/<int:examiner_id>", methods=["POST"])
@login_required
def activate_examiner(examiner_id):
    if current_user.Role != "Admin":
        flash("Only admin can activate examiners.", "danger")
        return redirect(url_for("login"))
    examiner = ExaminerProfile.query.get_or_404(examiner_id)
    examiner.user.Account_Status = "Approved"
    db.session.commit()
    flash("Examiner activated successfully!", "success")
    return redirect(url_for("view_examiners"))
@app.route("/edit_examiner/<int:examiner_id>", methods=["GET", "POST"])
@login_required
def edit_examiner(examiner_id):
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    examiner = ExaminerProfile.query.get_or_404(examiner_id)
    if request.method == "POST":
        Name = request.form.get("Name", "").strip()
        Email = request.form.get("Email", "").strip()
        department = request.form.get("department", "").strip()
        qualification = request.form.get("qualification", "").strip()
        if not Name or not Email:
            flash("Name and Email are required!", "danger")
            return redirect(url_for("edit_examiner", examiner_id=examiner_id))
        existing_user = User.query.filter(
            User.Email == Email,
            User.user_id != examiner.user_id
        ).first()
        if existing_user:
            flash("Email already registered!", "danger")
            return redirect(url_for("edit_examiner", examiner_id=examiner_id))
        examiner.user.Name = Name
        examiner.user.Email = Email
        examiner.department = department
        examiner.qualification = qualification
        db.session.commit()
        flash("Examiner details updated successfully!", "success")
        return redirect(url_for("view_examiners"))
    return render_template("admin/Edit_Examiner.html", examiner=examiner)
@app.route("/admin_settings", methods=["GET", "POST"])
@login_required
def admin_settings():
    if current_user.Role != "Admin":
        flash("Only admin can manage examination settings.", "danger")
        return redirect(url_for("login"))
    setting = SystemSetting.query.first()
    if setting is None:
        setting = SystemSetting()
        db.session.add(setting)
        db.session.commit()
    if request.method == "POST":
        setting.examiner_slot_creation = (
            request.form.get("examiner_slot_creation") == "on"
        )
        setting.student_slot_booking = (
            request.form.get("student_slot_booking") == "on"
        )
        db.session.commit()
        flash("Settings updated successfully!", "success")
        return redirect(url_for("admin_settings"))
    return render_template("admin/Admin_Setting.html", setting=setting)
@app.route("/create_examiner_slot", methods=["GET", "POST"])
@login_required
def create_examiner_slot():
    if current_user.Role != "Examiner":
        flash("Only examiners can create slots.", "danger")
        return redirect(url_for("login"))
    if current_user.Account_Status != "Approved":
        flash("Your account is deactivated. Contact Admin.", "danger")
        return redirect(url_for("login"))
    examiner = ExaminerProfile.query.filter_by(
        user_id=current_user.user_id
    ).first()
    if not examiner or examiner.approval_status != "Approved":
        flash("Your examiner account is not approved.", "danger")
        return redirect(url_for("login"))
    setting = SystemSetting.query.first()
    if not setting or not setting.examiner_slot_creation:
        flash("Examiner slot creation is currently closed.", "danger")
        return redirect(url_for("examiner_dashboard"))
    examinations = Examination.query.join(
        ExaminerAssignment,
        Examination.examination_id == ExaminerAssignment.examination_id
    ).filter(
        ExaminerAssignment.examiner_profile_id == examiner.examiner_profile_id,
        Examination.status == "Published"
    ).all()
    print("Examiner ID:", examiner.examiner_profile_id)
    print("Assigned examinations:", examinations)
    print("Number of examinations:", len(examinations))
    if not examinations:
        flash(
            "No published examinations are assigned to you. Contact Admin.",
            "warning"
        )
    if request.method == "POST":
        examination_id = request.form.get("examination_id", type=int)
        start_datetime = request.form.get("start_datetime")
        end_datetime = request.form.get("end_datetime")
        capacity = request.form.get("capacity")
        if not all([examination_id, start_datetime, end_datetime, capacity]):
            flash("Please fill all fields.", "danger")
            return redirect(url_for("create_examiner_slot"))
        examination = Examination.query.join(
            ExaminerAssignment,
            Examination.examination_id == ExaminerAssignment.examination_id
        ).filter(
            Examination.examination_id == examination_id,
            ExaminerAssignment.examiner_profile_id == examiner.examiner_profile_id,
            Examination.status == "Published"
        ).first()
        if examination is None:
            flash("You are not assigned to this examination!", "danger")
            return redirect(url_for("create_examiner_slot"))
        try:
            start_datetime = datetime.strptime(
                start_datetime, "%Y-%m-%dT%H:%M"
            )
            end_datetime = datetime.strptime(
                end_datetime, "%Y-%m-%dT%H:%M"
            )
            capacity = int(capacity)
        except ValueError:
            flash("Please enter valid date, time and capacity.", "danger")
            return redirect(url_for("create_examiner_slot"))
        if end_datetime <= start_datetime:
            flash("End time must be after start time.", "danger")
            return redirect(url_for("create_examiner_slot"))
        if capacity <= 0:
            flash("Capacity must be greater than zero.", "danger")
            return redirect(url_for("create_examiner_slot"))
        slot = ExaminationSlot(
            examination_id=examination_id,
            examiner_profile_id=examiner.examiner_profile_id,
            start_datetime=start_datetime,
            end_datetime=end_datetime,
            capacity=capacity,
            is_open=True
        )
        db.session.add(slot)
        db.session.commit()
        flash("Examination slot created successfully!", "success")
        return redirect(url_for("create_examiner_slot"))
    return render_template(
        "examiner/Create_Slot.html",
        examinations=examinations
    )
@app.route("/my_examiner_slots")
@login_required
def my_examiner_slots():
    if current_user.Role != "Examiner":
        flash("Only examiners can view their slots.", "danger")
        return redirect(url_for("login"))
    if current_user.Account_Status != "Approved":
        flash("Your account is deactivated.", "danger")
        return redirect(url_for("login"))
    examiner = ExaminerProfile.query.filter_by(
        user_id=current_user.user_id
    ).first()
    if examiner is None or examiner.approval_status != "Approved":
        flash("Your examiner account is not approved.", "danger")
        return redirect(url_for("login"))
    slots = ExaminationSlot.query.filter_by(
        examiner_profile_id=examiner.examiner_profile_id
    ).all()
    return render_template("examiner/My_Slots.html",slots=slots)
@app.route("/edit_examiner_slot/<int:slot_id>", methods=["GET", "POST"])
@login_required
def edit_examiner_slot(slot_id):
    if current_user.Role != "Examiner":
        flash("Only examiners can edit slots.", "danger")
        return redirect(url_for("login"))
    if current_user.Account_Status != "Approved":
        flash("Your account is deactivated.", "danger")
        return redirect(url_for("login"))
    examiner = ExaminerProfile.query.filter_by(
        user_id=current_user.user_id
    ).first()
    if examiner is None or examiner.approval_status != "Approved":
        flash("Your examiner account is not approved.", "danger")
        return redirect(url_for("login"))
    slot = ExaminationSlot.query.filter_by(
        slot_id=slot_id,
        examiner_profile_id=examiner.examiner_profile_id
    ).first_or_404()
    setting = SystemSetting.query.first()
    if not setting or not setting.examiner_slot_creation:
        flash("Slot management is currently closed.", "danger")
        return redirect(url_for("my_examiner_slots"))

    existing_booking = Booking.query.filter_by(
        slot_id=slot.slot_id
    ).first()
    if existing_booking:
        flash("You cannot edit a slot after a student has booked it!", "danger")
        return redirect(url_for("my_examiner_slots"))
    if request.method == "POST":
        start_datetime = request.form.get("start_datetime")
        end_datetime = request.form.get("end_datetime")
        capacity = request.form.get("capacity")
        if not all([start_datetime, end_datetime, capacity]):
            flash("Please fill all fields.", "danger")
            return redirect(url_for("edit_examiner_slot", slot_id=slot_id))
        try:
            start_datetime = datetime.strptime(
                start_datetime, "%Y-%m-%dT%H:%M"
            )
            end_datetime = datetime.strptime(
                end_datetime, "%Y-%m-%dT%H:%M"
            )
            capacity = int(capacity)
        except ValueError:
            flash("Please enter valid date, time and capacity.", "danger")
            return redirect(url_for("edit_examiner_slot", slot_id=slot_id))
        if end_datetime <= start_datetime:
            flash("End time must be after start time.", "danger")
            return redirect(url_for("edit_examiner_slot", slot_id=slot_id))
        if capacity <= 0:
            flash("Capacity must be greater than zero.", "danger")
            return redirect(url_for("edit_examiner_slot", slot_id=slot_id))
        slot.start_datetime = start_datetime
        slot.end_datetime = end_datetime
        slot.capacity = capacity
        db.session.commit()
        flash("Examination slot updated successfully!", "success")
        return redirect(url_for("my_examiner_slots"))
    return render_template("examiner/Edit_Slot.html", slot=slot)
@app.route("/delete_examiner_slot/<int:slot_id>", methods=["POST"])
@login_required
def delete_examiner_slot(slot_id):
    if current_user.Role != "Examiner":
        flash("Only examiners can delete slots.", "danger")
        return redirect(url_for("login"))
    if current_user.Account_Status != "Approved":
        flash("Your account is deactivated.", "danger")
        return redirect(url_for("login"))
    examiner = ExaminerProfile.query.filter_by(
        user_id=current_user.user_id
    ).first()
    if examiner is None or examiner.approval_status != "Approved":
        flash("Your examiner account is not approved.", "danger")
        return redirect(url_for("login"))
    setting = SystemSetting.query.first()
    if not setting or not setting.examiner_slot_creation:
        flash("Slot management is currently closed.", "danger")
        return redirect(url_for("my_examiner_slots"))
    slot = ExaminationSlot.query.filter_by(
        slot_id=slot_id,
        examiner_profile_id=examiner.examiner_profile_id
    ).first_or_404()
    bookings = Booking.query.filter_by(
        slot_id=slot.slot_id
    ).all()
    if bookings:
        statuses = ", ".join(
            booking.status for booking in bookings
        )
        flash(
            f"This slot cannot be deleted because booking history exists. "
            f"Booking status: {statuses}",
            "danger"
        )
        return redirect(url_for("my_examiner_slots"))
    db.session.delete(slot)
    db.session.commit()
    flash("Examination slot deleted successfully!", "success")
    return redirect(url_for("my_examiner_slots"))
@app.route("/examiner_dashboard")
@login_required
def examiner_dashboard():
    if current_user.Role != "Examiner":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    if current_user.Account_Status != "Approved":
        flash("Your account is deactivated. Contact Admin.", "danger")
        return redirect(url_for("login"))
    examiner = ExaminerProfile.query.filter_by(
        user_id=current_user.user_id
    ).first()
    if examiner is None:
        flash("Examiner profile not found!", "danger")
        return redirect(url_for("login"))
    if examiner.approval_status != "Approved":
        flash("Your account is not approved by Admin yet.", "danger")
        return redirect(url_for("login"))
    assignments = ExaminerAssignment.query.filter_by(
        examiner_profile_id=examiner.examiner_profile_id
    ).all()
    assigned_examinations = len(assignments)
    slots_created = ExaminationSlot.query.filter_by(
        examiner_profile_id=examiner.examiner_profile_id
    ).count()
    bookings = Booking.query.join(
        ExaminationSlot,
        Booking.slot_id == ExaminationSlot.slot_id
    ).filter(
        ExaminationSlot.examiner_profile_id == examiner.examiner_profile_id,
        Booking.status.in_(["Booked", "Completed"])
    ).all()
    evaluated_booking_ids = []
    pending_evaluations = 0
    for booking in bookings:
        evaluation_count = Evaluation.query.filter_by(
            booking_id=booking.booking_id
        ).count()
        if booking.status == "Completed" and evaluation_count > 0:
            evaluated_booking_ids.append(booking.booking_id)
        elif booking.status == "Booked" and evaluation_count == 0:
            pending_evaluations += 1
        else:
            print(
                "Evaluation status mismatch:",
                "Booking ID:", booking.booking_id,
                "Status:", booking.status,
                "Evaluation count:", evaluation_count
            )
    students_booked = len(bookings)
    return render_template(
        "examiner/Examiner_Dashboard.html",
        examiner=examiner,
        bookings=bookings,
        evaluated_booking_ids=evaluated_booking_ids,
        assigned_examinations=assigned_examinations,
        assignments=assignments,
        slots_created=slots_created,
        students_booked=students_booked,
        pending_evaluations=pending_evaluations
    )
@app.route("/evaluate_student/<int:booking_id>", methods=["GET", "POST"])
@login_required
def evaluate_student(booking_id):
    if current_user.Role != "Examiner":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    if current_user.Account_Status != "Approved":
        flash("Your account is deactivated.", "danger")
        return redirect(url_for("login"))
    examiner = ExaminerProfile.query.filter_by(
        user_id=current_user.user_id
    ).first()
    if examiner is None:
        flash("Examiner profile not found!", "danger")
        return redirect(url_for("login"))
    if examiner.approval_status != "Approved":
        flash("Your account is not approved by Admin yet.", "danger")
        return redirect(url_for("login"))
    booking = Booking.query.get_or_404(booking_id)
    slot = ExaminationSlot.query.filter_by(
        slot_id=booking.slot_id,
        examiner_profile_id=examiner.examiner_profile_id,
        examination_id=booking.examination_id
    ).first()
    if slot is None:
        flash("You are not assigned to this examination slot!", "danger")
        return redirect(url_for("examiner_dashboard"))
    if booking.status not in ["Booked", "Completed"]:
        flash("This booking cannot be evaluated!", "danger")
        return redirect(url_for("examiner_dashboard"))
    examination = Examination.query.get_or_404(
        booking.examination_id
    )
    if examination.evaluation_deadline is not None:
        if datetime.now() >= examination.evaluation_deadline:
            flash("Evaluation deadline has passed!", "danger")
            return redirect(url_for("examiner_dashboard"))
    rubrics = ExaminationRubric.query.filter_by(
        examination_id=booking.examination_id
    ).all()
    if not rubrics:
        flash("No evaluation rubrics found!", "danger")
        return redirect(url_for("examiner_dashboard"))
    existing_evaluations = Evaluation.query.filter_by(
        booking_id=booking.booking_id
    ).all()
    existing_marks = {
        evaluation.rubric_id: evaluation
        for evaluation in existing_evaluations
    }
    if request.method == "POST":
        feedback = request.form.get("feedback", "").strip()
        evaluations_to_save = []

        for rubric in rubrics:
            marks = request.form.get(
                f"marks_{rubric.rubric_id}"
            )
            try:
                marks = float(marks)
            except (TypeError, ValueError):
                flash(
                    "Please enter valid marks for every criterion!",
                    "danger"
                )
                return render_template(
                    "examiner/Evaluate_Student.html",
                    booking=booking,
                    rubrics=rubrics,
                    existing_marks=existing_marks
                )

            if marks < 0 or marks > rubric.max_marks:
                flash(
                    f"Marks for {rubric.criterion_name} must be between 0 and {rubric.max_marks}!",
                    "danger"
                )
                return render_template(
                    "examiner/Evaluate_Student.html",
                    booking=booking,
                    rubrics=rubrics,
                    existing_marks=existing_marks
                )

            evaluations_to_save.append((rubric, marks))
        for rubric, marks in evaluations_to_save:
            evaluation = existing_marks.get(rubric.rubric_id)
            if evaluation:
                evaluation.marks_awarded = marks
                evaluation.feedback = feedback
            else:
                evaluation = Evaluation(
                    booking_id=booking.booking_id,
                    rubric_id=rubric.rubric_id,
                    examiner_profile_id=examiner.examiner_profile_id,
                    evaluated_by_user_id=current_user.user_id,
                    marks_awarded=marks,
                    feedback=feedback
                )
                db.session.add(evaluation)
        booking.status = "Completed"
        db.session.commit()
        flash("Evaluation submitted successfully!", "success")
        return redirect(url_for("examiner_dashboard"))
    return render_template(
        "examiner/Evaluate_Student.html",
        booking=booking,
        rubrics=rubrics,
        existing_marks=existing_marks
    )
@app.route("/view_students")
@login_required
def view_students():
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    search = request.args.get("search", "").strip()
    query = User.query.filter_by(Role="Student")
    if search:
        if search.isdigit():
            query = query.filter(
                db.or_(
                    User.Name.ilike(f"%{search}%"),
                    User.user_id == int(search)
                )
            )
        else:
            query = query.filter(
                User.Name.ilike(f"%{search}%")
            )
    students = query.all()
    return render_template(
        "admin/View_Students.html",
        students=students,
        search=search
    )
@app.route("/deactivate_student/<int:user_id>", methods=["POST"])
@login_required
def deactivate_student(user_id):
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    student = User.query.filter_by(
        user_id=user_id,
        Role="Student"
    ).first_or_404()
    print("Before:", student.Account_Status)
    student.Account_Status = "Deactivated"
    db.session.commit()
    db.session.refresh(student)
    print("After:", student.Account_Status)
    flash("Student deactivated successfully!", "success")
    return redirect(url_for("view_students"))
@app.route("/activate_student/<int:user_id>", methods=["POST"])
@login_required
def activate_student(user_id):
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    student = User.query.filter_by(
        user_id=user_id,
        Role="Student"
    ).first_or_404()
    student.Account_Status = "Approved"
    db.session.commit()
    flash("Student activated successfully!", "success")
    return redirect(url_for("view_students"))

@app.route("/view_all_slots")
@login_required
def view_all_slots():
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    slots = ExaminationSlot.query.all()
    return render_template("admin/View_All_Slots.html",slots=slots)
@app.route("/change_slot_examiner/<int:slot_id>", methods=["GET", "POST"])
@login_required
def change_slot_examiner(slot_id):
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    slot = ExaminationSlot.query.get_or_404(slot_id)
    assigned_ids = [
        assignment.examiner_profile_id
        for assignment in ExaminerAssignment.query.filter_by(
            examination_id=slot.examination_id
        ).all()
    ]
    examiners = ExaminerProfile.query.join(
        User,
        ExaminerProfile.user_id == User.user_id
    ).filter(
        ExaminerProfile.examiner_profile_id.in_(assigned_ids),
        ExaminerProfile.approval_status == "Approved",
        User.Account_Status == "Approved",
        ExaminerProfile.examiner_profile_id != slot.examiner_profile_id
    ).all()
    if request.method == "POST":
        examiner_id = request.form.get(
            "examiner_profile_id", type=int
        )
        new_examiner = ExaminerProfile.query.filter_by(
            examiner_profile_id=examiner_id,
            approval_status="Approved"
        ).first()
        if (
            new_examiner is None
            or new_examiner.user.Account_Status != "Approved"
            or examiner_id not in assigned_ids
        ):
            flash("Please select a valid assigned examiner!", "danger")
            return redirect(url_for(
                "change_slot_examiner", slot_id=slot_id
            ))
        conflict = ExaminationSlot.query.filter(
            ExaminationSlot.examiner_profile_id == examiner_id,
            ExaminationSlot.slot_id != slot.slot_id,
            ExaminationSlot.start_datetime < slot.end_datetime,
            ExaminationSlot.end_datetime > slot.start_datetime
        ).first()
        if conflict:
            flash("This examiner already has another slot at this time!", "danger")
            return redirect(url_for(
                "change_slot_examiner", slot_id=slot_id
            ))
        slot.examiner_profile_id = examiner_id
        db.session.commit()
        flash("Examiner changed successfully!", "success")
        return redirect(url_for("view_all_slots"))
    return render_template(
        "admin/Change_Slot_Examiner.html",
        slot=slot,
        examiners=examiners
    )
@app.route("/view_all_bookings")
@login_required
def view_all_bookings():
    print("LOGGED IN USER:", current_user.Name, current_user.Role)
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    search = request.args.get("search", "").strip()
    query = Booking.query.join(
        User, Booking.student_id == User.user_id
    )
    if search:
        if search.isdigit():
            query = query.filter(
                db.or_(
                    Booking.booking_id == int(search),
                    Booking.student_id == int(search),
                    User.Name.ilike(f"%{search}%")
                )
            )
        else:
            query = query.filter(
                User.Name.ilike(f"%{search}%")
            )
    bookings = query.all()
    return render_template("admin/View_All_Bookings.html",bookings=bookings, search=search)
@app.route("/reschedule_booking/<int:booking_id>", methods=["GET", "POST"])
@login_required
def reschedule_booking(booking_id):
    if current_user.Role != "Admin":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    booking = Booking.query.get_or_404(booking_id)
    if booking.status != "Booked":
        flash("Only active bookings can be rescheduled!", "danger")
        return redirect(url_for("view_all_bookings"))
    if request.method == "POST":
        new_slot_id = request.form.get("slot_id", type=int)
        if not new_slot_id:
            flash("Please select a new slot!", "danger")
            return redirect(url_for("reschedule_booking", booking_id=booking_id))
        new_slot = ExaminationSlot.query.get_or_404(new_slot_id)
        if new_slot.examination_id != booking.examination_id:
            flash("Selected slot belongs to another examination!", "danger")
            return redirect(url_for("reschedule_booking", booking_id=booking_id))
        if not new_slot.is_open:
            flash("This slot is closed!", "danger")
            return redirect(url_for("reschedule_booking", booking_id=booking_id))
        if new_slot.slot_id == booking.slot_id:
            flash("Please select a different slot!", "warning")
            return redirect(url_for("reschedule_booking", booking_id=booking_id))
        booked_count = Booking.query.filter_by(
            slot_id=new_slot.slot_id,
            status="Booked"
        ).count()
        if booked_count >= new_slot.capacity:
            flash("This slot is already full!", "danger")
            return redirect(url_for("reschedule_booking", booking_id=booking_id))
        booking.slot_id = new_slot.slot_id
        db.session.commit()
        flash("Booking rescheduled successfully!", "success")
        return redirect(url_for("view_all_bookings"))
    available_slots = ExaminationSlot.query.filter(
        ExaminationSlot.examination_id == booking.examination_id,
        ExaminationSlot.is_open == True,
        ExaminationSlot.slot_id != booking.slot_id
    ).all()
    slots = []
    for slot in available_slots:
        booked_count = Booking.query.filter_by(
            slot_id=slot.slot_id,
            status="Booked"
        ).count()
        if booked_count < slot.capacity:
            slots.append(slot)
    return render_template("admin/Reschedule_Booking.html",booking=booking,slots=slots)
@app.route("/available_slots")
@login_required
def available_slots():
    if current_user.Role != "Student":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    search = request.args.get("search", "").strip()
    course_id = request.args.get("course_id", type=int)
    query = ExaminationSlot.query.join(Examination).filter(
        ExaminationSlot.is_open == True,
        Examination.status == "Published"
    )
    if search:
        query = query.filter(
            Examination.title.ilike(f"%{search}%")
        )
    if course_id:
        query = query.filter(
            Examination.course_id == course_id
        )
    slots = query.order_by(
        ExaminationSlot.start_datetime
    ).all()
    courses = Course.query.order_by(
        Course.course_name
    ).all()
    slot_data = []
    for slot in slots:
        booked_count = Booking.query.filter_by(
            slot_id=slot.slot_id,
            status="Booked"
        ).count()
        remaining_seats = slot.capacity - booked_count
        if remaining_seats > 0:
            slot_data.append({
                "slot": slot,
                "remaining_seats": remaining_seats
            })
    return render_template(
        "student/Available_Slots.html",
        slot_data=slot_data,
        courses=courses,
        search=search,
        selected_course=course_id
    )
@app.route("/my_bookings")
@login_required
def my_bookings():
    if current_user.Role != "Student":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    bookings = Booking.query.filter_by(
        student_id=current_user.user_id
    ).order_by(
        Booking.booked_at.desc()
    ).all()
    return render_template("student/My_Bookings.html",bookings=bookings)
@app.route("/student_dashboard")
@login_required
def student_dashboard():
    if current_user.Role != "Student":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    print("Logged-in student:", current_user.Name)
    print("Logged-in student ID:", current_user.user_id)
    bookings = Booking.query.filter(
        Booking.student_id == current_user.user_id,
        Booking.status.in_(["Booked", "Completed"])
    ).all()
    evaluations = Evaluation.query.join(
        Booking,
        Evaluation.booking_id == Booking.booking_id
    ).filter(
        Booking.student_id == current_user.user_id
    ).all()
    upcoming_examinations = []
    examination_history = []
    for booking in bookings:
        slot = ExaminationSlot.query.filter_by(
            slot_id=booking.slot_id
        ).first()
        if slot:
            if booking.status == "Completed":
                examination_history.append(booking)
            elif slot.start_datetime >= datetime.now():
                upcoming_examinations.append(booking)
            else:
                examination_history.append(booking)
    return render_template(
        "student/Student_Dashboard.html",
        evaluations=evaluations,
        bookings=bookings,
        upcoming_examinations=upcoming_examinations,
        examination_history=examination_history
    )
@app.route("/update_student_profile", methods=["GET", "POST"])
@login_required
def update_student_profile():
    if current_user.Role != "Student":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    if request.method == "POST":
        name = request.form.get("Name", "").strip()
        email = request.form.get("Email", "").strip()
        password = request.form.get("Password", "").strip()
        if not name or not email:
            flash("Name and Email are required!", "danger")
            return redirect(url_for("update_student_profile"))
        existing_user = User.query.filter(
            User.Email == email,
            User.user_id != current_user.user_id
        ).first()
        if existing_user:
            flash("Email is already registered!", "danger")
            return redirect(url_for("update_student_profile"))
        current_user.Name = name
        current_user.Email = email
        if password:
            current_user.Password_hash = generate_password_hash(password)
        db.session.commit()
        flash("Profile updated successfully!", "success")
        return redirect(url_for("student_dashboard"))
    return render_template("student/Update_Profile.html", user=current_user)
@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out successfully!", "success")
    return redirect(url_for("login"))
@app.route("/book_slot/<int:slot_id>", methods=["POST"])
@login_required
def book_slot(slot_id):
    if current_user.Role != "Student":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    setting = SystemSetting.query.first()
    if setting is None or not setting.student_slot_booking:
        flash("Student slot booking is currently closed!", "danger")
        return redirect(url_for("available_slots"))
    slot = ExaminationSlot.query.get_or_404(slot_id)
    if not slot.is_open:
        flash("This slot is closed!", "danger")
        return redirect(url_for("available_slots"))
    examination = Examination.query.get_or_404(slot.examination_id)
    if examination.status != "Published":
        flash("This examination is not available for booking!", "danger")
        return redirect(url_for("available_slots"))
    if examination.registration_deadline is not None:
        if datetime.now() >= examination.registration_deadline:
            flash("Registration deadline has passed!", "danger")
            return redirect(url_for("available_slots"))
    existing_booking = Booking.query.filter_by(
        student_id=current_user.user_id,
        examination_id=slot.examination_id
    ).first()
    if existing_booking:
        if existing_booking.status != "Cancelled":
            flash("You have already booked or completed this examination!", "warning")
            return redirect(url_for("my_bookings"))
    booked_count = Booking.query.filter_by(
        slot_id=slot.slot_id,
        status="Booked"
    ).count()
    if booked_count >= slot.capacity:
        flash("This slot is already full!", "danger")
        return redirect(url_for("available_slots"))
    if existing_booking:
        existing_booking.slot_id = slot.slot_id
        existing_booking.status = "Booked"
        existing_booking.booked_at = datetime.utcnow()
    else:
        booking = Booking(
            examination_id=slot.examination_id,
            slot_id=slot.slot_id,
            student_id=current_user.user_id,
            status="Booked"
        )
        db.session.add(booking)
    if booked_count + 1 >= slot.capacity:
        slot.is_open = False
    db.session.commit()
    flash("Examination slot booked successfully!", "success")
    return redirect(url_for("my_bookings"))
@app.route("/cancel_booking/<int:booking_id>", methods=["POST"])
@login_required
def cancel_booking(booking_id):
    if current_user.Role != "Student":
        flash("Access denied!", "danger")
        return redirect(url_for("login"))
    booking = Booking.query.filter_by(
        booking_id=booking_id,
        student_id=current_user.user_id
    ).first_or_404()
    if booking.status != "Booked":
        flash("This booking cannot be cancelled!", "warning")
        return redirect(url_for("my_bookings"))
    examination = Examination.query.get_or_404(
        booking.examination_id
    )
    if examination.registration_deadline is not None:
        if datetime.now() >= examination.registration_deadline:
            flash("Cancellation deadline has passed!", "danger")
            return redirect(url_for("my_bookings"))
    booking.status = "Cancelled"
    db.session.commit()
    flash("Booking cancelled successfully!", "success")
    return redirect(url_for("my_bookings"))
if __name__ == "__main__":
    app.run(debug=True)

from datetime import datetime
from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db= SQLAlchemy()

class User(UserMixin,db.Model):
    __tablename__="users"
    user_id= db.Column(db.Integer, primary_key=True)
    Name=db.Column(db.String(100), nullable=False)
    Email=db.Column(db.String(100), nullable=False)
    Password_hash=db.Column(db.String(255), nullable=True)
    Role=db.Column(db.String(20), nullable=True)
    Account_Status=db.Column(db.String(20), default="Approved", nullable=False)
    def get_id(self):
        return str(self.user_id)
    examiner_profile = db.relationship(
    "ExaminerProfile",
    back_populates="user",
    uselist=False,
    cascade="all, delete-orphan",
    )  
    courses_created=db.relationship(
        "Course",
        back_populates="created_by_admin",
        foreign_keys="Course.created_by_admin_id"
    )
    assignments_made = db.relationship(
    "ExaminerAssignment",
    back_populates="assigned_by_admin",
    foreign_keys="ExaminerAssignment.assigned_by_admin_id"
    ) 
    evaluation_submitted=db.relationship(
        "Evaluation",
        back_populates= "evaluated_by",
        foreign_keys="Evaluation.evaluated_by_user_id"

    )
    bookings=db.relationship(
        "Booking",
        back_populates="student",
        foreign_keys="Booking.student_id"
    )

class Course(db.Model):
    __tablename__ = "course"

    course_id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(20), unique=True, nullable=False)
    course_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default="Active", nullable=False)

    created_by_admin_id = db.Column(
        db.Integer,
        db.ForeignKey("users.user_id"),
        nullable=False
    )

    created_by_admin = db.relationship(
        "User",
        back_populates="courses_created",
        foreign_keys=[created_by_admin_id]
    )

    examination = db.relationship(
        "Examination",
        back_populates="course",
        cascade="all, delete-orphan"
    )

class ExaminerProfile(db.Model):
    __tablename__="examiner_profile"
    examiner_profile_id=db.Column(db.Integer, primary_key=True)
    user_id=db.Column(db.Integer, db.ForeignKey("users.user_id",ondelete="CASCADE"),unique=True, nullable=False)    
    department=db.Column(db.String(100))
    qualification=db.Column(db.String(150))
    approval_status=db.Column(db.String(20),nullable=False,default="Pending")
   

    __table_args__=(
        db.CheckConstraint("approval_status IN ('Pending', 'Approved','Rejected')",
                           name="ck_examiner_approval_status"),                      
    )

    user= db.relationship(

        "User",
        back_populates="examiner_profile"
    )
    assignments=db.relationship(
        "ExaminerAssignment",
        back_populates="examiner_profile",
        cascade="all, delete-orphan"
        )
    examination_slots= db.relationship(
        "ExaminationSlot",
        back_populates="examiner_profile"
    )
    evaluations = db.relationship(
        "Evaluation",
        back_populates="examiner_profile",
        foreign_keys="Evaluation.examiner_profile_id"
    )
class Examination(db.Model):
    __tablename__="examination"
    examination_id=db.Column(db.Integer, primary_key=True)
    title=db.Column(db.String(100), nullable=False)
    course_id=db.Column(db.Integer, db.ForeignKey("course.course_id", ondelete="CASCADE"), nullable=False)
    registration_deadline = db.Column(db.DateTime, nullable=True)
    evaluation_deadline = db.Column(db.DateTime, nullable=True)
    examination_date=db.Column(db.DateTime, nullable=False)
    examination_time=db.Column(db.Time, nullable=False)
    duration=db.Column(db.Interval, nullable=False)
    location=db.Column(db.String(100), nullable=False)
    max_marks=db.Column(db.Float, nullable=False, default=100)
    status=db.Column(db.String(20), default="Draft", nullable=False)
    created_at=db.Column(db.DateTime, default=datetime.utcnow,nullable=False)
    __table_args__=(
        db.CheckConstraint("duration >0", name="ck_exam_positive_duration"),
        db.CheckConstraint("max_marks>0", name="ck_exam_Positive_max_marks"),
        db.CheckConstraint("status IN ('Draft','Published','Closed','Completed')",name="ck_exam_status"),
    )
    course=db.relationship(
            "Course",
            back_populates="examination"
    )
    examiner_assignment= db.relationship(
        "ExaminerAssignment",
        back_populates="examination",
        cascade="all, delete-orphan"
    )
    rubric=db.relationship(
        "ExaminationRubric",
        back_populates="examination",
        cascade="all, delete-orphan"
    )
    slots=db.relationship(
        "ExaminationSlot",
        back_populates="examination",
        cascade="all, delete-orphan"
    )
    bookings=db.relationship(
        "Booking",
        back_populates="examination",
        cascade="all, delete-orphan"
    )
class ExaminerAssignment(db.Model):
    __tablename__="examiner_assignment"
    assignment_id=db.Column(db.Integer, primary_key=True)
    examination_id=db.Column(db.Integer, db.ForeignKey("examination.examination_id", ondelete="CASCADE"), nullable=False)
    examiner_profile_id=db.Column(db.Integer, db.ForeignKey("examiner_profile.examiner_profile_id", ondelete="CASCADE"), nullable=False)
    
    assigned_by_admin_id = db.Column(
    db.Integer,
    db.ForeignKey("users.user_id"),
    nullable=False
)

    assigned_at = db.Column(
    db.DateTime,
    nullable=False,
    default=datetime.utcnow
)

    __table_args__ = (
    db.UniqueConstraint(
        "examination_id",
        "examiner_profile_id",
        name="uq_assignment_per_exam"
    ),
)

    examination = db.relationship(
    "Examination",
    back_populates="examiner_assignment"
)

    examiner_profile = db.relationship(
    "ExaminerProfile",
    back_populates="assignments"
)

    assigned_by_admin = db.relationship(
    "User",
    back_populates="assignments_made",
    foreign_keys=[assigned_by_admin_id]
)

class ExaminationRubric(db.Model):
    __tablename__="examination_rubric"
    rubric_id=db.Column(db.Integer, primary_key=True)
    examination_id=db.Column(db.Integer,db.ForeignKey("examination.examination_id",ondelete="CASCADE"),nullable=False)
    criterion_name=db.Column(db.String(120), nullable=False)
    description= db.Column(db.Text)
    max_marks=db.Column(db.Float, nullable=False)
    __table_args__ = (
        db.CheckConstraint("max_marks > 0", name="ck_rubric_positive_max_marks"),
        db.UniqueConstraint("examination_id", "criterion_name", name="uq_rubric_criterion"),
    )
    examination=db.relationship(
        "Examination",
        back_populates="rubric"
    )
    evaluations=db.relationship(
        "Evaluation",
        back_populates="rubric",
        cascade="all, delete-orphan"
    )
class ExaminationSlot(db.Model):
    __tablename__="examination_slot"
    slot_id=db.Column(db.Integer, primary_key=True)
    examination_id=db.Column(db.Integer, db.ForeignKey("examination.examination_id",ondelete="CASCADE"), nullable=False)
    examiner_profile_id=db.Column(db.Integer, db.ForeignKey("examiner_profile.examiner_profile_id", ondelete="RESTRICT"), nullable=False)
    start_datetime=db.Column(db.DateTime, nullable=False)
    end_datetime=db.Column(db.DateTime, nullable=False)
    capacity=db.Column(db.Integer, nullable=False, default=1)
    is_open=db.Column(db.Boolean, nullable=False, default=True)

    __table_args__ = (
        db.CheckConstraint("end_datetime > start_datetime", name="ck_slot_time_order"),
        db.CheckConstraint("capacity > 0", name="ck_slot_positive_capacity"),
    )
    examination=db.relationship(
        "Examination", 
        back_populates="slots"
    )
    examiner_profile=db.relationship(
        "ExaminerProfile", 
        back_populates="examination_slots"
    )
    bookings=db.relationship(
        "Booking",
        back_populates="slot"
    )
class Booking(db.Model):
    __tablename__="booking"
    booking_id=db.Column(db.Integer, primary_key=True)
    examination_id=db.Column(db.Integer, db.ForeignKey("examination.examination_id",ondelete="CASCADE"), nullable=False)
    slot_id=db.Column(db.Integer, db.ForeignKey("examination_slot.slot_id",ondelete="RESTRICT"), nullable=False)
    student_id=db.Column(db.Integer, db.ForeignKey("users.user_id",ondelete="CASCADE"), nullable=False)
    status=db.Column(db.String(20), nullable=False, default="Booked")
    booked_at=db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    __table_args__=(
        db.UniqueConstraint("student_id", "examination_id",name="uq_student_booking_per_examination"),
        db.CheckConstraint("status IN ('Booked','Cancelled','Completed')",name="ck_booking_status"),
    )
    examination=db.relationship(
        "Examination",
        back_populates="bookings"
    )
    slot=db.relationship(
        "ExaminationSlot",
        back_populates="bookings"
    )
    student=db.relationship(
        "User",
        back_populates="bookings",
        foreign_keys=[student_id]
    )
    evaluations=db.relationship(
        "Evaluation",
        back_populates="booking",
        cascade="all, delete-orphan"
    )
class Evaluation(db.Model):
    __tablename__="evaluation"
    evaluation_id=db.Column(db.Integer, primary_key=True)
    booking_id=db.Column(db.Integer, db.ForeignKey("booking.booking_id",ondelete="CASCADE"), nullable=False)
    rubric_id=db.Column(db.Integer, db.ForeignKey("examination_rubric.rubric_id",ondelete="CASCADE"), nullable=False)
    examiner_profile_id=db.Column(db.Integer, db.ForeignKey("examiner_profile.examiner_profile_id", ondelete="RESTRICT"), nullable=False)
    evaluated_by_user_id=db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False)
    marks_awarded=db.Column(db.Float, nullable=False)
    feedback=db.Column(db.Text)
    evaluated_at=db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ =(
        db.CheckConstraint("marks_awarded >= 0", name="ck_evaluation_nonnegative_marks"),
        db.UniqueConstraint("booking_id", "rubric_id", name="uq_evaluation_per_booking_rubric"),
    )
    booking=db.relationship(
        "Booking",
        back_populates="evaluations"
    )
    rubric=db.relationship(
        "ExaminationRubric",
        back_populates="evaluations"
    )
    examiner_profile=db.relationship(
        "ExaminerProfile",
        back_populates="evaluations",
        foreign_keys=[examiner_profile_id]
    )
    evaluated_by=db.relationship(
        "User",
        back_populates="evaluation_submitted",
        foreign_keys=[evaluated_by_user_id]
    )  

class SystemSetting(db.Model):
    __tablename__ = "system_setting"
    setting_id = db.Column(db.Integer, primary_key=True)
    examiner_slot_creation = db.Column(
        db.Boolean, nullable=False, default=False
    )
    student_slot_booking = db.Column(
        db.Boolean, nullable=False, default=False
    )

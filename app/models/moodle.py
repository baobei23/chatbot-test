from sqlalchemy import Column, String, BigInteger, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = 'mdl_user'
    
    id = Column(BigInteger, primary_key=True, index=True)
    username = Column(String(100), unique=True, index=True)
    firstname = Column(String(100))
    lastname = Column(String(100))
    email = Column(String(100), unique=True, index=True)

    submissions = relationship("AssignmentSubmission", back_populates="user_rel")
    enrolments = relationship("UserEnrolment", back_populates="user_rel")


class Course(Base):
    __tablename__ = 'mdl_course'

    id = Column(BigInteger, primary_key=True, index=True)
    fullname = Column(String(255))
    shortname = Column(String(255))

    assignments = relationship("Assignment", back_populates="course_rel")
    enrols = relationship("Enrol", back_populates="course_rel")


class Assignment(Base):
    __tablename__ = 'mdl_assign'

    id = Column(BigInteger, primary_key=True, index=True)
    course = Column(BigInteger, ForeignKey('mdl_course.id'))
    name = Column(String(255))
    intro = Column(Text)
    
    course_rel = relationship("Course", back_populates="assignments")
    submissions = relationship("AssignmentSubmission", back_populates="assignment_rel")


class AssignmentSubmission(Base):
    __tablename__ = 'mdl_assign_submission'

    id = Column(BigInteger, primary_key=True, index=True)
    assignment = Column(BigInteger, ForeignKey('mdl_assign.id'))
    userid = Column(BigInteger, ForeignKey('mdl_user.id'))
    status = Column(String(20))

    assignment_rel = relationship("Assignment", back_populates="submissions")
    user_rel = relationship("User", back_populates="submissions")


class Enrol(Base):
    __tablename__ = 'mdl_enrol'

    id = Column(BigInteger, primary_key=True, index=True)
    enrol = Column(String(20))
    courseid = Column(BigInteger, ForeignKey('mdl_course.id'))

    course_rel = relationship("Course", back_populates="enrols")
    user_enrolments = relationship("UserEnrolment", back_populates="enrol_rel")


class UserEnrolment(Base):
    __tablename__ = 'mdl_user_enrolments'

    id = Column(BigInteger, primary_key=True, index=True)
    enrolid = Column(BigInteger, ForeignKey('mdl_enrol.id'))
    userid = Column(BigInteger, ForeignKey('mdl_user.id'))

    enrol_rel = relationship("Enrol", back_populates="user_enrolments")
    user_rel = relationship("User", back_populates="enrolments")

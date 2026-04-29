"""
主蓝图
处理首页、仪表板和通用页面
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Student, Course, Grade, Attendance, WarningRecord, Homework, HomeworkSubmission
from sqlalchemy import func, case
from datetime import datetime, timedelta

main = Blueprint('main', __name__)

@main.route('/')
@login_required
def index():
    """
    首页/仪表板
    根据用户角色显示不同的仪表板内容
    """
    if current_user.role == 'admin':
        return admin_dashboard()
    elif current_user.role == 'teacher':
        return teacher_dashboard()
    else:
        return student_dashboard()

def admin_dashboard():
    """
    管理员仪表板
    显示系统整体数据统计
    """
    # 基础统计
    total_students = Student.query.count()
    total_courses = Course.query.count()
    total_grades = Grade.query.count()
    
    # 成绩分布统计
    excellent_count = Grade.query.filter(Grade.total_score >= 90).count()
    good_count = Grade.query.filter(Grade.total_score >= 80, Grade.total_score < 90).count()
    medium_count = Grade.query.filter(Grade.total_score >= 70, Grade.total_score < 80).count()
    pass_count = Grade.query.filter(Grade.total_score >= 60, Grade.total_score < 70).count()
    fail_count = Grade.query.filter(Grade.total_score < 60).count()
    
    # 预警统计
    high_risk_warnings = WarningRecord.query.filter_by(warning_level='high', is_resolved=False).count()
    medium_risk_warnings = WarningRecord.query.filter_by(warning_level='medium', is_resolved=False).count()
    low_risk_warnings = WarningRecord.query.filter_by(warning_level='low', is_resolved=False).count()
    
    # 近期预警记录
    recent_warnings = WarningRecord.query.order_by(WarningRecord.created_at.desc()).limit(10).all()
    
    # 出勤率统计（最近30天）
    thirty_days_ago = datetime.now() - timedelta(days=30)
    total_attendance = Attendance.query.filter(Attendance.attendance_date >= thirty_days_ago.date()).count()
    present_attendance = Attendance.query.filter(
        Attendance.attendance_date >= thirty_days_ago.date(),
        Attendance.status == 'present'
    ).count()
    
    attendance_rate = (present_attendance / total_attendance * 100) if total_attendance > 0 else 0
    
    context = {
        'total_students': total_students,
        'total_courses': total_courses,
        'total_grades': total_grades,
        'excellent_count': excellent_count,
        'good_count': good_count,
        'medium_count': medium_count,
        'pass_count': pass_count,
        'fail_count': fail_count,
        'high_risk_warnings': high_risk_warnings,
        'medium_risk_warnings': medium_risk_warnings,
        'low_risk_warnings': low_risk_warnings,
        'recent_warnings': recent_warnings,
        'attendance_rate': attendance_rate,
    }
    
    return render_template('main/admin_dashboard.html', **context)

def teacher_dashboard():
    """
    教师仪表板
    显示授课相关的数据统计
    """
    # 这里可以根据教师姓名关联课程，简化示例直接统计
    total_courses = Course.query.count()
    total_students = Student.query.count()
    
    # 待处理的作业
    pending_homeworks = HomeworkSubmission.query.filter_by(score=None).count()
    
    # 预警统计
    high_risk_warnings = WarningRecord.query.filter_by(warning_level='high', is_resolved=False).count()
    medium_risk_warnings = WarningRecord.query.filter_by(warning_level='medium', is_resolved=False).count()
    
    # 近期预警记录
    recent_warnings = WarningRecord.query.order_by(WarningRecord.created_at.desc()).limit(10).all()
    
    context = {
        'total_courses': total_courses,
        'total_students': total_students,
        'pending_homeworks': pending_homeworks,
        'high_risk_warnings': high_risk_warnings,
        'medium_risk_warnings': medium_risk_warnings,
        'recent_warnings': recent_warnings,
    }
    
    return render_template('main/teacher_dashboard.html', **context)

def student_dashboard():
    """
    学生仪表板
    显示个人学业数据
    """
    # 获取当前用户关联的学生信息
    student = Student.query.filter_by(user_id=current_user.id).first()
    
    if not student:
        flash('您的学生信息尚未完善，请联系管理员。', 'warning')
        return render_template('main/student_dashboard.html', student=None)
    
    # 个人成绩统计
    total_grades = Grade.query.filter_by(student_id=student.id).count()
    avg_score = db.session.query(func.avg(Grade.total_score)).filter_by(student_id=student.id).scalar() or 0
    
    # 成绩分布
    excellent_count = Grade.query.filter(Grade.student_id == student.id, Grade.total_score >= 90).count()
    good_count = Grade.query.filter(Grade.student_id == student.id, Grade.total_score >= 80, Grade.total_score < 90).count()
    medium_count = Grade.query.filter(Grade.student_id == student.id, Grade.total_score >= 70, Grade.total_score < 80).count()
    pass_count = Grade.query.filter(Grade.student_id == student.id, Grade.total_score >= 60, Grade.total_score < 70).count()
    fail_count = Grade.query.filter(Grade.student_id == student.id, Grade.total_score < 60).count()
    
    # 个人预警记录
    personal_warnings = WarningRecord.query.filter_by(student_id=student.id, is_resolved=False).all()
    warning_count = len(personal_warnings)
    
    # 出勤率统计（最近30天）
    thirty_days_ago = datetime.now() - timedelta(days=30)
    total_attendance = Attendance.query.filter(
        Attendance.student_id == student.id,
        Attendance.attendance_date >= thirty_days_ago.date()
    ).count()
    present_attendance = Attendance.query.filter(
        Attendance.student_id == student.id,
        Attendance.attendance_date >= thirty_days_ago.date(),
        Attendance.status == 'present'
    ).count()
    
    attendance_rate = (present_attendance / total_attendance * 100) if total_attendance > 0 else 0
    
    # 待完成的作业
    pending_submissions = HomeworkSubmission.query.filter(
        HomeworkSubmission.student_id == student.id,
        HomeworkSubmission.score == None
    ).count()
    
    context = {
        'student': student,
        'total_grades': total_grades,
        'avg_score': round(avg_score, 2),
        'excellent_count': excellent_count,
        'good_count': good_count,
        'medium_count': medium_count,
        'pass_count': pass_count,
        'fail_count': fail_count,
        'personal_warnings': personal_warnings,
        'warning_count': warning_count,
        'attendance_rate': round(attendance_rate, 2),
        'pending_submissions': pending_submissions,
    }
    
    return render_template('main/student_dashboard.html', **context)

@main.route('/settings')
@login_required
def settings():
    """
    系统设置页面
    """
    return render_template('main/settings.html')

@main.route('/help')
@login_required
def help():
    """
    帮助页面
    """
    return render_template('main/help.html')

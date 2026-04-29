"""
数据导出工具
用于将数据导出为CSV或Excel格式
"""

import pandas as pd
import os
from datetime import datetime
from flask import current_app
from app import db
from app.models import Student, Course, Grade, Attendance, WarningRecord

def ensure_report_folder():
    """确保报表文件夹存在"""
    report_folder = current_app.config.get('REPORT_FOLDER', 'reports')
    if not os.path.exists(report_folder):
        os.makedirs(report_folder)
    return report_folder

def generate_filename(prefix, extension='xlsx'):
    """生成带时间戳的文件名"""
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    return f"{prefix}_{timestamp}.{extension}"

def export_students(search='', format='xlsx'):
    """
    导出学生数据
    """
    report_folder = ensure_report_folder()
    filename = generate_filename('students', format)
    file_path = os.path.join(report_folder, filename)
    
    # 查询数据
    query = Student.query
    if search:
        query = query.filter(
            db.or_(
                Student.name.contains(search),
                Student.student_id.contains(search),
                Student.class_name.contains(search),
                Student.major.contains(search)
            )
        )
    
    students = query.all()
    
    # 转换为DataFrame
    data = []
    for student in students:
        data.append({
            '学号': student.student_id,
            '姓名': student.name,
            '性别': student.gender or '',
            '出生日期': student.birth_date.strftime('%Y-%m-%d') if student.birth_date else '',
            '班级': student.class_name or '',
            '专业': student.major or '',
            '学院': student.college or '',
            '年级': student.grade or '',
            '电话': student.phone or '',
            '邮箱': student.email or '',
            '地址': student.address or ''
        })
    
    df = pd.DataFrame(data)
    
    # 导出
    if format == 'csv':
        df.to_csv(file_path, index=False, encoding='utf-8-sig')
    else:
        df.to_excel(file_path, index=False, sheet_name='学生数据')
    
    return file_path, filename

def export_courses(search='', format='xlsx'):
    """
    导出课程数据
    """
    report_folder = ensure_report_folder()
    filename = generate_filename('courses', format)
    file_path = os.path.join(report_folder, filename)
    
    query = Course.query
    if search:
        query = query.filter(
            db.or_(
                Course.course_name.contains(search),
                Course.course_code.contains(search),
                Course.teacher_name.contains(search),
                Course.department.contains(search)
            )
        )
    
    courses = query.all()
    
    data = []
    for course in courses:
        data.append({
            '课程代码': course.course_code,
            '课程名称': course.course_name,
            '学分': course.credits,
            '学时': course.hours or '',
            '授课教师': course.teacher_name or '',
            '所属院系': course.department or '',
            '学期': course.semester or '',
            '课程描述': course.description or ''
        })
    
    df = pd.DataFrame(data)
    
    if format == 'csv':
        df.to_csv(file_path, index=False, encoding='utf-8-sig')
    else:
        df.to_excel(file_path, index=False, sheet_name='课程数据')
    
    return file_path, filename

def export_grades(search='', format='xlsx'):
    """
    导出成绩数据
    """
    report_folder = ensure_report_folder()
    filename = generate_filename('grades', format)
    file_path = os.path.join(report_folder, filename)
    
    query = Grade.query.join(Student).join(Course)
    if search:
        query = query.filter(
            db.or_(
                Student.name.contains(search),
                Student.student_id.contains(search),
                Course.course_name.contains(search),
                Course.course_code.contains(search)
            )
        )
    
    grades = query.order_by(Grade.created_at.desc()).all()
    
    data = []
    for grade in grades:
        student = grade.student
        course = grade.course
        data.append({
            '学号': student.student_id,
            '姓名': student.name,
            '课程代码': course.course_code,
            '课程名称': course.course_name,
            '平时成绩': grade.regular_score or '',
            '期中成绩': grade.midterm_score or '',
            '期末成绩': grade.final_score or '',
            '总成绩': grade.total_score or '',
            '绩点': grade.gpa or '',
            '成绩等级': grade.score_level or '',
            '考试日期': grade.exam_date.strftime('%Y-%m-%d') if grade.exam_date else '',
            '学期': grade.semester or ''
        })
    
    df = pd.DataFrame(data)
    
    if format == 'csv':
        df.to_csv(file_path, index=False, encoding='utf-8-sig')
    else:
        df.to_excel(file_path, index=False, sheet_name='成绩数据')
    
    return file_path, filename

def export_attendances(search='', format='xlsx'):
    """
    导出签到数据
    """
    report_folder = ensure_report_folder()
    filename = generate_filename('attendances', format)
    file_path = os.path.join(report_folder, filename)
    
    query = Attendance.query.join(Student).join(Course)
    if search:
        query = query.filter(
            db.or_(
                Student.name.contains(search),
                Student.student_id.contains(search),
                Course.course_name.contains(search)
            )
        )
    
    attendances = query.order_by(Attendance.attendance_date.desc()).all()
    
    # 状态映射
    status_map = {
        'present': '出勤',
        'absent': '缺勤',
        'late': '迟到',
        'leave': '请假'
    }
    
    data = []
    for attendance in attendances:
        student = attendance.student
        course = attendance.course
        data.append({
            '学号': student.student_id,
            '姓名': student.name,
            '课程代码': course.course_code,
            '课程名称': course.course_name,
            '签到日期': attendance.attendance_date.strftime('%Y-%m-%d'),
            '签到状态': status_map.get(attendance.status, attendance.status),
            '第几节课': attendance.class_period or '',
            '学习时长(分钟)': attendance.duration or '',
            '备注': attendance.notes or ''
        })
    
    df = pd.DataFrame(data)
    
    if format == 'csv':
        df.to_csv(file_path, index=False, encoding='utf-8-sig')
    else:
        df.to_excel(file_path, index=False, sheet_name='签到数据')
    
    return file_path, filename

def export_warnings(format='xlsx'):
    """
    导出预警数据
    """
    report_folder = ensure_report_folder()
    filename = generate_filename('warnings', format)
    file_path = os.path.join(report_folder, filename)
    
    warnings = WarningRecord.query.order_by(WarningRecord.created_at.desc()).all()
    
    # 类型映射
    type_map = {
        'grade': '成绩',
        'attendance': '考勤',
        'homework': '作业',
        'overall': '综合'
    }
    
    # 级别映射
    level_map = {
        'high': '高风险',
        'medium': '中风险',
        'low': '低风险'
    }
    
    data = []
    for warning in warnings:
        student = warning.student
        course = warning.course
        
        data.append({
            '预警ID': warning.id,
            '学号': student.student_id if student else '',
            '姓名': student.name if student else '',
            '预警类型': type_map.get(warning.warning_type, warning.warning_type),
            '预警级别': level_map.get(warning.warning_level, warning.warning_level),
            '关联课程': course.course_name if course else '',
            '标题': warning.title,
            '描述': warning.description or '',
            '建议措施': warning.suggestion or '',
            '是否已读': '是' if warning.is_read else '否',
            '是否解决': '是' if warning.is_resolved else '否',
            '解决日期': warning.resolved_date.strftime('%Y-%m-%d %H:%M') if warning.resolved_date else '',
            '创建时间': warning.created_at.strftime('%Y-%m-%d %H:%M')
        })
    
    df = pd.DataFrame(data)
    
    if format == 'csv':
        df.to_csv(file_path, index=False, encoding='utf-8-sig')
    else:
        df.to_excel(file_path, index=False, sheet_name='预警数据')
    
    return file_path, filename

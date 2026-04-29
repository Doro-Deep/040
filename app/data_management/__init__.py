"""
数据管理蓝图
处理数据导入、导出和管理功能
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app import db
from app.models import (User, Student, Course, Enrollment, Grade, Attendance, 
                       Homework, HomeworkSubmission, KnowledgePoint, DataImportLog)
from app.auth import role_required
from app.utils.data_import import import_students, import_courses, import_grades, import_attendances, import_homeworks
from app.utils.data_export import export_students, export_courses, export_grades, export_attendances
import os
import pandas as pd
from datetime import datetime

data_management = Blueprint('data_management', __name__)

def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

def save_uploaded_file(file):
    """保存上传的文件并返回文件路径"""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # 添加时间戳避免重名
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        filename = f"{timestamp}_{filename}"
        upload_path = current_app.config['UPLOAD_FOLDER']
        
        # 确保上传目录存在
        if not os.path.exists(upload_path):
            os.makedirs(upload_path)
        
        file_path = os.path.join(upload_path, filename)
        file.save(file_path)
        return file_path, filename
    return None, None

@data_management.route('/')
@login_required
@role_required('admin', 'teacher')
def index():
    """
    数据管理首页
    """
    # 统计各类数据数量
    stats = {
        'students': Student.query.count(),
        'courses': Course.query.count(),
        'grades': Grade.query.count(),
        'attendances': Attendance.query.count(),
        'homeworks': Homework.query.count(),
    }
    
    # 最近的导入日志
    recent_imports = DataImportLog.query.order_by(DataImportLog.created_at.desc()).limit(10).all()
    
    return render_template('data_management/index.html', stats=stats, recent_imports=recent_imports)

# ==================== 学生数据管理 ====================

@data_management.route('/students')
@login_required
@role_required('admin', 'teacher')
def students():
    """
    学生列表
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    # 搜索功能
    search = request.args.get('search', '')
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
    
    pagination = query.order_by(Student.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    students = pagination.items
    
    return render_template('data_management/students.html', 
                          students=students, 
                          pagination=pagination, 
                          search=search)

@data_management.route('/students/import', methods=['POST'])
@login_required
@role_required('admin', 'teacher')
def import_students_data():
    """
    导入学生数据
    """
    if 'file' not in request.files:
        flash('没有选择文件', 'danger')
        return redirect(url_for('data_management.students'))
    
    file = request.files['file']
    
    if file.filename == '':
        flash('没有选择文件', 'danger')
        return redirect(url_for('data_management.students'))
    
    file_path, filename = save_uploaded_file(file)
    
    if not file_path:
        flash('文件类型不支持，请上传CSV或Excel文件', 'danger')
        return redirect(url_for('data_management.students'))
    
    try:
        # 调用导入函数
        result = import_students(file_path)
        
        # 记录导入日志
        import_log = DataImportLog(
            data_type='student',
            file_name=filename,
            file_path=file_path,
            total_records=result['total'],
            success_records=result['success'],
            failed_records=result['failed'],
            error_message=result.get('error', ''),
            created_by=current_user.id
        )
        db.session.add(import_log)
        db.session.commit()
        
        flash(f'导入完成！成功: {result["success"]}, 失败: {result["failed"]}', 'success' if result['failed'] == 0 else 'warning')
    except Exception as e:
        db.session.rollback()
        flash(f'导入失败：{str(e)}', 'danger')
    
    return redirect(url_for('data_management.students'))

@data_management.route('/students/export', methods=['GET'])
@login_required
@role_required('admin', 'teacher')
def export_students_data():
    """
    导出学生数据
    """
    try:
        # 搜索条件
        search = request.args.get('search', '')
        
        file_path, filename = export_students(search=search)
        
        return send_from_directory(
            current_app.config['REPORT_FOLDER'],
            filename,
            as_attachment=True
        )
    except Exception as e:
        flash(f'导出失败：{str(e)}', 'danger')
        return redirect(url_for('data_management.students'))

# ==================== 课程数据管理 ====================

@data_management.route('/courses')
@login_required
@role_required('admin', 'teacher')
def courses():
    """
    课程列表
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    search = request.args.get('search', '')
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
    
    pagination = query.order_by(Course.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    courses = pagination.items
    
    return render_template('data_management/courses.html', 
                          courses=courses, 
                          pagination=pagination, 
                          search=search)

@data_management.route('/courses/import', methods=['POST'])
@login_required
@role_required('admin', 'teacher')
def import_courses_data():
    """
    导入课程数据
    """
    if 'file' not in request.files:
        flash('没有选择文件', 'danger')
        return redirect(url_for('data_management.courses'))
    
    file = request.files['file']
    
    if file.filename == '':
        flash('没有选择文件', 'danger')
        return redirect(url_for('data_management.courses'))
    
    file_path, filename = save_uploaded_file(file)
    
    if not file_path:
        flash('文件类型不支持，请上传CSV或Excel文件', 'danger')
        return redirect(url_for('data_management.courses'))
    
    try:
        result = import_courses(file_path)
        
        import_log = DataImportLog(
            data_type='course',
            file_name=filename,
            file_path=file_path,
            total_records=result['total'],
            success_records=result['success'],
            failed_records=result['failed'],
            error_message=result.get('error', ''),
            created_by=current_user.id
        )
        db.session.add(import_log)
        db.session.commit()
        
        flash(f'导入完成！成功: {result["success"]}, 失败: {result["failed"]}', 'success' if result['failed'] == 0 else 'warning')
    except Exception as e:
        db.session.rollback()
        flash(f'导入失败：{str(e)}', 'danger')
    
    return redirect(url_for('data_management.courses'))

@data_management.route('/courses/export', methods=['GET'])
@login_required
@role_required('admin', 'teacher')
def export_courses_data():
    """
    导出课程数据
    """
    try:
        search = request.args.get('search', '')
        
        file_path, filename = export_courses(search=search)
        
        return send_from_directory(
            current_app.config['REPORT_FOLDER'],
            filename,
            as_attachment=True
        )
    except Exception as e:
        flash(f'导出失败：{str(e)}', 'danger')
        return redirect(url_for('data_management.courses'))

# ==================== 成绩数据管理 ====================

@data_management.route('/grades')
@login_required
@role_required('admin', 'teacher')
def grades():
    """
    成绩列表
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    search = request.args.get('search', '')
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
    
    pagination = query.order_by(Grade.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    grades = pagination.items
    
    return render_template('data_management/grades.html', 
                          grades=grades, 
                          pagination=pagination, 
                          search=search)

@data_management.route('/grades/import', methods=['POST'])
@login_required
@role_required('admin', 'teacher')
def import_grades_data():
    """
    导入成绩数据
    """
    if 'file' not in request.files:
        flash('没有选择文件', 'danger')
        return redirect(url_for('data_management.grades'))
    
    file = request.files['file']
    
    if file.filename == '':
        flash('没有选择文件', 'danger')
        return redirect(url_for('data_management.grades'))
    
    file_path, filename = save_uploaded_file(file)
    
    if not file_path:
        flash('文件类型不支持，请上传CSV或Excel文件', 'danger')
        return redirect(url_for('data_management.grades'))
    
    try:
        result = import_grades(file_path)
        
        import_log = DataImportLog(
            data_type='grade',
            file_name=filename,
            file_path=file_path,
            total_records=result['total'],
            success_records=result['success'],
            failed_records=result['failed'],
            error_message=result.get('error', ''),
            created_by=current_user.id
        )
        db.session.add(import_log)
        db.session.commit()
        
        flash(f'导入完成！成功: {result["success"]}, 失败: {result["failed"]}', 'success' if result['failed'] == 0 else 'warning')
    except Exception as e:
        db.session.rollback()
        flash(f'导入失败：{str(e)}', 'danger')
    
    return redirect(url_for('data_management.grades'))

@data_management.route('/grades/export', methods=['GET'])
@login_required
@role_required('admin', 'teacher')
def export_grades_data():
    """
    导出成绩数据
    """
    try:
        search = request.args.get('search', '')
        
        file_path, filename = export_grades(search=search)
        
        return send_from_directory(
            current_app.config['REPORT_FOLDER'],
            filename,
            as_attachment=True
        )
    except Exception as e:
        flash(f'导出失败：{str(e)}', 'danger')
        return redirect(url_for('data_management.grades'))

# ==================== 签到数据管理 ====================

@data_management.route('/attendances')
@login_required
@role_required('admin', 'teacher')
def attendances():
    """
    签到记录列表
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    search = request.args.get('search', '')
    query = Attendance.query.join(Student).join(Course)
    
    if search:
        query = query.filter(
            db.or_(
                Student.name.contains(search),
                Student.student_id.contains(search),
                Course.course_name.contains(search)
            )
        )
    
    pagination = query.order_by(Attendance.attendance_date.desc()).paginate(page=page, per_page=per_page, error_out=False)
    attendances = pagination.items
    
    return render_template('data_management/attendances.html', 
                          attendances=attendances, 
                          pagination=pagination, 
                          search=search)

@data_management.route('/attendances/import', methods=['POST'])
@login_required
@role_required('admin', 'teacher')
def import_attendances_data():
    """
    导入签到数据
    """
    if 'file' not in request.files:
        flash('没有选择文件', 'danger')
        return redirect(url_for('data_management.attendances'))
    
    file = request.files['file']
    
    if file.filename == '':
        flash('没有选择文件', 'danger')
        return redirect(url_for('data_management.attendances'))
    
    file_path, filename = save_uploaded_file(file)
    
    if not file_path:
        flash('文件类型不支持，请上传CSV或Excel文件', 'danger')
        return redirect(url_for('data_management.attendances'))
    
    try:
        result = import_attendances(file_path)
        
        import_log = DataImportLog(
            data_type='attendance',
            file_name=filename,
            file_path=file_path,
            total_records=result['total'],
            success_records=result['success'],
            failed_records=result['failed'],
            error_message=result.get('error', ''),
            created_by=current_user.id
        )
        db.session.add(import_log)
        db.session.commit()
        
        flash(f'导入完成！成功: {result["success"]}, 失败: {result["failed"]}', 'success' if result['failed'] == 0 else 'warning')
    except Exception as e:
        db.session.rollback()
        flash(f'导入失败：{str(e)}', 'danger')
    
    return redirect(url_for('data_management.attendances'))

@data_management.route('/attendances/export', methods=['GET'])
@login_required
@role_required('admin', 'teacher')
def export_attendances_data():
    """
    导出签到数据
    """
    try:
        search = request.args.get('search', '')
        
        file_path, filename = export_attendances(search=search)
        
        return send_from_directory(
            current_app.config['REPORT_FOLDER'],
            filename,
            as_attachment=True
        )
    except Exception as e:
        flash(f'导出失败：{str(e)}', 'danger')
        return redirect(url_for('data_management.attendances'))

# ==================== 单条数据管理 ====================

@data_management.route('/student/<int:student_id>')
@login_required
@role_required('admin', 'teacher')
def student_detail(student_id):
    """
    学生详情
    """
    student = Student.query.get_or_404(student_id)
    
    # 获取学生的成绩
    grades = Grade.query.filter_by(student_id=student.id).all()
    
    # 获取学生的选课
    enrollments = Enrollment.query.filter_by(student_id=student.id).all()
    
    # 获取学生的预警记录
    warnings = WarningRecord.query.filter_by(student_id=student.id).all()
    
    return render_template('data_management/student_detail.html',
                          student=student,
                          grades=grades,
                          enrollments=enrollments,
                          warnings=warnings)

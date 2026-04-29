"""
数据分析蓝图
提供成绩趋势分析、挂科风险预警、学习时长统计、知识点掌握度评估等功能
"""

from flask import Blueprint, render_template, request, jsonify, flash, send_from_directory, current_app
from flask_login import login_required, current_user
from app import db
from app.models import (Student, Course, Grade, Attendance, WarningRecord, 
                       Homework, HomeworkSubmission, KnowledgePoint, KnowledgeMastery)
from app.auth import role_required
from app.utils.analysis import (
    analyze_grade_trend, 
    analyze_attendance_rate, 
    analyze_fail_risk, 
    analyze_study_duration,
    analyze_knowledge_mastery,
    generate_grade_distribution,
    generate_course_comparison
)
from app.utils.report_generator import generate_student_report, generate_course_report, generate_warning_report
from datetime import datetime, timedelta
import os

analysis = Blueprint('analysis', __name__)

# ==================== 成绩分析 ====================

@analysis.route('/grades')
@login_required
@role_required('admin', 'teacher')
def grade_analysis():
    """
    成绩分析页面
    """
    # 获取所有课程
    courses = Course.query.all()
    
    # 获取所有学期
    semesters = db.session.query(Grade.semester).distinct().all()
    semesters = [s[0] for s in semesters if s[0]]
    
    # 默认统计数据
    grade_stats = get_grade_statistics()
    
    return render_template('analysis/grade_analysis.html',
                          courses=courses,
                          semesters=semesters,
                          **grade_stats)

def get_grade_statistics(course_id=None, semester=None):
    """
    获取成绩统计数据
    """
    query = Grade.query
    
    if course_id:
        query = query.filter_by(course_id=course_id)
    if semester:
        query = query.filter_by(semester=semester)
    
    grades = query.all()
    
    if not grades:
        return {
            'total_count': 0,
            'avg_score': 0,
            'max_score': 0,
            'min_score': 0,
            'excellent_count': 0,
            'good_count': 0,
            'medium_count': 0,
            'pass_count': 0,
            'fail_count': 0,
            'pass_rate': 0,
            'excellent_rate': 0
        }
    
    scores = [g.total_score for g in grades if g.total_score is not None]
    
    if not scores:
        return {
            'total_count': len(grades),
            'avg_score': 0,
            'max_score': 0,
            'min_score': 0,
            'excellent_count': 0,
            'good_count': 0,
            'medium_count': 0,
            'pass_count': 0,
            'fail_count': 0,
            'pass_rate': 0,
            'excellent_rate': 0
        }
    
    total_count = len(grades)
    avg_score = sum(scores) / len(scores)
    max_score = max(scores)
    min_score = min(scores)
    
    # 成绩分布
    excellent_count = sum(1 for s in scores if s >= 90)
    good_count = sum(1 for s in scores if 80 <= s < 90)
    medium_count = sum(1 for s in scores if 70 <= s < 80)
    pass_count = sum(1 for s in scores if 60 <= s < 70)
    fail_count = sum(1 for s in scores if s < 60)
    
    pass_rate = (total_count - fail_count) / total_count * 100 if total_count > 0 else 0
    excellent_rate = excellent_count / total_count * 100 if total_count > 0 else 0
    
    return {
        'total_count': total_count,
        'avg_score': round(avg_score, 2),
        'max_score': max_score,
        'min_score': min_score,
        'excellent_count': excellent_count,
        'good_count': good_count,
        'medium_count': medium_count,
        'pass_count': pass_count,
        'fail_count': fail_count,
        'pass_rate': round(pass_rate, 2),
        'excellent_rate': round(excellent_rate, 2)
    }

@analysis.route('/grades/api/trend')
@login_required
@role_required('admin', 'teacher')
def grade_trend_api():
    """
    成绩趋势分析API
    """
    course_id = request.args.get('course_id', type=int)
    student_id = request.args.get('student_id', type=int)
    
    # 调用分析函数
    trend_data = analyze_grade_trend(course_id=course_id, student_id=student_id)
    
    return jsonify(trend_data)

@analysis.route('/grades/api/distribution')
@login_required
@role_required('admin', 'teacher')
def grade_distribution_api():
    """
    成绩分布API
    """
    course_id = request.args.get('course_id', type=int)
    semester = request.args.get('semester')
    
    stats = get_grade_statistics(course_id=course_id, semester=semester)
    
    # 生成分布图数据
    distribution = generate_grade_distribution(course_id=course_id, semester=semester)
    
    return jsonify({
        'stats': stats,
        'distribution': distribution
    })

# ==================== 挂科风险预警 ====================

@analysis.route('/warnings')
@login_required
def warning_analysis():
    """
    预警分析页面
    """
    if current_user.role == 'student':
        # 学生只能看自己的预警
        student = Student.query.filter_by(user_id=current_user.id).first()
        if student:
            warnings = WarningRecord.query.filter_by(student_id=student.id).order_by(
                WarningRecord.created_at.desc()
            ).all()
        else:
            warnings = []
        
        # 统计
        high_count = sum(1 for w in warnings if w.warning_level == 'high' and not w.is_resolved)
        medium_count = sum(1 for w in warnings if w.warning_level == 'medium' and not w.is_resolved)
        low_count = sum(1 for w in warnings if w.warning_level == 'low' and not w.is_resolved)
        
        return render_template('analysis/student_warnings.html',
                              warnings=warnings,
                              high_count=high_count,
                              medium_count=medium_count,
                              low_count=low_count)
    else:
        # 管理员和教师查看所有预警
        page = request.args.get('page', 1, type=int)
        per_page = 20
        
        warning_level = request.args.get('level', '')
        warning_type = request.args.get('type', '')
        is_resolved = request.args.get('resolved', '')
        
        query = WarningRecord.query
        
        if warning_level:
            query = query.filter_by(warning_level=warning_level)
        if warning_type:
            query = query.filter_by(warning_type=warning_type)
        if is_resolved == 'yes':
            query = query.filter_by(is_resolved=True)
        elif is_resolved == 'no':
            query = query.filter_by(is_resolved=False)
        
        pagination = query.order_by(WarningRecord.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        warnings = pagination.items
        
        # 统计
        high_count = WarningRecord.query.filter_by(warning_level='high', is_resolved=False).count()
        medium_count = WarningRecord.query.filter_by(warning_level='medium', is_resolved=False).count()
        low_count = WarningRecord.query.filter_by(warning_level='low', is_resolved=False).count()
        
        # 运行风险分析
        risk_students = analyze_fail_risk()
        
        return render_template('analysis/warning_analysis.html',
                              warnings=warnings,
                              pagination=pagination,
                              high_count=high_count,
                              medium_count=medium_count,
                              low_count=low_count,
                              risk_students=risk_students,
                              warning_level=warning_level,
                              warning_type=warning_type,
                              is_resolved=is_resolved)

@analysis.route('/warning/<int:warning_id>/resolve', methods=['POST'])
@login_required
@role_required('admin', 'teacher')
def resolve_warning(warning_id):
    """
    标记预警为已解决
    """
    warning = WarningRecord.query.get_or_404(warning_id)
    warning.is_resolved = True
    warning.resolved_date = datetime.utcnow()
    
    db.session.commit()
    flash('预警已标记为已解决。', 'success')
    
    return redirect(request.referrer or url_for('analysis.warning_analysis'))

@analysis.route('/warning/<int:warning_id>/read', methods=['POST'])
@login_required
def mark_warning_read(warning_id):
    """
    标记预警为已读
    """
    warning = WarningRecord.query.get_or_404(warning_id)
    
    # 确保学生只能标记自己的预警
    if current_user.role == 'student':
        student = Student.query.filter_by(user_id=current_user.id).first()
        if not student or warning.student_id != student.id:
            flash('您没有权限操作此预警。', 'danger')
            return redirect(url_for('analysis.warning_analysis'))
    
    warning.is_read = True
    db.session.commit()
    
    return jsonify({'success': True})

# ==================== 学习时长统计 ====================

@analysis.route('/study-duration')
@login_required
def study_duration_analysis():
    """
    学习时长统计页面
    """
    if current_user.role == 'student':
        # 学生查看自己的学习时长
        student = Student.query.filter_by(user_id=current_user.id).first()
        if not student:
            flash('您的学生信息尚未完善。', 'warning')
            return render_template('analysis/study_duration.html')
        
        # 获取学习时长数据
        duration_data = analyze_study_duration(student_id=student.id)
        
        return render_template('analysis/student_study_duration.html',
                              duration_data=duration_data,
                              student=student)
    else:
        # 管理员和教师查看整体统计
        courses = Course.query.all()
        
        # 默认统计
        duration_stats = analyze_study_duration()
        
        return render_template('analysis/study_duration.html',
                              courses=courses,
                              **duration_stats)

@analysis.route('/study-duration/api')
@login_required
@role_required('admin', 'teacher')
def study_duration_api():
    """
    学习时长统计API
    """
    course_id = request.args.get('course_id', type=int)
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    duration_data = analyze_study_duration(
        course_id=course_id,
        start_date=start_date,
        end_date=end_date
    )
    
    return jsonify(duration_data)

# ==================== 知识点掌握度评估 ====================

@analysis.route('/knowledge')
@login_required
def knowledge_analysis():
    """
    知识点掌握度评估页面
    """
    if current_user.role == 'student':
        # 学生查看自己的知识点掌握情况
        student = Student.query.filter_by(user_id=current_user.id).first()
        if not student:
            flash('您的学生信息尚未完善。', 'warning')
            return render_template('analysis/knowledge.html')
        
        # 获取知识点掌握数据
        mastery_data = analyze_knowledge_mastery(student_id=student.id)
        
        return render_template('analysis/student_knowledge.html',
                              mastery_data=mastery_data,
                              student=student)
    else:
        # 管理员和教师查看整体统计
        courses = Course.query.all()
        
        return render_template('analysis/knowledge_analysis.html',
                              courses=courses)

@analysis.route('/knowledge/api')
@login_required
@role_required('admin', 'teacher')
def knowledge_api():
    """
    知识点掌握度API
    """
    course_id = request.args.get('course_id', type=int)
    
    mastery_data = analyze_knowledge_mastery(course_id=course_id)
    
    return jsonify(mastery_data)

# ==================== 报表生成 ====================

@analysis.route('/reports')
@login_required
@role_required('admin', 'teacher')
def reports():
    """
    报表生成页面
    """
    courses = Course.query.all()
    students = Student.query.all()
    
    return render_template('analysis/reports.html',
                          courses=courses,
                          students=students)

@analysis.route('/reports/student/<int:student_id>')
@login_required
@role_required('admin', 'teacher')
def generate_student_report_view(student_id):
    """
    生成学生个人分析报表
    """
    student = Student.query.get_or_404(student_id)
    
    try:
        file_path, filename = generate_student_report(student_id)
        
        return send_from_directory(
            current_app.config['REPORT_FOLDER'],
            filename,
            as_attachment=True
        )
    except Exception as e:
        flash(f'生成报表失败：{str(e)}', 'danger')
        return redirect(url_for('analysis.reports'))

@analysis.route('/reports/course/<int:course_id>')
@login_required
@role_required('admin', 'teacher')
def generate_course_report_view(course_id):
    """
    生成课程分析报表
    """
    course = Course.query.get_or_404(course_id)
    
    try:
        file_path, filename = generate_course_report(course_id)
        
        return send_from_directory(
            current_app.config['REPORT_FOLDER'],
            filename,
            as_attachment=True
        )
    except Exception as e:
        flash(f'生成报表失败：{str(e)}', 'danger')
        return redirect(url_for('analysis.reports'))

@analysis.route('/reports/warnings')
@login_required
@role_required('admin', 'teacher')
def generate_warning_report_view():
    """
    生成预警分析报表
    """
    try:
        file_path, filename = generate_warning_report()
        
        return send_from_directory(
            current_app.config['REPORT_FOLDER'],
            filename,
            as_attachment=True
        )
    except Exception as e:
        flash(f'生成报表失败：{str(e)}', 'danger')
        return redirect(url_for('analysis.reports'))

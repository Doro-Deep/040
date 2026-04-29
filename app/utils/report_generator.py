"""
报表生成工具
用于生成学生个人分析报表、课程分析报表、预警分析报表等
"""

import pandas as pd
import os
from datetime import datetime
from flask import current_app
from app import db
from app.models import (Student, Course, Grade, Attendance, WarningRecord, 
                       Homework, HomeworkSubmission, KnowledgePoint, KnowledgeMastery)
from app.utils.analysis import (
    analyze_grade_trend, 
    analyze_attendance_rate, 
    analyze_study_duration,
    analyze_knowledge_mastery,
    generate_grade_distribution
)
from app.utils.data_masking import mask_student_info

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

def generate_student_report(student_id):
    """
    生成学生个人分析报表
    
    参数:
        student_id: 学生ID
    
    返回:
        (文件路径, 文件名)
    """
    student = Student.query.get(student_id)
    if not student:
        raise ValueError(f"学生ID {student_id} 不存在")
    
    report_folder = ensure_report_folder()
    filename = generate_filename(f'student_report_{student.student_id}')
    file_path = os.path.join(report_folder, filename)
    
    # 创建Excel写入器
    with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
        
        # 1. 基本信息工作表
        basic_info = {
            '项目': ['学号', '姓名', '性别', '班级', '专业', '学院', '年级'],
            '内容': [
                student.student_id,
                student.name,
                student.gender or '未填写',
                student.class_name or '未填写',
                student.major or '未填写',
                student.college or '未填写',
                student.grade or '未填写'
            ]
        }
        df_basic = pd.DataFrame(basic_info)
        df_basic.to_excel(writer, sheet_name='基本信息', index=False)
        
        # 2. 成绩分析工作表
        grades = Grade.query.filter_by(student_id=student.id).all()
        
        if grades:
            grade_data = []
            for grade in grades:
                course = grade.course
                grade_data.append({
                    '课程代码': course.course_code if course else '',
                    '课程名称': course.course_name if course else '',
                    '学分': course.credits if course else 0,
                    '平时成绩': grade.regular_score or '',
                    '期中成绩': grade.midterm_score or '',
                    '期末成绩': grade.final_score or '',
                    '总成绩': grade.total_score or '',
                    '绩点': grade.gpa or '',
                    '成绩等级': grade.score_level or '',
                    '学期': grade.semester or ''
                })
            
            df_grades = pd.DataFrame(grade_data)
            df_grades.to_excel(writer, sheet_name='成绩明细', index=False)
            
            # 成绩统计
            scores = [g.total_score for g in grades if g.total_score is not None]
            if scores:
                grade_stats = {
                    '统计项': [
                        '总课程数', '平均分', '最高分', '最低分',
                        '优秀数(≥90)', '良好数(80-89)', '中等数(70-79)',
                        '及格数(60-69)', '不及格数(<60)', '通过率', '优秀率'
                    ],
                    '数值': [
                        len(grades),
                        round(sum(scores) / len(scores), 2),
                        max(scores),
                        min(scores),
                        sum(1 for s in scores if s >= 90),
                        sum(1 for s in scores if 80 <= s < 90),
                        sum(1 for s in scores if 70 <= s < 80),
                        sum(1 for s in scores if 60 <= s < 70),
                        sum(1 for s in scores if s < 60),
                        f"{round((len([s for s in scores if s >= 60]) / len(scores)) * 100, 2)}%",
                        f"{round((len([s for s in scores if s >= 90]) / len(scores)) * 100, 2)}%"
                    ]
                }
                df_grade_stats = pd.DataFrame(grade_stats)
                df_grade_stats.to_excel(writer, sheet_name='成绩统计', index=False)
        
        # 3. 出勤分析工作表
        attendance_stats = analyze_attendance_rate(student_id=student.id)
        
        attendance_data = {
            '统计项': [
                '总签到次数', '出勤次数', '迟到次数', '缺勤次数', '请假次数',
                '出勤率', '严格出勤率'
            ],
            '数值': [
                attendance_stats['total_count'],
                attendance_stats['present_count'],
                attendance_stats['late_count'],
                attendance_stats['absent_count'],
                attendance_stats['leave_count'],
                f"{attendance_stats['attendance_rate']}%",
                f"{attendance_stats['strict_attendance_rate']}%"
            ]
        }
        df_attendance = pd.DataFrame(attendance_data)
        df_attendance.to_excel(writer, sheet_name='出勤统计', index=False)
        
        # 4. 学习时长统计工作表
        duration_stats = analyze_study_duration(student_id=student.id)
        
        duration_data = {
            '统计项': [
                '总学习时长(分钟)', '总学习时长(小时)', '学习天数',
                '日均学习时长(分钟)', '日均学习时长(小时)'
            ],
            '数值': [
                duration_stats['total_duration_minutes'],
                duration_stats['total_duration_hours'],
                duration_stats['days_count'],
                duration_stats['avg_daily_duration_minutes'],
                duration_stats['avg_daily_duration_hours']
            ]
        }
        df_duration = pd.DataFrame(duration_data)
        df_duration.to_excel(writer, sheet_name='学习时长', index=False)
        
        # 5. 知识点掌握度工作表
        mastery_stats = analyze_knowledge_mastery(student_id=student.id)
        
        if mastery_stats['course_mastery']:
            mastery_data = []
            for course_data in mastery_stats['course_mastery']:
                for kp in course_data['knowledge_points']:
                    mastery_data.append({
                        '课程名称': course_data['course_name'],
                        '知识点': kp['name'],
                        '掌握度分数': kp['mastery_score'],
                        '掌握等级': kp['mastery_level'],
                        '练习次数': kp['practice_count'],
                        '正确次数': kp['correct_count']
                    })
            
            df_mastery = pd.DataFrame(mastery_data)
            df_mastery.to_excel(writer, sheet_name='知识点掌握', index=False)
        
        # 6. 预警记录工作表
        warnings = WarningRecord.query.filter_by(student_id=student.id).order_by(
            WarningRecord.created_at.desc()
        ).all()
        
        if warnings:
            # 类型映射
            type_map = {
                'grade': '成绩',
                'attendance': '考勤',
                'homework': '作业',
                'overall': '综合'
            }
            level_map = {
                'high': '高风险',
                'medium': '中风险',
                'low': '低风险'
            }
            
            warning_data = []
            for warning in warnings:
                course = warning.course
                warning_data.append({
                    '预警类型': type_map.get(warning.warning_type, warning.warning_type),
                    '预警级别': level_map.get(warning.warning_level, warning.warning_level),
                    '关联课程': course.course_name if course else '',
                    '标题': warning.title,
                    '描述': warning.description or '',
                    '建议措施': warning.suggestion or '',
                    '是否已读': '是' if warning.is_read else '否',
                    '是否解决': '是' if warning.is_resolved else '否',
                    '创建时间': warning.created_at.strftime('%Y-%m-%d %H:%M')
                })
            
            df_warnings = pd.DataFrame(warning_data)
            df_warnings.to_excel(writer, sheet_name='预警记录', index=False)
        
        # 7. 作业情况工作表
        homework_submissions = HomeworkSubmission.query.filter_by(student_id=student.id).all()
        
        if homework_submissions:
            homework_data = []
            for submission in homework_submissions:
                homework = submission.homework
                course = homework.course if homework else None
                
                homework_data.append({
                    '课程名称': course.course_name if course else '',
                    '作业标题': homework.title if homework else '',
                    '提交时间': submission.submit_time.strftime('%Y-%m-%d %H:%M') if submission.submit_time else '',
                    '成绩': submission.score or '',
                    '是否迟交': '是' if submission.is_late else '否'
                })
            
            df_homework = pd.DataFrame(homework_data)
            df_homework.to_excel(writer, sheet_name='作业情况', index=False)
        
        # 8. 报表概览工作表
        overview_data = {
            '报表类型': ['学生个人分析报表'],
            '学生姓名': [student.name],
            '学号': [student.student_id],
            '生成时间': [datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
        }
        df_overview = pd.DataFrame(overview_data)
        df_overview.to_excel(writer, sheet_name='报表概览', index=False)
    
    return file_path, filename

def generate_course_report(course_id):
    """
    生成课程分析报表
    
    参数:
        course_id: 课程ID
    
    返回:
        (文件路径, 文件名)
    """
    course = Course.query.get(course_id)
    if not course:
        raise ValueError(f"课程ID {course_id} 不存在")
    
    report_folder = ensure_report_folder()
    filename = generate_filename(f'course_report_{course.course_code}')
    file_path = os.path.join(report_folder, filename)
    
    with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
        
        # 1. 课程基本信息
        course_info = {
            '项目': ['课程代码', '课程名称', '学分', '学时', '授课教师', '所属院系', '学期'],
            '内容': [
                course.course_code,
                course.course_name,
                course.credits,
                course.hours or '未设置',
                course.teacher_name or '未设置',
                course.department or '未设置',
                course.semester or '未设置'
            ]
        }
        df_course = pd.DataFrame(course_info)
        df_course.to_excel(writer, sheet_name='课程信息', index=False)
        
        # 2. 成绩统计
        grades = Grade.query.filter_by(course_id=course.id).all()
        
        if grades:
            scores = [g.total_score for g in grades if g.total_score is not None]
            
            if scores:
                grade_stats = {
                    '统计项': [
                        '学生人数', '平均分', '最高分', '最低分',
                        '优秀数(≥90)', '良好数(80-89)', '中等数(70-79)',
                        '及格数(60-69)', '不及格数(<60)', '通过率', '优秀率'
                    ],
                    '数值': [
                        len(grades),
                        round(sum(scores) / len(scores), 2),
                        max(scores),
                        min(scores),
                        sum(1 for s in scores if s >= 90),
                        sum(1 for s in scores if 80 <= s < 90),
                        sum(1 for s in scores if 70 <= s < 80),
                        sum(1 for s in scores if 60 <= s < 70),
                        sum(1 for s in scores if s < 60),
                        f"{round((len([s for s in scores if s >= 60]) / len(scores)) * 100, 2)}%",
                        f"{round((len([s for s in scores if s >= 90]) / len(scores)) * 100, 2)}%"
                    ]
                }
                df_grade_stats = pd.DataFrame(grade_stats)
                df_grade_stats.to_excel(writer, sheet_name='成绩统计', index=False)
            
            # 成绩明细表（脱敏）
            grade_data = []
            for grade in grades:
                student = grade.student
                masked_student = mask_student_info(student)
                
                grade_data.append({
                    '学号': masked_student['student_id'],
                    '姓名': masked_student['name'],
                    '班级': student.class_name or '',
                    '平时成绩': grade.regular_score or '',
                    '期中成绩': grade.midterm_score or '',
                    '期末成绩': grade.final_score or '',
                    '总成绩': grade.total_score or '',
                    '绩点': grade.gpa or '',
                    '成绩等级': grade.score_level or ''
                })
            
            df_grades = pd.DataFrame(grade_data)
            df_grades.to_excel(writer, sheet_name='成绩明细', index=False)
        
        # 3. 出勤统计
        attendance_stats = analyze_attendance_rate(course_id=course.id)
        
        attendance_data = {
            '统计项': [
                '总签到记录数', '出勤次数', '迟到次数', '缺勤次数', '请假次数',
                '出勤率', '严格出勤率'
            ],
            '数值': [
                attendance_stats['total_count'],
                attendance_stats['present_count'],
                attendance_stats['late_count'],
                attendance_stats['absent_count'],
                attendance_stats['leave_count'],
                f"{attendance_stats['attendance_rate']}%",
                f"{attendance_stats['strict_attendance_rate']}%"
            ]
        }
        df_attendance = pd.DataFrame(attendance_data)
        df_attendance.to_excel(writer, sheet_name='出勤统计', index=False)
        
        # 4. 知识点掌握度
        mastery_stats = analyze_knowledge_mastery(course_id=course.id)
        
        if mastery_stats['course_mastery']:
            mastery_data = []
            for course_data in mastery_stats['course_mastery']:
                for kp in course_data['knowledge_points']:
                    mastery_data.append({
                        '知识点': kp['name'],
                        '掌握度分数': kp['mastery_score'],
                        '掌握等级': kp['mastery_level'],
                        '练习次数': kp['practice_count'],
                        '正确次数': kp['correct_count']
                    })
            
            df_mastery = pd.DataFrame(mastery_data)
            df_mastery.to_excel(writer, sheet_name='知识点掌握', index=False)
        
        # 5. 报表概览
        overview_data = {
            '报表类型': ['课程分析报表'],
            '课程名称': [course.course_name],
            '课程代码': [course.course_code],
            '生成时间': [datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
        }
        df_overview = pd.DataFrame(overview_data)
        df_overview.to_excel(writer, sheet_name='报表概览', index=False)
    
    return file_path, filename

def generate_warning_report(student_ids=None):
    """
    生成预警分析报表
    
    参数:
        student_ids: 学生ID列表（可选，用于权限过滤）
    
    返回:
        (文件路径, 文件名)
    """
    report_folder = ensure_report_folder()
    filename = generate_filename('warning_report')
    file_path = os.path.join(report_folder, filename)
    
    query = WarningRecord.query
    
    if student_ids is not None:
        if not student_ids:
            warnings = []
        else:
            query = query.filter(WarningRecord.student_id.in_(student_ids))
            warnings = query.order_by(WarningRecord.created_at.desc()).all()
    else:
        warnings = WarningRecord.query.order_by(WarningRecord.created_at.desc()).all()
    
    # 统计数据
    total_count = len(warnings)
    unresolved_count = sum(1 for w in warnings if not w.is_resolved)
    high_count = sum(1 for w in warnings if w.warning_level == 'high')
    medium_count = sum(1 for w in warnings if w.warning_level == 'medium')
    low_count = sum(1 for w in warnings if w.warning_level == 'low')
    
    # 按类型统计
    type_count = {
        'grade': sum(1 for w in warnings if w.warning_type == 'grade'),
        'attendance': sum(1 for w in warnings if w.warning_type == 'attendance'),
        'homework': sum(1 for w in warnings if w.warning_type == 'homework'),
        'overall': sum(1 for w in warnings if w.warning_type == 'overall')
    }
    
    with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
        
        # 1. 预警统计
        stats_data = {
            '统计项': [
                '总预警数', '未解决预警数', '高风险预警数', '中风险预警数', '低风险预警数',
                '成绩类预警数', '考勤类预警数', '作业类预警数', '综合类预警数'
            ],
            '数值': [
                total_count,
                unresolved_count,
                high_count,
                medium_count,
                low_count,
                type_count['grade'],
                type_count['attendance'],
                type_count['homework'],
                type_count['overall']
            ]
        }
        df_stats = pd.DataFrame(stats_data)
        df_stats.to_excel(writer, sheet_name='预警统计', index=False)
        
        # 2. 预警明细（脱敏）
        if warnings:
            type_map = {
                'grade': '成绩',
                'attendance': '考勤',
                'homework': '作业',
                'overall': '综合'
            }
            level_map = {
                'high': '高风险',
                'medium': '中风险',
                'low': '低风险'
            }
            
            warning_data = []
            for warning in warnings:
                student = warning.student
                course = warning.course
                
                masked_student = mask_student_info(student) if student else {}
                
                warning_data.append({
                    '预警ID': warning.id,
                    '学生姓名': masked_student.get('name', ''),
                    '学号': masked_student.get('student_id', ''),
                    '预警类型': type_map.get(warning.warning_type, warning.warning_type),
                    '预警级别': level_map.get(warning.warning_level, warning.warning_level),
                    '关联课程': course.course_name if course else '',
                    '标题': warning.title,
                    '描述': warning.description or '',
                    '建议措施': warning.suggestion or '',
                    '是否已读': '是' if warning.is_read else '否',
                    '是否解决': '是' if warning.is_resolved else '否',
                    '创建时间': warning.created_at.strftime('%Y-%m-%d %H:%M')
                })
            
            df_warnings = pd.DataFrame(warning_data)
            df_warnings.to_excel(writer, sheet_name='预警明细', index=False)
        
        # 3. 报表概览
        overview_data = {
            '报表类型': ['预警分析报表'],
            '生成时间': [datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
            '总预警数': [total_count],
            '未解决预警数': [unresolved_count]
        }
        df_overview = pd.DataFrame(overview_data)
        df_overview.to_excel(writer, sheet_name='报表概览', index=False)
    
    return file_path, filename

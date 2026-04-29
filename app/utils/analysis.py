"""
数据分析工具函数
包含成绩趋势分析、挂科风险预警、学习时长统计、知识点掌握度评估等功能
"""

from datetime import datetime, timedelta
from sqlalchemy import func, case, and_
from app import db
from app.models import (Student, Course, Grade, Attendance, WarningRecord, 
                       Homework, HomeworkSubmission, KnowledgePoint, KnowledgeMastery, Enrollment)
from app.utils.data_masking import mask_student_info

def analyze_grade_trend(course_id=None, student_id=None, semesters=None):
    """
    分析成绩趋势
    按学期/课程分析成绩变化趋势
    
    参数:
        course_id: 课程ID（可选）
        student_id: 学生ID（可选）
        semesters: 学期列表（可选）
    
    返回:
        包含趋势数据的字典
    """
    query = db.session.query(
        Grade.semester,
        func.count(Grade.id).label('total_count'),
        func.avg(Grade.total_score).label('avg_score'),
        func.max(Grade.total_score).label('max_score'),
        func.min(Grade.total_score).label('min_score'),
        func.sum(case((Grade.total_score >= 60, 1), else_=0)).label('pass_count'),
        func.sum(case((Grade.total_score >= 90, 1), else_=0)).label('excellent_count')
    )
    
    # 应用过滤条件
    if course_id:
        query = query.filter(Grade.course_id == course_id)
    if student_id:
        query = query.filter(Grade.student_id == student_id)
    if semesters:
        query = query.filter(Grade.semester.in_(semesters))
    
    # 按学期分组排序
    query = query.group_by(Grade.semester).order_by(Grade.semester)
    
    results = query.all()
    
    # 构建趋势数据
    trend_data = {
        'semesters': [],
        'avg_scores': [],
        'pass_rates': [],
        'excellent_rates': [],
        'max_scores': [],
        'min_scores': [],
        'total_counts': []
    }
    
    for result in results:
        if result.semester:
            trend_data['semesters'].append(result.semester)
            trend_data['avg_scores'].append(round(result.avg_score, 2) if result.avg_score else 0)
            trend_data['max_scores'].append(result.max_score if result.max_score else 0)
            trend_data['min_scores'].append(result.min_score if result.min_score else 0)
            trend_data['total_counts'].append(result.total_count)
            
            # 计算通过率和优秀率
            pass_rate = (result.pass_count / result.total_count * 100) if result.total_count > 0 else 0
            excellent_rate = (result.excellent_count / result.total_count * 100) if result.total_count > 0 else 0
            
            trend_data['pass_rates'].append(round(pass_rate, 2))
            trend_data['excellent_rates'].append(round(excellent_rate, 2))
    
    return trend_data

def generate_grade_distribution(course_id=None, semester=None):
    """
    生成成绩分布数据
    
    参数:
        course_id: 课程ID（可选）
        semester: 学期（可选）
    
    返回:
        包含成绩分布的字典
    """
    query = Grade.query
    
    if course_id:
        query = query.filter_by(course_id=course_id)
    if semester:
        query = query.filter_by(semester=semester)
    
    grades = query.all()
    
    # 初始化分布统计
    distribution = {
        'excellent': 0,    # 90-100
        'good': 0,         # 80-89
        'medium': 0,       # 70-79
        'pass': 0,         # 60-69
        'fail': 0          # 0-59
    }
    
    for grade in grades:
        if grade.total_score is None:
            continue
        
        score = grade.total_score
        if score >= 90:
            distribution['excellent'] += 1
        elif score >= 80:
            distribution['good'] += 1
        elif score >= 70:
            distribution['medium'] += 1
        elif score >= 60:
            distribution['pass'] += 1
        else:
            distribution['fail'] += 1
    
    return distribution

def generate_course_comparison():
    """
    生成课程对比数据
    比较各课程的平均成绩、通过率等指标
    
    返回:
        包含课程对比数据的列表
    """
    query = db.session.query(
        Course.id,
        Course.course_code,
        Course.course_name,
        Course.credits,
        func.count(Grade.id).label('student_count'),
        func.avg(Grade.total_score).label('avg_score'),
        func.sum(case((Grade.total_score >= 60, 1), else_=0)).label('pass_count'),
        func.sum(case((Grade.total_score >= 90, 1), else_=0)).label('excellent_count')
    ).join(Grade, Course.id == Grade.course_id).group_by(Course.id)
    
    results = query.all()
    
    course_data = []
    for result in results:
        pass_rate = (result.pass_count / result.student_count * 100) if result.student_count > 0 else 0
        excellent_rate = (result.excellent_count / result.student_count * 100) if result.student_count > 0 else 0
        
        course_data.append({
            'id': result.id,
            'course_code': result.course_code,
            'course_name': result.course_name,
            'credits': result.credits,
            'student_count': result.student_count,
            'avg_score': round(result.avg_score, 2) if result.avg_score else 0,
            'pass_rate': round(pass_rate, 2),
            'excellent_rate': round(excellent_rate, 2)
        })
    
    return course_data

def analyze_attendance_rate(course_id=None, student_id=None, start_date=None, end_date=None):
    """
    分析出勤率
    
    参数:
        course_id: 课程ID（可选）
        student_id: 学生ID（可选）
        start_date: 开始日期（可选）
        end_date: 结束日期（可选）
    
    返回:
        包含出勤率数据的字典
    """
    query = Attendance.query
    
    if course_id:
        query = query.filter_by(course_id=course_id)
    if student_id:
        query = query.filter_by(student_id=student_id)
    if start_date:
        query = query.filter(Attendance.attendance_date >= start_date)
    if end_date:
        query = query.filter(Attendance.attendance_date <= end_date)
    
    attendances = query.all()
    
    # 统计
    total_count = len(attendances)
    present_count = sum(1 for a in attendances if a.status == 'present')
    late_count = sum(1 for a in attendances if a.status == 'late')
    absent_count = sum(1 for a in attendances if a.status == 'absent')
    leave_count = sum(1 for a in attendances if a.status == 'leave')
    
    # 计算出勤率（出勤+迟到+请假视为有效出勤）
    effective_count = present_count + late_count + leave_count
    attendance_rate = (effective_count / total_count * 100) if total_count > 0 else 0
    
    # 计算严格出勤率（仅出勤）
    strict_attendance_rate = (present_count / total_count * 100) if total_count > 0 else 0
    
    return {
        'total_count': total_count,
        'present_count': present_count,
        'late_count': late_count,
        'absent_count': absent_count,
        'leave_count': leave_count,
        'attendance_rate': round(attendance_rate, 2),
        'strict_attendance_rate': round(strict_attendance_rate, 2)
    }

def get_teacher_courses(user):
    """
    获取教师教授的课程列表
    基于 Course.teacher_name 匹配 User.name
    
    参数:
        user: 当前用户对象
    
    返回:
        课程ID列表，如果是管理员则返回None（表示所有课程）
    """
    if user.has_role('admin'):
        return None
    
    if user.has_role('teacher'):
        courses = Course.query.filter_by(teacher_name=user.name).all()
        return [course.id for course in courses]
    
    return []

def get_teacher_students(user, course_ids=None):
    """
    获取教师有权限查看的学生列表
    通过选课记录关联课程和学生
    
    参数:
        user: 当前用户对象
        course_ids: 课程ID列表（可选，不传则自动获取）
    
    返回:
        学生ID列表，如果是管理员则返回None（表示所有学生）
    """
    if user.has_role('admin'):
        return None
    
    if course_ids is None:
        course_ids = get_teacher_courses(user)
    
    if not course_ids:
        return []
    
    enrollments = Enrollment.query.filter(Enrollment.course_id.in_(course_ids)).all()
    student_ids = [e.student_id for e in enrollments]
    
    grades = Grade.query.filter(Grade.course_id.in_(course_ids)).all()
    for grade in grades:
        if grade.student_id not in student_ids:
            student_ids.append(grade.student_id)
    
    return student_ids

def analyze_fail_risk(threshold_score=60, threshold_attendance=0.7, threshold_homework=0.6, user=None, course_ids=None, student_ids=None):
    """
    分析挂科风险
    基于成绩、出勤率、作业完成率综合评估
    
    参数:
        threshold_score: 成绩阈值（默认60分）
        threshold_attendance: 出勤率阈值（默认70%）
        threshold_homework: 作业完成率阈值（默认60%）
        user: 当前用户对象（用于权限过滤）
        course_ids: 课程ID列表（可选）
        student_ids: 学生ID列表（可选，用于权限过滤）
    
    返回:
        包含风险学生列表的字典
    """
    query = Student.query
    
    if student_ids is not None:
        if not student_ids:
            return {
                'high_risk': [],
                'medium_risk': [],
                'low_risk': [],
                'total_at_risk': 0
            }
        query = query.filter(Student.id.in_(student_ids))
    
    students = query.all()
    
    risk_students = []
    
    for student in students:
        # 分析该学生的风险因素
        risk_factors = []
        risk_score = 0
        risk_level = 'low'
        
        # 1. 成绩风险
        grades = Grade.query.filter_by(student_id=student.id).all()
        
        if grades:
            # 不及格课程数
            fail_count = sum(1 for g in grades if g.total_score and g.total_score < threshold_score)
            # 平均成绩
            avg_score = sum(g.total_score for g in grades if g.total_score) / len([g for g in grades if g.total_score]) if [g for g in grades if g.total_score] else 0
            
            if fail_count > 0:
                risk_factors.append(f'有 {fail_count} 门课程不及格')
                risk_score += fail_count * 20
            
            if avg_score < 65:
                risk_factors.append(f'平均成绩较低: {round(avg_score, 1)}分')
                risk_score += 15
        
        # 2. 出勤风险（最近30天）
        thirty_days_ago = datetime.now() - timedelta(days=30)
        attendance_stats = analyze_attendance_rate(
            student_id=student.id,
            start_date=thirty_days_ago.date()
        )
        
        if attendance_stats['total_count'] > 0:
            attendance_rate = attendance_stats['attendance_rate']
            
            if attendance_rate < threshold_attendance * 100:
                risk_factors.append(f'出勤率较低: {round(attendance_rate, 1)}%')
                risk_score += 25
                
                if attendance_rate < threshold_attendance * 100 * 0.8:
                    risk_score += 15
        
        # 3. 作业风险
        homework_submissions = HomeworkSubmission.query.filter_by(student_id=student.id).all()
        
        if homework_submissions:
            total_homeworks = len(homework_submissions)
            submitted_count = sum(1 for h in homework_submissions if h.submit_time)
            late_count = sum(1 for h in homework_submissions if h.is_late)
            
            submission_rate = submitted_count / total_homeworks * 100 if total_homeworks > 0 else 100
            
            if submission_rate < threshold_homework * 100:
                risk_factors.append(f'作业提交率较低: {round(submission_rate, 1)}%')
                risk_score += 20
            
            if late_count > 0:
                risk_factors.append(f'有 {late_count} 次迟交作业')
                risk_score += late_count * 5
        
        # 确定风险等级
        if risk_score >= 50:
            risk_level = 'high'
        elif risk_score >= 25:
            risk_level = 'medium'
        elif risk_score > 0:
            risk_level = 'low'
        
        # 如果有风险因素，添加到风险学生列表
        if risk_factors:
            # 使用数据脱敏
            masked_student = mask_student_info(student)
            
            risk_students.append({
                'student_id': student.id,
                'student_code': student.student_id,
                'name': masked_student['name'],
                'risk_score': risk_score,
                'risk_level': risk_level,
                'risk_factors': risk_factors,
                'class_name': student.class_name,
                'major': student.major
            })
    
    # 按风险分数排序
    risk_students.sort(key=lambda x: x['risk_score'], reverse=True)
    
    return {
        'high_risk': [s for s in risk_students if s['risk_level'] == 'high'],
        'medium_risk': [s for s in risk_students if s['risk_level'] == 'medium'],
        'low_risk': [s for s in risk_students if s['risk_level'] == 'low'],
        'total_at_risk': len(risk_students)
    }

def analyze_study_duration(student_id=None, course_id=None, start_date=None, end_date=None, user=None, course_ids=None):
    """
    分析学习时长
    基于签到记录的时长统计
    
    参数:
        student_id: 学生ID（可选）
        course_id: 课程ID（可选）
        start_date: 开始日期（可选）
        end_date: 结束日期（可选）
        user: 当前用户对象（用于权限过滤）
        course_ids: 课程ID列表（可选，用于权限过滤）
    
    返回:
        包含学习时长统计的字典
    """
    query = Attendance.query
    
    if student_id:
        query = query.filter_by(student_id=student_id)
    
    if course_id:
        query = query.filter_by(course_id=course_id)
    elif course_ids is not None:
        if not course_ids:
            return {
                'total_duration_minutes': 0,
                'total_duration_hours': 0,
                'days_count': 0,
                'avg_daily_duration_minutes': 0,
                'avg_daily_duration_hours': 0,
                'daily_stats': {},
                'course_stats': []
            }
        query = query.filter(Attendance.course_id.in_(course_ids))
    elif user and not user.has_role('admin'):
        teacher_course_ids = get_teacher_courses(user)
        if teacher_course_ids is not None and not teacher_course_ids:
            return {
                'total_duration_minutes': 0,
                'total_duration_hours': 0,
                'days_count': 0,
                'avg_daily_duration_minutes': 0,
                'avg_daily_duration_hours': 0,
                'daily_stats': {},
                'course_stats': []
            }
        if teacher_course_ids:
            query = query.filter(Attendance.course_id.in_(teacher_course_ids))
    
    if start_date:
        query = query.filter(Attendance.attendance_date >= start_date)
    if end_date:
        query = query.filter(Attendance.attendance_date <= end_date)
    
    # 只统计出勤和迟到的记录
    query = query.filter(Attendance.status.in_(['present', 'late']))
    
    attendances = query.all()
    
    # 总学习时长（分钟）
    total_duration = sum(a.duration for a in attendances if a.duration)
    
    # 按日期统计
    daily_stats = {}
    for attendance in attendances:
        date_str = str(attendance.attendance_date)
        if date_str not in daily_stats:
            daily_stats[date_str] = {
                'duration': 0,
                'count': 0
            }
        if attendance.duration:
            daily_stats[date_str]['duration'] += attendance.duration
        daily_stats[date_str]['count'] += 1
    
    # 按课程统计
    course_stats = {}
    if not course_id:
        for attendance in attendances:
            course = attendance.course
            if course:
                if course.id not in course_stats:
                    course_stats[course.id] = {
                        'course_code': course.course_code,
                        'course_name': course.course_name,
                        'duration': 0,
                        'count': 0
                    }
                if attendance.duration:
                    course_stats[course.id]['duration'] += attendance.duration
                course_stats[course.id]['count'] += 1
    
    # 计算平均时长
    days_count = len(daily_stats)
    avg_daily_duration = total_duration / days_count if days_count > 0 else 0
    
    return {
        'total_duration_minutes': total_duration,
        'total_duration_hours': round(total_duration / 60, 2),
        'days_count': days_count,
        'avg_daily_duration_minutes': round(avg_daily_duration, 2),
        'avg_daily_duration_hours': round(avg_daily_duration / 60, 2),
        'daily_stats': daily_stats,
        'course_stats': list(course_stats.values()) if course_stats else []
    }

def analyze_knowledge_mastery(student_id=None, course_id=None, user=None, course_ids=None):
    """
    分析知识点掌握度
    
    参数:
        student_id: 学生ID（可选）
        course_id: 课程ID（可选）
        user: 当前用户对象（用于权限过滤）
        course_ids: 课程ID列表（可选，用于权限过滤）
    
    返回:
        包含知识点掌握度数据的字典
    """
    query = db.session.query(KnowledgeMastery, KnowledgePoint, Student)
    
    query = query.join(KnowledgePoint, KnowledgeMastery.knowledge_point_id == KnowledgePoint.id)
    query = query.join(Student, KnowledgeMastery.student_id == Student.id)
    
    if student_id:
        query = query.filter(KnowledgeMastery.student_id == student_id)
    
    if course_id:
        query = query.filter(KnowledgePoint.course_id == course_id)
    elif course_ids is not None:
        if not course_ids:
            return {
                'course_mastery': [],
                'overall_avg_mastery': 0,
                'level_distribution': {
                    '熟练掌握': 0,
                    '基本掌握': 0,
                    '初步掌握': 0,
                    '未掌握': 0
                },
                'total_knowledge_points': 0
            }
        query = query.filter(KnowledgePoint.course_id.in_(course_ids))
    elif user and not user.has_role('admin'):
        teacher_course_ids = get_teacher_courses(user)
        if teacher_course_ids is not None and not teacher_course_ids:
            return {
                'course_mastery': [],
                'overall_avg_mastery': 0,
                'level_distribution': {
                    '熟练掌握': 0,
                    '基本掌握': 0,
                    '初步掌握': 0,
                    '未掌握': 0
                },
                'total_knowledge_points': 0
            }
        if teacher_course_ids:
            query = query.filter(KnowledgePoint.course_id.in_(teacher_course_ids))
    
    results = query.all()
    
    # 按课程分组
    course_mastery = {}
    
    for mastery, knowledge_point, student in results:
        course = knowledge_point.course
        
        if course.id not in course_mastery:
            course_mastery[course.id] = {
                'course_code': course.course_code,
                'course_name': course.course_name,
                'knowledge_points': [],
                'avg_mastery': 0
            }
        
        # 使用数据脱敏
        masked_student = mask_student_info(student) if not student_id else None
        
        course_mastery[course.id]['knowledge_points'].append({
            'knowledge_point_id': knowledge_point.id,
            'name': knowledge_point.name,
            'difficulty': knowledge_point.difficulty,
            'importance': knowledge_point.importance,
            'mastery_score': mastery.mastery_score,
            'mastery_level': mastery.mastery_level,
            'practice_count': mastery.practice_count,
            'correct_count': mastery.correct_count,
            'student_name': masked_student['name'] if masked_student else student.name,
            'student_id': student.student_id
        })
    
    # 计算每个课程的平均掌握度
    for course_id, data in course_mastery.items():
        if data['knowledge_points']:
            avg_score = sum(kp['mastery_score'] for kp in data['knowledge_points']) / len(data['knowledge_points'])
            data['avg_mastery'] = round(avg_score, 2)
    
    # 整体统计
    all_mastery_scores = []
    for data in course_mastery.values():
        for kp in data['knowledge_points']:
            all_mastery_scores.append(kp['mastery_score'])
    
    overall_avg = sum(all_mastery_scores) / len(all_mastery_scores) if all_mastery_scores else 0
    
    # 掌握等级分布
    level_distribution = {
        '熟练掌握': 0,
        '基本掌握': 0,
        '初步掌握': 0,
        '未掌握': 0
    }
    
    for data in course_mastery.values():
        for kp in data['knowledge_points']:
            level = kp['mastery_level']
            if level in level_distribution:
                level_distribution[level] += 1
    
    return {
        'course_mastery': list(course_mastery.values()),
        'overall_avg_mastery': round(overall_avg, 2),
        'level_distribution': level_distribution,
        'total_knowledge_points': len(all_mastery_scores)
    }

def get_student_risk_detail(student_id):
    """
    获取学生详细风险信息
    用于生成预警记录
    
    参数:
        student_id: 学生ID
    
    返回:
        包含详细风险信息的字典
    """
    student = Student.query.get(student_id)
    if not student:
        return None
    
    # 1. 成绩分析
    grades = Grade.query.filter_by(student_id=student.id).all()
    
    grade_risks = []
    fail_courses = []
    
    for grade in grades:
        if grade.total_score and grade.total_score < 60:
            course = grade.course
            fail_courses.append({
                'course_name': course.course_name if course else '未知课程',
                'score': grade.total_score,
                'semester': grade.semester
            })
    
    if fail_courses:
        grade_risks.append({
            'type': 'grade',
            'level': 'high' if len(fail_courses) >= 2 else 'medium',
            'title': f'存在{len(fail_courses)}门不及格课程',
            'description': f'不及格课程: {", ".join([c["course_name"] for c in fail_courses])}',
            'suggestion': '建议及时复习不及格课程，参加补考或重修，制定学习计划提升成绩。'
        })
    
    # 2. 出勤分析（最近30天）
    thirty_days_ago = datetime.now() - timedelta(days=30)
    attendance_stats = analyze_attendance_rate(
        student_id=student.id,
        start_date=thirty_days_ago.date()
    )
    
    attendance_risks = []
    
    if attendance_stats['total_count'] > 0:
        attendance_rate = attendance_stats['attendance_rate']
        
        if attendance_rate < 70:
            attendance_risks.append({
                'type': 'attendance',
                'level': 'high',
                'title': '出勤率严重不足',
                'description': f'最近30天出勤率仅为{round(attendance_rate, 1)}%，缺勤{attendance_stats["absent_count"]}次',
                'suggestion': '请重视课堂出勤，及时向老师和同学请教落下的课程内容。'
            })
        elif attendance_rate < 85:
            attendance_risks.append({
                'type': 'attendance',
                'level': 'medium',
                'title': '出勤率偏低',
                'description': f'最近30天出勤率为{round(attendance_rate, 1)}%',
                'suggestion': '建议提高出勤率，课堂学习对成绩提升很重要。'
            })
    
    # 3. 作业分析
    homework_submissions = HomeworkSubmission.query.filter_by(student_id=student.id).all()
    
    homework_risks = []
    
    if homework_submissions:
        total = len(homework_submissions)
        submitted = sum(1 for h in homework_submissions if h.submit_time)
        late = sum(1 for h in homework_submissions if h.is_late)
        
        submission_rate = submitted / total * 100 if total > 0 else 100
        
        if submission_rate < 60:
            homework_risks.append({
                'type': 'homework',
                'level': 'high',
                'title': '作业提交率严重偏低',
                'description': f'作业提交率仅为{round(submission_rate, 1)}%，未提交{total - submitted}次',
                'suggestion': '请按时完成并提交作业，作业练习对巩固知识点非常重要。'
            })
        elif submission_rate < 80:
            homework_risks.append({
                'type': 'homework',
                'level': 'medium',
                'title': '作业提交率偏低',
                'description': f'作业提交率为{round(submission_rate, 1)}%',
                'suggestion': '建议按时完成作业，如有困难及时向老师或同学求助。'
            })
        
        if late >= 3:
            homework_risks.append({
                'type': 'homework',
                'level': 'medium',
                'title': '迟交作业次数较多',
                'description': f'有{late}次迟交作业记录',
                'suggestion': '建议提前规划时间，按时完成作业。'
            })
    
    # 4. 综合风险
    all_risks = grade_risks + attendance_risks + homework_risks
    
    # 确定整体风险等级
    high_count = sum(1 for r in all_risks if r['level'] == 'high')
    medium_count = sum(1 for r in all_risks if r['level'] == 'medium')
    
    if high_count >= 2 or (high_count >= 1 and medium_count >= 2):
        overall_level = 'high'
    elif high_count >= 1 or medium_count >= 2:
        overall_level = 'medium'
    elif medium_count >= 1:
        overall_level = 'low'
    else:
        overall_level = None
    
    return {
        'student': student,
        'risks': all_risks,
        'overall_level': overall_level,
        'fail_courses': fail_courses,
        'attendance_stats': attendance_stats
    }

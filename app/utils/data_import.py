"""
数据导入工具
用于从CSV或Excel文件导入学生、课程、成绩、签到、作业等数据
"""

import pandas as pd
import numpy as np
from datetime import datetime, date
from app import db
from app.models import (Student, Course, Enrollment, Grade, Attendance, 
                       Homework, HomeworkSubmission, KnowledgePoint)

def read_file(file_path):
    """
    读取文件，支持CSV和Excel格式
    """
    if file_path.endswith('.csv'):
        df = pd.read_csv(file_path, encoding='utf-8-sig')
    elif file_path.endswith(('.xlsx', '.xls')):
        df = pd.read_excel(file_path)
    else:
        raise ValueError(f"不支持的文件格式: {file_path}")
    
    # 去除列名中的空格
    df.columns = [col.strip() for col in df.columns]
    
    return df

def import_students(file_path):
    """
    导入学生数据
    支持的列名（不区分大小写）：
    - 学号/student_id
    - 姓名/name
    - 性别/gender
    - 出生日期/birth_date
    - 班级/class_name
    - 专业/major
    - 学院/college
    - 年级/grade
    - 电话/phone
    - 邮箱/email
    - 地址/address
    """
    df = read_file(file_path)
    
    # 标准化列名
    column_mapping = {
        '学号': 'student_id',
        'student_id': 'student_id',
        '姓名': 'name',
        'name': 'name',
        '性别': 'gender',
        'gender': 'gender',
        '出生日期': 'birth_date',
        'birth_date': 'birth_date',
        '班级': 'class_name',
        'class_name': 'class_name',
        '专业': 'major',
        'major': 'major',
        '学院': 'college',
        'college': 'college',
        '年级': 'grade',
        'grade_year': 'grade',
        '电话': 'phone',
        'phone': 'phone',
        '邮箱': 'email',
        'email': 'email',
        '地址': 'address',
        'address': 'address'
    }
    
    # 重命名列
    df.columns = [column_mapping.get(col.lower(), col) for col in df.columns]
    
    success_count = 0
    fail_count = 0
    errors = []
    
    for index, row in df.iterrows():
        try:
            # 检查必要字段
            if pd.isna(row.get('student_id')) or pd.isna(row.get('name')):
                errors.append(f"第{index+2}行: 缺少学号或姓名")
                fail_count += 1
                continue
            
            student_id = str(row['student_id']).strip()
            name = str(row['name']).strip()
            
            # 检查是否已存在
            existing = Student.query.filter_by(student_id=student_id).first()
            
            if existing:
                # 更新现有记录
                existing.name = name
                if 'gender' in df.columns and not pd.isna(row.get('gender')):
                    existing.gender = str(row['gender']).strip()
                if 'birth_date' in df.columns and not pd.isna(row.get('birth_date')):
                    try:
                        existing.birth_date = pd.to_datetime(row['birth_date']).date()
                    except:
                        pass
                if 'class_name' in df.columns and not pd.isna(row.get('class_name')):
                    existing.class_name = str(row['class_name']).strip()
                if 'major' in df.columns and not pd.isna(row.get('major')):
                    existing.major = str(row['major']).strip()
                if 'college' in df.columns and not pd.isna(row.get('college')):
                    existing.college = str(row['college']).strip()
                if 'grade' in df.columns and not pd.isna(row.get('grade')):
                    existing.grade = str(row['grade']).strip()
                if 'phone' in df.columns and not pd.isna(row.get('phone')):
                    existing.phone = str(row['phone']).strip()
                if 'email' in df.columns and not pd.isna(row.get('email')):
                    existing.email = str(row['email']).strip()
                if 'address' in df.columns and not pd.isna(row.get('address')):
                    existing.address = str(row['address']).strip()
            else:
                # 创建新记录
                student = Student(
                    student_id=student_id,
                    name=name
                )
                
                if 'gender' in df.columns and not pd.isna(row.get('gender')):
                    student.gender = str(row['gender']).strip()
                if 'birth_date' in df.columns and not pd.isna(row.get('birth_date')):
                    try:
                        student.birth_date = pd.to_datetime(row['birth_date']).date()
                    except:
                        pass
                if 'class_name' in df.columns and not pd.isna(row.get('class_name')):
                    student.class_name = str(row['class_name']).strip()
                if 'major' in df.columns and not pd.isna(row.get('major')):
                    student.major = str(row['major']).strip()
                if 'college' in df.columns and not pd.isna(row.get('college')):
                    student.college = str(row['college']).strip()
                if 'grade' in df.columns and not pd.isna(row.get('grade')):
                    student.grade = str(row['grade']).strip()
                if 'phone' in df.columns and not pd.isna(row.get('phone')):
                    student.phone = str(row['phone']).strip()
                if 'email' in df.columns and not pd.isna(row.get('email')):
                    student.email = str(row['email']).strip()
                if 'address' in df.columns and not pd.isna(row.get('address')):
                    student.address = str(row['address']).strip()
                
                db.session.add(student)
            
            success_count += 1
            
        except Exception as e:
            errors.append(f"第{index+2}行: {str(e)}")
            fail_count += 1
            continue
    
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return {'total': len(df), 'success': 0, 'failed': len(df), 'error': str(e)}
    
    return {
        'total': len(df),
        'success': success_count,
        'failed': fail_count,
        'errors': errors
    }

def import_courses(file_path):
    """
    导入课程数据
    支持的列名：
    - 课程代码/course_code
    - 课程名称/course_name
    - 学分/credits
    - 学时/hours
    - 授课教师/teacher_name
    - 所属院系/department
    - 学期/semester
    - 课程描述/description
    """
    df = read_file(file_path)
    
    # 标准化列名
    column_mapping = {
        '课程代码': 'course_code',
        'course_code': 'course_code',
        '课程名称': 'course_name',
        'course_name': 'course_name',
        '学分': 'credits',
        'credits': 'credits',
        '学时': 'hours',
        'hours': 'hours',
        '授课教师': 'teacher_name',
        'teacher_name': 'teacher_name',
        '所属院系': 'department',
        'department': 'department',
        '学期': 'semester',
        'semester': 'semester',
        '课程描述': 'description',
        'description': 'description'
    }
    
    df.columns = [column_mapping.get(col.lower(), col) for col in df.columns]
    
    success_count = 0
    fail_count = 0
    errors = []
    
    for index, row in df.iterrows():
        try:
            if pd.isna(row.get('course_code')) or pd.isna(row.get('course_name')):
                errors.append(f"第{index+2}行: 缺少课程代码或课程名称")
                fail_count += 1
                continue
            
            course_code = str(row['course_code']).strip()
            course_name = str(row['course_name']).strip()
            
            existing = Course.query.filter_by(course_code=course_code).first()
            
            if existing:
                existing.course_name = course_name
                if 'credits' in df.columns and not pd.isna(row.get('credits')):
                    existing.credits = float(row['credits'])
                if 'hours' in df.columns and not pd.isna(row.get('hours')):
                    existing.hours = int(row['hours'])
                if 'teacher_name' in df.columns and not pd.isna(row.get('teacher_name')):
                    existing.teacher_name = str(row['teacher_name']).strip()
                if 'department' in df.columns and not pd.isna(row.get('department')):
                    existing.department = str(row['department']).strip()
                if 'semester' in df.columns and not pd.isna(row.get('semester')):
                    existing.semester = str(row['semester']).strip()
                if 'description' in df.columns and not pd.isna(row.get('description')):
                    existing.description = str(row['description']).strip()
            else:
                course = Course(
                    course_code=course_code,
                    course_name=course_name,
                    credits=float(row.get('credits', 0)) if not pd.isna(row.get('credits')) else 0
                )
                
                if 'hours' in df.columns and not pd.isna(row.get('hours')):
                    course.hours = int(row['hours'])
                if 'teacher_name' in df.columns and not pd.isna(row.get('teacher_name')):
                    course.teacher_name = str(row['teacher_name']).strip()
                if 'department' in df.columns and not pd.isna(row.get('department')):
                    course.department = str(row['department']).strip()
                if 'semester' in df.columns and not pd.isna(row.get('semester')):
                    course.semester = str(row['semester']).strip()
                if 'description' in df.columns and not pd.isna(row.get('description')):
                    course.description = str(row['description']).strip()
                
                db.session.add(course)
            
            success_count += 1
            
        except Exception as e:
            errors.append(f"第{index+2}行: {str(e)}")
            fail_count += 1
            continue
    
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return {'total': len(df), 'success': 0, 'failed': len(df), 'error': str(e)}
    
    return {
        'total': len(df),
        'success': success_count,
        'failed': fail_count,
        'errors': errors
    }

def import_grades(file_path):
    """
    导入成绩数据
    支持的列名：
    - 学号/student_id
    - 课程代码/course_code
    - 平时成绩/regular_score
    - 期中成绩/midterm_score
    - 期末成绩/final_score
    - 总成绩/total_score
    - 绩点/gpa
    - 考试日期/exam_date
    - 学期/semester
    """
    df = read_file(file_path)
    
    # 标准化列名
    column_mapping = {
        '学号': 'student_id',
        'student_id': 'student_id',
        '课程代码': 'course_code',
        'course_code': 'course_code',
        '平时成绩': 'regular_score',
        'regular_score': 'regular_score',
        '期中成绩': 'midterm_score',
        'midterm_score': 'midterm_score',
        '期末成绩': 'final_score',
        'final_score': 'final_score',
        '总成绩': 'total_score',
        'total_score': 'total_score',
        '绩点': 'gpa',
        'gpa': 'gpa',
        '考试日期': 'exam_date',
        'exam_date': 'exam_date',
        '学期': 'semester',
        'semester': 'semester'
    }
    
    df.columns = [column_mapping.get(col.lower(), col) for col in df.columns]
    
    success_count = 0
    fail_count = 0
    errors = []
    
    for index, row in df.iterrows():
        try:
            if pd.isna(row.get('student_id')) or pd.isna(row.get('course_code')):
                errors.append(f"第{index+2}行: 缺少学号或课程代码")
                fail_count += 1
                continue
            
            student_id = str(row['student_id']).strip()
            course_code = str(row['course_code']).strip()
            semester = str(row.get('semester', '')).strip() if not pd.isna(row.get('semester')) else ''
            
            # 查找学生和课程
            student = Student.query.filter_by(student_id=student_id).first()
            course = Course.query.filter_by(course_code=course_code).first()
            
            if not student:
                errors.append(f"第{index+2}行: 学号 {student_id} 不存在")
                fail_count += 1
                continue
            
            if not course:
                errors.append(f"第{index+2}行: 课程代码 {course_code} 不存在")
                fail_count += 1
                continue
            
            # 检查是否已存在成绩记录
            existing = Grade.query.filter_by(
                student_id=student.id,
                course_id=course.id,
                semester=semester if semester else None
            ).first()
            
            if existing:
                # 更新现有记录
                if 'regular_score' in df.columns and not pd.isna(row.get('regular_score')):
                    existing.regular_score = float(row['regular_score'])
                if 'midterm_score' in df.columns and not pd.isna(row.get('midterm_score')):
                    existing.midterm_score = float(row['midterm_score'])
                if 'final_score' in df.columns and not pd.isna(row.get('final_score')):
                    existing.final_score = float(row['final_score'])
                if 'total_score' in df.columns and not pd.isna(row.get('total_score')):
                    existing.total_score = float(row['total_score'])
                if 'gpa' in df.columns and not pd.isna(row.get('gpa')):
                    existing.gpa = float(row['gpa'])
                if 'exam_date' in df.columns and not pd.isna(row.get('exam_date')):
                    try:
                        existing.exam_date = pd.to_datetime(row['exam_date']).date()
                    except:
                        pass
                if semester:
                    existing.semester = semester
                
                # 自动计算总成绩和绩点
                if existing.total_score is None:
                    existing.calculate_total_score()
                if existing.gpa is None:
                    existing.calculate_gpa()
                if existing.score_level is None:
                    existing.get_score_level()
            else:
                # 创建新记录
                grade = Grade(
                    student_id=student.id,
                    course_id=course.id,
                    semester=semester if semester else None
                )
                
                if 'regular_score' in df.columns and not pd.isna(row.get('regular_score')):
                    grade.regular_score = float(row['regular_score'])
                if 'midterm_score' in df.columns and not pd.isna(row.get('midterm_score')):
                    grade.midterm_score = float(row['midterm_score'])
                if 'final_score' in df.columns and not pd.isna(row.get('final_score')):
                    grade.final_score = float(row['final_score'])
                if 'total_score' in df.columns and not pd.isna(row.get('total_score')):
                    grade.total_score = float(row['total_score'])
                if 'gpa' in df.columns and not pd.isna(row.get('gpa')):
                    grade.gpa = float(row['gpa'])
                if 'exam_date' in df.columns and not pd.isna(row.get('exam_date')):
                    try:
                        grade.exam_date = pd.to_datetime(row['exam_date']).date()
                    except:
                        pass
                
                # 自动计算总成绩和绩点
                if grade.total_score is None:
                    grade.calculate_total_score()
                if grade.gpa is None:
                    grade.calculate_gpa()
                grade.get_score_level()
                
                db.session.add(grade)
            
            success_count += 1
            
        except Exception as e:
            errors.append(f"第{index+2}行: {str(e)}")
            fail_count += 1
            continue
    
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return {'total': len(df), 'success': 0, 'failed': len(df), 'error': str(e)}
    
    return {
        'total': len(df),
        'success': success_count,
        'failed': fail_count,
        'errors': errors
    }

def import_attendances(file_path):
    """
    导入签到数据
    支持的列名：
    - 学号/student_id
    - 课程代码/course_code
    - 签到日期/attendance_date
    - 签到状态/status (present/absent/late/leave 或 出勤/缺勤/迟到/请假)
    - 第几节课/class_period
    - 学习时长(分钟)/duration
    - 备注/notes
    """
    df = read_file(file_path)
    
    # 标准化列名
    column_mapping = {
        '学号': 'student_id',
        'student_id': 'student_id',
        '课程代码': 'course_code',
        'course_code': 'course_code',
        '签到日期': 'attendance_date',
        'attendance_date': 'attendance_date',
        '签到状态': 'status',
        'status': 'status',
        '第几节课': 'class_period',
        'class_period': 'class_period',
        '学习时长': 'duration',
        'duration': 'duration',
        '备注': 'notes',
        'notes': 'notes'
    }
    
    df.columns = [column_mapping.get(col.lower(), col) for col in df.columns]
    
    # 状态映射
    status_mapping = {
        '出勤': 'present',
        'present': 'present',
        '缺勤': 'absent',
        'absent': 'absent',
        '迟到': 'late',
        'late': 'late',
        '请假': 'leave',
        'leave': 'leave'
    }
    
    success_count = 0
    fail_count = 0
    errors = []
    
    for index, row in df.iterrows():
        try:
            if (pd.isna(row.get('student_id')) or 
                pd.isna(row.get('course_code')) or 
                pd.isna(row.get('attendance_date'))):
                errors.append(f"第{index+2}行: 缺少学号、课程代码或签到日期")
                fail_count += 1
                continue
            
            student_id = str(row['student_id']).strip()
            course_code = str(row['course_code']).strip()
            
            # 查找学生和课程
            student = Student.query.filter_by(student_id=student_id).first()
            course = Course.query.filter_by(course_code=course_code).first()
            
            if not student:
                errors.append(f"第{index+2}行: 学号 {student_id} 不存在")
                fail_count += 1
                continue
            
            if not course:
                errors.append(f"第{index+2}行: 课程代码 {course_code} 不存在")
                fail_count += 1
                continue
            
            # 解析日期
            try:
                attendance_date = pd.to_datetime(row['attendance_date']).date()
            except:
                errors.append(f"第{index+2}行: 日期格式错误")
                fail_count += 1
                continue
            
            # 解析状态
            status = str(row.get('status', 'present')).strip().lower()
            status = status_mapping.get(status, 'present')
            
            # 创建签到记录
            attendance = Attendance(
                student_id=student.id,
                course_id=course.id,
                attendance_date=attendance_date,
                status=status
            )
            
            if 'class_period' in df.columns and not pd.isna(row.get('class_period')):
                attendance.class_period = int(row['class_period'])
            if 'duration' in df.columns and not pd.isna(row.get('duration')):
                attendance.duration = int(row['duration'])
            if 'notes' in df.columns and not pd.isna(row.get('notes')):
                attendance.notes = str(row['notes']).strip()
            
            db.session.add(attendance)
            success_count += 1
            
        except Exception as e:
            errors.append(f"第{index+2}行: {str(e)}")
            fail_count += 1
            continue
    
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return {'total': len(df), 'success': 0, 'failed': len(df), 'error': str(e)}
    
    return {
        'total': len(df),
        'success': success_count,
        'failed': fail_count,
        'errors': errors
    }

def import_homeworks(file_path):
    """
    导入作业数据
    支持的列名：
    - 课程代码/course_code
    - 作业标题/title
    - 作业描述/description
    - 发布日期/publish_date
    - 截止日期/due_date
    - 满分/max_score
    - 权重/weight
    """
    df = read_file(file_path)
    
    # 标准化列名
    column_mapping = {
        '课程代码': 'course_code',
        'course_code': 'course_code',
        '作业标题': 'title',
        'title': 'title',
        '作业描述': 'description',
        'description': 'description',
        '发布日期': 'publish_date',
        'publish_date': 'publish_date',
        '截止日期': 'due_date',
        'due_date': 'due_date',
        '满分': 'max_score',
        'max_score': 'max_score',
        '权重': 'weight',
        'weight': 'weight'
    }
    
    df.columns = [column_mapping.get(col.lower(), col) for col in df.columns]
    
    success_count = 0
    fail_count = 0
    errors = []
    
    for index, row in df.iterrows():
        try:
            if pd.isna(row.get('course_code')) or pd.isna(row.get('title')):
                errors.append(f"第{index+2}行: 缺少课程代码或作业标题")
                fail_count += 1
                continue
            
            course_code = str(row['course_code']).strip()
            title = str(row['title']).strip()
            
            # 查找课程
            course = Course.query.filter_by(course_code=course_code).first()
            
            if not course:
                errors.append(f"第{index+2}行: 课程代码 {course_code} 不存在")
                fail_count += 1
                continue
            
            # 创建作业
            homework = Homework(
                course_id=course.id,
                title=title
            )
            
            if 'description' in df.columns and not pd.isna(row.get('description')):
                homework.description = str(row['description']).strip()
            if 'publish_date' in df.columns and not pd.isna(row.get('publish_date')):
                try:
                    homework.publish_date = pd.to_datetime(row['publish_date'])
                except:
                    pass
            if 'due_date' in df.columns and not pd.isna(row.get('due_date')):
                try:
                    homework.due_date = pd.to_datetime(row['due_date'])
                except:
                    pass
            if 'max_score' in df.columns and not pd.isna(row.get('max_score')):
                homework.max_score = float(row['max_score'])
            if 'weight' in df.columns and not pd.isna(row.get('weight')):
                homework.weight = float(row['weight'])
            
            db.session.add(homework)
            success_count += 1
            
        except Exception as e:
            errors.append(f"第{index+2}行: {str(e)}")
            fail_count += 1
            continue
    
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return {'total': len(df), 'success': 0, 'failed': len(df), 'error': str(e)}
    
    return {
        'total': len(df),
        'success': success_count,
        'failed': fail_count,
        'errors': errors
    }

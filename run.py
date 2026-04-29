"""
应用入口文件
启动Flask应用
"""

import os
from app import create_app

# 创建应用实例
app = create_app(os.getenv('FLASK_CONFIG') or 'default')

@app.shell_context_processor
def make_shell_context():
    """
    创建shell上下文
    在flask shell中可以直接使用这些变量
    """
    from app import db
    from app.models import (
        User, Student, Course, Enrollment, Grade, Attendance,
        Homework, HomeworkSubmission, KnowledgePoint, KnowledgeMastery,
        WarningRecord, DataImportLog
    )
    return {
        'db': db,
        'User': User,
        'Student': Student,
        'Course': Course,
        'Enrollment': Enrollment,
        'Grade': Grade,
        'Attendance': Attendance,
        'Homework': Homework,
        'HomeworkSubmission': HomeworkSubmission,
        'KnowledgePoint': KnowledgePoint,
        'KnowledgeMastery': KnowledgeMastery,
        'WarningRecord': WarningRecord,
        'DataImportLog': DataImportLog
    }

@app.cli.command()
def init_db():
    """
    初始化数据库命令
    用法: flask init-db
    """
    from app import db
    db.create_all()
    print('数据库初始化完成！')

@app.cli.command()
def create_admin():
    """
    创建管理员账户命令
    用法: flask create-admin
    """
    from app import db
    from app.models import User
    
    # 检查是否已存在管理员
    if User.query.filter_by(username='admin').first():
        print('管理员账户已存在！')
        return
    
    admin = User(
        username='admin',
        email='admin@example.com',
        role='admin',
        name='系统管理员'
    )
    admin.set_password('admin123')
    
    db.session.add(admin)
    db.session.commit()
    
    print('管理员账户创建成功！')
    print('用户名: admin')
    print('密码: admin123')

@app.cli.command()
def create_test_data():
    """
    创建测试数据命令
    用法: flask create-test-data
    """
    from app import db
    from app.models import User, Student, Course, Grade, Attendance
    from datetime import datetime, date
    
    print('正在创建测试数据...')
    
    # 创建测试教师用户
    teacher = User(
        username='teacher',
        email='teacher@example.com',
        role='teacher',
        name='张老师'
    )
    teacher.set_password('teacher123')
    db.session.add(teacher)
    
    # 创建测试学生用户
    student_user = User(
        username='student',
        email='student@example.com',
        role='student',
        name='李小明'
    )
    student_user.set_password('student123')
    db.session.add(student_user)
    
    # 提交用户
    db.session.commit()
    
    # 创建测试课程
    courses_data = [
        {'code': 'CS101', 'name': '程序设计基础', 'credits': 4, 'teacher': '张老师', 'dept': '计算机学院', 'semester': '2024-2025-1'},
        {'code': 'CS102', 'name': '数据结构', 'credits': 4, 'teacher': '王老师', 'dept': '计算机学院', 'semester': '2024-2025-1'},
        {'code': 'MA101', 'name': '高等数学', 'credits': 5, 'teacher': '赵老师', 'dept': '理学院', 'semester': '2024-2025-1'},
        {'code': 'PH101', 'name': '大学物理', 'credits': 3, 'teacher': '刘老师', 'dept': '理学院', 'semester': '2024-2025-1'},
        {'code': 'EN101', 'name': '大学英语', 'credits': 2, 'teacher': '陈老师', 'dept': '外国语学院', 'semester': '2024-2025-1'}
    ]
    
    courses = []
    for course_data in courses_data:
        course = Course(
            course_code=course_data['code'],
            course_name=course_data['name'],
            credits=course_data['credits'],
            teacher_name=course_data['teacher'],
            department=course_data['dept'],
            semester=course_data['semester']
        )
        courses.append(course)
        db.session.add(course)
    
    db.session.commit()
    
    # 创建测试学生
    students_data = [
        {'id': '2024001001', 'name': '李小明', 'gender': '男', 'class': '计算机2401班', 'major': '计算机科学与技术', 'college': '计算机学院', 'grade': '2024级', 'user_id': student_user.id},
        {'id': '2024001002', 'name': '王小红', 'gender': '女', 'class': '计算机2401班', 'major': '计算机科学与技术', 'college': '计算机学院', 'grade': '2024级', 'user_id': None},
        {'id': '2024001003', 'name': '张小华', 'gender': '男', 'class': '计算机2401班', 'major': '计算机科学与技术', 'college': '计算机学院', 'grade': '2024级', 'user_id': None},
        {'id': '2024001004', 'name': '刘小丽', 'gender': '女', 'class': '计算机2401班', 'major': '计算机科学与技术', 'college': '计算机学院', 'grade': '2024级', 'user_id': None},
        {'id': '2024001005', 'name': '陈小强', 'gender': '男', 'class': '计算机2402班', 'major': '软件工程', 'college': '计算机学院', 'grade': '2024级', 'user_id': None}
    ]
    
    students = []
    for student_data in students_data:
        student = Student(
            student_id=student_data['id'],
            name=student_data['name'],
            gender=student_data['gender'],
            class_name=student_data['class'],
            major=student_data['major'],
            college=student_data['college'],
            grade=student_data['grade'],
            user_id=student_data['user_id'] if student_data['user_id'] else None
        )
        students.append(student)
        db.session.add(student)
    
    db.session.commit()
    
    # 创建测试成绩数据
    import random
    
    grade_levels = ['优秀', '良好', '中等', '及格', '不及格']
    
    for student in students:
        for course in courses:
            # 随机生成成绩
            regular = round(random.uniform(60, 100), 1)
            midterm = round(random.uniform(55, 100), 1)
            final = round(random.uniform(50, 100), 1)
            
            # 计算总成绩（平时30% + 期中30% + 期末40%）
            total = round(regular * 0.3 + midterm * 0.3 + final * 0.4, 1)
            
            # 计算绩点
            if total >= 90:
                gpa = 4.0
                level = '优秀'
            elif total >= 85:
                gpa = 3.7
                level = '良好'
            elif total >= 82:
                gpa = 3.3
                level = '良好'
            elif total >= 78:
                gpa = 3.0
                level = '中等'
            elif total >= 75:
                gpa = 2.7
                level = '中等'
            elif total >= 72:
                gpa = 2.3
                level = '及格'
            elif total >= 68:
                gpa = 2.0
                level = '及格'
            elif total >= 64:
                gpa = 1.5
                level = '及格'
            elif total >= 60:
                gpa = 1.0
                level = '及格'
            else:
                gpa = 0.0
                level = '不及格'
            
            grade = Grade(
                student_id=student.id,
                course_id=course.id,
                regular_score=regular,
                midterm_score=midterm,
                final_score=final,
                total_score=total,
                gpa=gpa,
                score_level=level,
                semester=course.semester
            )
            db.session.add(grade)
    
    db.session.commit()
    
    # 创建测试签到数据
    from datetime import timedelta
    
    today = date.today()
    
    for student in students:
        for course in courses:
            # 每个课程生成10天的签到记录
            for i in range(10):
                attendance_date = today - timedelta(days=10 - i)
                
                # 随机生成签到状态
                status_weights = [0.75, 0.10, 0.10, 0.05]  # 出勤, 迟到, 缺勤, 请假
                rand_val = random.random()
                
                if rand_val < status_weights[0]:
                    status = 'present'
                elif rand_val < sum(status_weights[:2]):
                    status = 'late'
                elif rand_val < sum(status_weights[:3]):
                    status = 'absent'
                else:
                    status = 'leave'
                
                # 学习时长（45-90分钟）
                duration = random.randint(45, 90) if status in ['present', 'late'] else 0
                
                attendance = Attendance(
                    student_id=student.id,
                    course_id=course.id,
                    attendance_date=attendance_date,
                    status=status,
                    class_period=random.randint(1, 4),
                    duration=duration
                )
                db.session.add(attendance)
    
    db.session.commit()
    
    print('测试数据创建完成！')
    print('')
    print('可用测试账户：')
    print('  管理员: admin / admin123')
    print('  教师: teacher / teacher123')
    print('  学生: student / student123')
    print('')
    print('已创建：')
    print(f'  - 5名学生')
    print(f'  - 5门课程')
    print(f'  - 多组成绩记录')
    print(f'  - 多组签到记录')

if __name__ == '__main__':
    # 确保必要的目录存在
    import config
    for folder in [config.Config.UPLOAD_FOLDER, config.Config.REPORT_FOLDER]:
        if not os.path.exists(folder):
            os.makedirs(folder)
    
    # 运行应用
    app.run(debug=True, host='0.0.0.0', port=5000)

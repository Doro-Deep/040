"""
数据脱敏工具
用于保护学生隐私，对敏感信息进行脱敏处理
"""

import re
import hashlib
from datetime import date

def mask_name(name):
    """
    脱敏姓名
    规则：
    - 两个字的姓名：保留第一个字，第二个字用*代替
    - 三个字及以上的姓名：保留第一个和最后一个字，中间用*代替
    
    示例：
    - 张三 -> 张*
    - 李四光 -> 李*光
    - 欧阳铁柱 -> 欧**柱
    """
    if not name or len(name) < 1:
        return name
    
    if len(name) == 1:
        return name
    elif len(name) == 2:
        return name[0] + '*'
    else:
        return name[0] + '*' * (len(name) - 2) + name[-1]

def mask_phone(phone):
    """
    脱敏手机号
    规则：保留前3位和后4位，中间用*代替
    
    示例：13812345678 -> 138****5678
    """
    if not phone:
        return phone
    
    # 去除非数字字符
    digits = re.sub(r'\D', '', phone)
    
    if len(digits) < 7:
        return phone
    
    if len(digits) == 11:
        # 标准手机号
        return digits[:3] + '****' + digits[-4:]
    else:
        # 其他号码格式
        return digits[:3] + '*' * (len(digits) - 7) + digits[-4:]

def mask_email(email):
    """
    脱敏邮箱
    规则：
    - @符号前的部分：保留前2个字符，其余用*代替
    - 域名部分不变
    
    示例：
    - zhangsan@example.com -> zh******@example.com
    - a@example.com -> a*@example.com
    """
    if not email or '@' not in email:
        return email
    
    parts = email.split('@')
    username = parts[0]
    domain = parts[1]
    
    if len(username) <= 1:
        masked_username = username + '*'
    elif len(username) == 2:
        masked_username = username[0] + '*'
    else:
        masked_username = username[:2] + '*' * (len(username) - 2)
    
    return masked_username + '@' + domain

def mask_id_card(id_card):
    """
    脱敏身份证号
    规则：保留前6位和后4位，中间用*代替
    
    示例：110101199001011234 -> 110101********1234
    """
    if not id_card:
        return id_card
    
    # 去除非数字字符
    digits = re.sub(r'\D', '', id_card)
    
    if len(digits) < 10:
        return id_card
    
    if len(digits) == 18:
        # 18位身份证
        return digits[:6] + '********' + digits[-4:]
    elif len(digits) == 15:
        # 15位身份证
        return digits[:6] + '******' + digits[-3:]
    else:
        return digits[:6] + '*' * (len(digits) - 10) + digits[-4:]

def mask_student_id(student_id):
    """
    脱敏学号
    规则：保留前2位和后2位，中间用*代替
    
    示例：2024001001 -> 20********01
    """
    if not student_id:
        return student_id
    
    if len(student_id) <= 4:
        return student_id
    
    return student_id[:2] + '*' * (len(student_id) - 4) + student_id[-2:]

def mask_address(address):
    """
    脱敏地址
    规则：保留省市区，详细地址用*代替
    
    示例：
    - 北京市朝阳区建国路88号 -> 北京市朝阳区***
    - 上海市浦东新区张江高科技园区科苑路88号 -> 上海市浦东新区***
    """
    if not address:
        return address
    
    # 匹配省市区的正则
    pattern = r'^(.+?(?:省|市|自治区|特别行政区))(.+?(?:市|区|县|自治州|地区))?'
    
    match = re.match(pattern, address)
    
    if match:
        province = match.group(1)
        city = match.group(2) or ''
        return province + city + '***'
    else:
        # 如果无法匹配省市区，保留前10个字符，其余用*代替
        if len(address) <= 10:
            return address
        return address[:10] + '***'

def mask_birth_date(birth_date):
    """
    脱敏出生日期
    规则：保留年份，月份和日期用*代替
    
    示例：
    - 1990-01-01 -> 1990-**-**
    - 1990/01/01 -> 1990/**/**
    """
    if not birth_date:
        return birth_date
    
    # 如果是date对象
    if isinstance(birth_date, date):
        return f"{birth_date.year}-**-**"
    
    # 如果是字符串
    # 尝试提取年份
    year_match = re.search(r'(\d{4})', str(birth_date))
    if year_match:
        return f"{year_match.group(1)}-**-**"
    
    return birth_date

def mask_bank_card(bank_card):
    """
    脱敏银行卡号
    规则：保留前4位和后4位，中间用*代替
    
    示例：6222021234567890123 -> 6222**********0123
    """
    if not bank_card:
        return bank_card
    
    # 去除非数字字符
    digits = re.sub(r'\D', '', bank_card)
    
    if len(digits) < 8:
        return bank_card
    
    return digits[:4] + '*' * (len(digits) - 8) + digits[-4:]

def mask_student_info(student, fields=None):
    """
    脱敏学生信息对象
    对学生对象的敏感字段进行脱敏处理
    
    参数:
        student: 学生对象
        fields: 需要脱敏的字段列表，默认为所有敏感字段
    
    返回:
        包含脱敏后数据的字典
    """
    if fields is None:
        fields = ['name', 'phone', 'email', 'student_id', 'address', 'birth_date']
    
    result = {}
    
    # 基本信息
    result['id'] = student.id if hasattr(student, 'id') else None
    result['student_id'] = student.student_id if hasattr(student, 'student_id') else None
    result['name'] = student.name if hasattr(student, 'name') else None
    result['gender'] = student.gender if hasattr(student, 'gender') else None
    result['birth_date'] = student.birth_date if hasattr(student, 'birth_date') else None
    result['class_name'] = student.class_name if hasattr(student, 'class_name') else None
    result['major'] = student.major if hasattr(student, 'major') else None
    result['college'] = student.college if hasattr(student, 'college') else None
    result['grade'] = student.grade if hasattr(student, 'grade') else None
    result['phone'] = student.phone if hasattr(student, 'phone') else None
    result['email'] = student.email if hasattr(student, 'email') else None
    result['address'] = student.address if hasattr(student, 'address') else None
    
    # 脱敏处理
    if 'name' in fields and result['name']:
        result['name'] = mask_name(result['name'])
    
    if 'phone' in fields and result['phone']:
        result['phone'] = mask_phone(result['phone'])
    
    if 'email' in fields and result['email']:
        result['email'] = mask_email(result['email'])
    
    if 'student_id' in fields and result['student_id']:
        result['student_id'] = mask_student_id(result['student_id'])
    
    if 'address' in fields and result['address']:
        result['address'] = mask_address(result['address'])
    
    if 'birth_date' in fields and result['birth_date']:
        result['birth_date'] = mask_birth_date(result['birth_date'])
    
    return result

def mask_grade_info(grade, include_student=True):
    """
    脱敏成绩信息
    对成绩相关的学生敏感信息进行脱敏
    
    参数:
        grade: 成绩对象
        include_student: 是否包含学生信息
    
    返回:
        包含脱敏后数据的字典
    """
    result = {
        'id': grade.id,
        'regular_score': grade.regular_score,
        'midterm_score': grade.midterm_score,
        'final_score': grade.final_score,
        'total_score': grade.total_score,
        'gpa': grade.gpa,
        'score_level': grade.score_level,
        'exam_date': grade.exam_date,
        'semester': grade.semester
    }
    
    # 课程信息
    if hasattr(grade, 'course') and grade.course:
        result['course'] = {
            'id': grade.course.id,
            'course_code': grade.course.course_code,
            'course_name': grade.course.course_name,
            'credits': grade.course.credits
        }
    
    # 学生信息（脱敏）
    if include_student and hasattr(grade, 'student') and grade.student:
        result['student'] = mask_student_info(grade.student)
    
    return result

def mask_warning_info(warning, include_student=True):
    """
    脱敏预警信息
    对预警相关的学生敏感信息进行脱敏
    
    参数:
        warning: 预警对象
        include_student: 是否包含学生信息
    
    返回:
        包含脱敏后数据的字典
    """
    result = {
        'id': warning.id,
        'warning_type': warning.warning_type,
        'warning_level': warning.warning_level,
        'title': warning.title,
        'description': warning.description,
        'suggestion': warning.suggestion,
        'is_read': warning.is_read,
        'is_resolved': warning.is_resolved,
        'resolved_date': warning.resolved_date,
        'created_at': warning.created_at
    }
    
    # 课程信息
    if hasattr(warning, 'course') and warning.course:
        result['course'] = {
            'id': warning.course.id,
            'course_code': warning.course.course_code,
            'course_name': warning.course.course_name
        }
    
    # 学生信息（脱敏）
    if include_student and hasattr(warning, 'student') and warning.student:
        result['student'] = mask_student_info(warning.student)
    
    return result

def hash_sensitive_data(data, salt=None):
    """
    对敏感数据进行哈希处理（不可逆）
    用于需要完全隐藏原始数据的场景
    
    参数:
        data: 需要哈希的数据
        salt: 盐值
    
    返回:
        哈希后的字符串
    """
    if not data:
        return data
    
    if salt is None:
        salt = 'student_system_default_salt_2024'
    
    # 组合数据和盐值
    combined = str(data) + salt
    
    # 使用SHA256哈希
    hash_obj = hashlib.sha256(combined.encode('utf-8'))
    return hash_obj.hexdigest()

def is_sensitive_field(field_name):
    """
    检查字段是否为敏感字段
    
    参数:
        field_name: 字段名
    
    返回:
        是否为敏感字段
    """
    sensitive_fields = [
        'name', 'phone', 'email', 'mobile', 'tel', 'telephone',
        'id_card', 'idcard', 'identity_card',
        'student_id', 'studentid', '学号',
        'address', '住址', '家庭住址',
        'birth_date', 'birthday', '出生日期',
        'bank_card', 'bankcard', '银行卡',
        'password', 'pwd', '密码'
    ]
    
    return field_name.lower() in [f.lower() for f in sensitive_fields]

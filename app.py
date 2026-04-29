#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学生选课管理系统 - Flask后端API
作者：Trae
日期：2024年
版本：1.0

功能模块：
1. 学生管理：增删改查
2. 教师管理：增删改查
3. 课程管理：增删改查
4. 选课操作：选课、退课
5. 成绩管理：录入、修改、查询
6. 查询统计：课表、学生名单、成绩统计
"""

from flask import Flask, request, jsonify
import sqlite3
import os

app = Flask(__name__)

# 数据库连接配置
DATABASE = 'student_course_management.db'

def get_db():
    """获取数据库连接"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # 允许通过列名访问
    return conn

def init_db():
    """初始化数据库（使用SQLite语法）"""
    if os.path.exists(DATABASE):
        os.remove(DATABASE)
    
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # 1. 创建学生表
    cursor.execute('''
        CREATE TABLE students (
            student_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            gender TEXT NOT NULL CHECK(gender IN ('男', '女')),
            major TEXT NOT NULL,
            grade TEXT NOT NULL,
            phone TEXT,
            email TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 2. 创建教师表
    cursor.execute('''
        CREATE TABLE teachers (
            teacher_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            gender TEXT NOT NULL CHECK(gender IN ('男', '女')),
            department TEXT NOT NULL,
            phone TEXT,
            email TEXT
        )
    ''')
    
    # 3. 创建课程表
    cursor.execute('''
        CREATE TABLE courses (
            course_id TEXT PRIMARY KEY,
            course_name TEXT NOT NULL,
            credits REAL NOT NULL,
            teacher_id TEXT,
            capacity INTEGER NOT NULL DEFAULT 30,
            schedule TEXT NOT NULL,
            classroom TEXT,
            FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id)
        )
    ''')
    
    # 4. 创建选课记录表
    cursor.execute('''
        CREATE TABLE enrollments (
            enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            course_id TEXT NOT NULL,
            enroll_time TEXT DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT '已选' CHECK(status IN ('已选', '退课')),
            FOREIGN KEY (student_id) REFERENCES students(student_id),
            FOREIGN KEY (course_id) REFERENCES courses(course_id),
            UNIQUE(student_id, course_id)
        )
    ''')
    
    # 5. 创建成绩表
    cursor.execute('''
        CREATE TABLE grades (
            grade_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            course_id TEXT NOT NULL,
            score REAL CHECK(score >= 0 AND score <= 100),
            grade_level TEXT,
            comment TEXT,
            FOREIGN KEY (student_id) REFERENCES students(student_id),
            FOREIGN KEY (course_id) REFERENCES courses(course_id),
            UNIQUE(student_id, course_id)
        )
    ''')
    
    # 6. 创建索引
    cursor.execute('CREATE INDEX idx_students_name ON students(name)')
    cursor.execute('CREATE INDEX idx_students_major ON students(major)')
    cursor.execute('CREATE INDEX idx_teachers_name ON teachers(name)')
    cursor.execute('CREATE INDEX idx_courses_name ON courses(course_name)')
    cursor.execute('CREATE INDEX idx_courses_teacher ON courses(teacher_id)')
    cursor.execute('CREATE INDEX idx_enrollments_student ON enrollments(student_id)')
    cursor.execute('CREATE INDEX idx_enrollments_course ON enrollments(course_id)')
    cursor.execute('CREATE INDEX idx_grades_student ON grades(student_id)')
    cursor.execute('CREATE INDEX idx_grades_course ON grades(course_id)')
    
    # 7. 添加示例数据
    
    # 教师数据
    cursor.execute('''
        INSERT INTO teachers (teacher_id, name, gender, department, phone, email) VALUES
        ('T001', '张三', '男', '计算机学院', '13800138001', 'zhangsan@university.edu'),
        ('T002', '李四', '女', '计算机学院', '13800138002', 'lisi@university.edu'),
        ('T003', '王五', '男', '数学学院', '13800138003', 'wangwu@university.edu'),
        ('T004', '赵六', '女', '电子工程学院', '13800138004', 'zhaoliu@university.edu'),
        ('T005', '钱七', '男', '计算机学院', '13800138005', 'qianqi@university.edu')
    ''')
    
    # 课程数据
    cursor.execute('''
        INSERT INTO courses (course_id, course_name, credits, teacher_id, capacity, schedule, classroom) VALUES
        ('C001', '数据库系统原理', 3.0, 'T001', 45, '周一3-4节', '教学楼A301'),
        ('C002', '数据结构与算法', 3.5, 'T002', 40, '周二1-2节', '教学楼B205'),
        ('C003', '高等数学', 4.0, 'T003', 60, '周三3-4节', '教学楼C101'),
        ('C004', '计算机网络', 3.0, 'T004', 35, '周四1-2节', '教学楼A402'),
        ('C005', '操作系统', 3.0, 'T005', 40, '周五3-4节', '教学楼B301'),
        ('C006', '软件工程', 3.0, 'T001', 30, '周一5-6节', '教学楼A301'),
        ('C007', '人工智能导论', 2.5, 'T002', 35, '周二5-6节', '教学楼B205'),
        ('C008', '数字电路', 3.0, 'T004', 40, '周三1-2节', '教学楼D101')
    ''')
    
    # 学生数据
    cursor.execute('''
        INSERT INTO students (student_id, name, gender, major, grade, phone, email) VALUES
        ('2021001', '小明', '男', '计算机科学与技术', '2021级', '13900139001', 'xiaoming@student.edu'),
        ('2021002', '小红', '女', '软件工程', '2021级', '13900139002', 'xiaohong@student.edu'),
        ('2021003', '小刚', '男', '计算机科学与技术', '2021级', '13900139003', 'xiaogang@student.edu'),
        ('2021004', '小丽', '女', '数据科学', '2021级', '13900139004', 'xiaoli@student.edu'),
        ('2021005', '小强', '男', '软件工程', '2021级', '13900139005', 'xiaoqiang@student.edu'),
        ('2022001', '小华', '男', '计算机科学与技术', '2022级', '13900139006', 'xiaohua@student.edu'),
        ('2022002', '小芳', '女', '人工智能', '2022级', '13900139007', 'xiaofang@student.edu'),
        ('2022003', '小军', '男', '软件工程', '2022级', '13900139008', 'xiaojun@student.edu'),
        ('2022004', '小雪', '女', '数据科学', '2022级', '13900139009', 'xiaoxue@student.edu'),
        ('2022005', '小龙', '男', '计算机科学与技术', '2022级', '13900139010', 'xiaolong@student.edu')
    ''')
    
    # 示例选课记录
    cursor.execute('''
        INSERT INTO enrollments (student_id, course_id, enroll_time, status) VALUES
        ('2021001', 'C001', '2024-09-01 08:00:00', '已选'),
        ('2021001', 'C002', '2024-09-01 08:05:00', '已选'),
        ('2021001', 'C005', '2024-09-01 08:10:00', '已选'),
        ('2021002', 'C001', '2024-09-01 08:15:00', '已选'),
        ('2021002', 'C003', '2024-09-01 08:20:00', '已选'),
        ('2021003', 'C002', '2024-09-01 08:25:00', '已选'),
        ('2021003', 'C004', '2024-09-01 08:30:00', '已选'),
        ('2021004', 'C001', '2024-09-01 08:35:00', '已选'),
        ('2021004', 'C006', '2024-09-01 08:40:00', '已选'),
        ('2021005', 'C002', '2024-09-01 08:45:00', '已选'),
        ('2021005', 'C007', '2024-09-01 08:50:00', '已选'),
        ('2022001', 'C001', '2024-09-01 09:00:00', '已选'),
        ('2022001', 'C002', '2024-09-01 09:05:00', '已选'),
        ('2022002', 'C005', '2024-09-01 09:10:00', '已选'),
        ('2022002', 'C007', '2024-09-01 09:15:00', '已选'),
        ('2022003', 'C003', '2024-09-01 09:20:00', '已选'),
        ('2022003', 'C004', '2024-09-01 09:25:00', '已选'),
        ('2022004', 'C006', '2024-09-01 09:30:00', '已选'),
        ('2022004', 'C008', '2024-09-01 09:35:00', '已选'),
        ('2022005', 'C001', '2024-09-01 09:40:00', '已选'),
        ('2022005', 'C005', '2024-09-01 09:45:00', '已选')
    ''')
    
    # 示例成绩记录
    cursor.execute('''
        INSERT INTO grades (student_id, course_id, score, grade_level, comment) VALUES
        ('2021001', 'C001', 92.5, 'A', '优秀'),
        ('2021001', 'C002', 85.0, 'B', '良好'),
        ('2021002', 'C001', 78.5, 'C', '中等'),
        ('2021002', 'C003', 90.0, 'A', '优秀'),
        ('2021003', 'C002', 82.0, 'B', '良好'),
        ('2021003', 'C004', 75.0, 'C', '中等'),
        ('2021004', 'C001', 88.0, 'B', '良好'),
        ('2021005', 'C002', 95.0, 'A', '优秀'),
        ('2022001', 'C001', 80.0, 'B', '良好'),
        ('2022002', 'C005', 87.5, 'B', '良好')
    ''')
    
    conn.commit()
    conn.close()
    print("数据库初始化完成")

# ========== 学生管理 ==========

@app.route('/api/students', methods=['GET'])
def get_students():
    """获取所有学生列表"""
    conn = get_db()
    cursor = conn.execute('SELECT * FROM students ORDER BY student_id')
    students = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'data': students})

@app.route('/api/students/<student_id>', methods=['GET'])
def get_student(student_id):
    """获取单个学生信息"""
    conn = get_db()
    cursor = conn.execute('SELECT * FROM students WHERE student_id = ?', (student_id,))
    student = cursor.fetchone()
    conn.close()
    
    if student:
        return jsonify({'success': True, 'data': dict(student)})
    else:
        return jsonify({'success': False, 'message': '学生不存在'}), 404

@app.route('/api/students', methods=['POST'])
def add_student():
    """添加新学生"""
    data = request.get_json()
    
    required_fields = ['student_id', 'name', 'gender', 'major', 'grade']
    for field in required_fields:
        if field not in data:
            return jsonify({'success': False, 'message': f'缺少必填字段: {field}'}), 400
    
    conn = get_db()
    try:
        conn.execute('''
            INSERT INTO students (student_id, name, gender, major, grade, phone, email)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['student_id'],
            data['name'],
            data['gender'],
            data['major'],
            data['grade'],
            data.get('phone', ''),
            data.get('email', '')
        ))
        conn.commit()
        return jsonify({'success': True, 'message': '学生添加成功'}), 201
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': '学号已存在'}), 400
    finally:
        conn.close()

@app.route('/api/students/<student_id>', methods=['PUT'])
def update_student(student_id):
    """更新学生信息"""
    data = request.get_json()
    
    conn = get_db()
    try:
        # 构建更新语句
        update_fields = []
        params = []
        
        if 'name' in data:
            update_fields.append('name = ?')
            params.append(data['name'])
        if 'gender' in data:
            update_fields.append('gender = ?')
            params.append(data['gender'])
        if 'major' in data:
            update_fields.append('major = ?')
            params.append(data['major'])
        if 'grade' in data:
            update_fields.append('grade = ?')
            params.append(data['grade'])
        if 'phone' in data:
            update_fields.append('phone = ?')
            params.append(data['phone'])
        if 'email' in data:
            update_fields.append('email = ?')
            params.append(data['email'])
        
        if not update_fields:
            return jsonify({'success': False, 'message': '没有提供更新字段'}), 400
        
        params.append(student_id)
        sql = 'UPDATE students SET ' + ', '.join(update_fields) + ' WHERE student_id = ?'
        
        conn.execute(sql, params)
        if conn.total_changes > 0:
            conn.commit()
            return jsonify({'success': True, 'message': '学生信息更新成功'})
        else:
            return jsonify({'success': False, 'message': '学生不存在'}), 404
    finally:
        conn.close()

@app.route('/api/students/<student_id>', methods=['DELETE'])
def delete_student(student_id):
    """删除学生"""
    conn = get_db()
    conn.execute('DELETE FROM students WHERE student_id = ?', (student_id,))
    
    if conn.total_changes > 0:
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': '学生删除成功'})
    else:
        conn.close()
        return jsonify({'success': False, 'message': '学生不存在'}), 404

# ========== 教师管理 ==========

@app.route('/api/teachers', methods=['GET'])
def get_teachers():
    """获取所有教师列表"""
    conn = get_db()
    cursor = conn.execute('SELECT * FROM teachers ORDER BY teacher_id')
    teachers = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'data': teachers})

@app.route('/api/teachers/<teacher_id>', methods=['GET'])
def get_teacher(teacher_id):
    """获取单个教师信息"""
    conn = get_db()
    cursor = conn.execute('SELECT * FROM teachers WHERE teacher_id = ?', (teacher_id,))
    teacher = cursor.fetchone()
    conn.close()
    
    if teacher:
        return jsonify({'success': True, 'data': dict(teacher)})
    else:
        return jsonify({'success': False, 'message': '教师不存在'}), 404

@app.route('/api/teachers', methods=['POST'])
def add_teacher():
    """添加新教师"""
    data = request.get_json()
    
    required_fields = ['teacher_id', 'name', 'gender', 'department']
    for field in required_fields:
        if field not in data:
            return jsonify({'success': False, 'message': f'缺少必填字段: {field}'}), 400
    
    conn = get_db()
    try:
        conn.execute('''
            INSERT INTO teachers (teacher_id, name, gender, department, phone, email)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            data['teacher_id'],
            data['name'],
            data['gender'],
            data['department'],
            data.get('phone', ''),
            data.get('email', '')
        ))
        conn.commit()
        return jsonify({'success': True, 'message': '教师添加成功'}), 201
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': '教师编号已存在'}), 400
    finally:
        conn.close()

@app.route('/api/teachers/<teacher_id>', methods=['PUT'])
def update_teacher(teacher_id):
    """更新教师信息"""
    data = request.get_json()
    
    conn = get_db()
    try:
        update_fields = []
        params = []
        
        if 'name' in data:
            update_fields.append('name = ?')
            params.append(data['name'])
        if 'gender' in data:
            update_fields.append('gender = ?')
            params.append(data['gender'])
        if 'department' in data:
            update_fields.append('department = ?')
            params.append(data['department'])
        if 'phone' in data:
            update_fields.append('phone = ?')
            params.append(data['phone'])
        if 'email' in data:
            update_fields.append('email = ?')
            params.append(data['email'])
        
        if not update_fields:
            return jsonify({'success': False, 'message': '没有提供更新字段'}), 400
        
        params.append(teacher_id)
        sql = 'UPDATE teachers SET ' + ', '.join(update_fields) + ' WHERE teacher_id = ?'
        
        conn.execute(sql, params)
        if conn.total_changes > 0:
            conn.commit()
            return jsonify({'success': True, 'message': '教师信息更新成功'})
        else:
            return jsonify({'success': False, 'message': '教师不存在'}), 404
    finally:
        conn.close()

@app.route('/api/teachers/<teacher_id>', methods=['DELETE'])
def delete_teacher(teacher_id):
    """删除教师"""
    conn = get_db()
    conn.execute('DELETE FROM teachers WHERE teacher_id = ?', (teacher_id,))
    
    if conn.total_changes > 0:
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': '教师删除成功'})
    else:
        conn.close()
        return jsonify({'success': False, 'message': '教师不存在'}), 404

# ========== 课程管理 ==========

@app.route('/api/courses', methods=['GET'])
def get_courses():
    """获取所有课程列表"""
    conn = get_db()
    cursor = conn.execute('''
        SELECT c.*, t.name as teacher_name
        FROM courses c
        LEFT JOIN teachers t ON c.teacher_id = t.teacher_id
        ORDER BY c.course_id
    ''')
    courses = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'data': courses})

@app.route('/api/courses/<course_id>', methods=['GET'])
def get_course(course_id):
    """获取单个课程信息"""
    conn = get_db()
    cursor = conn.execute('''
        SELECT c.*, t.name as teacher_name
        FROM courses c
        LEFT JOIN teachers t ON c.teacher_id = t.teacher_id
        WHERE c.course_id = ?
    ''', (course_id,))
    course = cursor.fetchone()
    conn.close()
    
    if course:
        return jsonify({'success': True, 'data': dict(course)})
    else:
        return jsonify({'success': False, 'message': '课程不存在'}), 404

@app.route('/api/courses', methods=['POST'])
def add_course():
    """添加新课程"""
    data = request.get_json()
    
    required_fields = ['course_id', 'course_name', 'credits', 'schedule']
    for field in required_fields:
        if field not in data:
            return jsonify({'success': False, 'message': f'缺少必填字段: {field}'}), 400
    
    conn = get_db()
    try:
        conn.execute('''
            INSERT INTO courses (course_id, course_name, credits, teacher_id, capacity, schedule, classroom)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['course_id'],
            data['course_name'],
            data['credits'],
            data.get('teacher_id', ''),
            data.get('capacity', 30),
            data['schedule'],
            data.get('classroom', '')
        ))
        conn.commit()
        return jsonify({'success': True, 'message': '课程添加成功'}), 201
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': '课程编号已存在'}), 400
    finally:
        conn.close()

@app.route('/api/courses/<course_id>', methods=['PUT'])
def update_course(course_id):
    """更新课程信息"""
    data = request.get_json()
    
    conn = get_db()
    try:
        update_fields = []
        params = []
        
        if 'course_name' in data:
            update_fields.append('course_name = ?')
            params.append(data['course_name'])
        if 'credits' in data:
            update_fields.append('credits = ?')
            params.append(data['credits'])
        if 'teacher_id' in data:
            update_fields.append('teacher_id = ?')
            params.append(data['teacher_id'])
        if 'capacity' in data:
            update_fields.append('capacity = ?')
            params.append(data['capacity'])
        if 'schedule' in data:
            update_fields.append('schedule = ?')
            params.append(data['schedule'])
        if 'classroom' in data:
            update_fields.append('classroom = ?')
            params.append(data['classroom'])
        
        if not update_fields:
            return jsonify({'success': False, 'message': '没有提供更新字段'}), 400
        
        params.append(course_id)
        sql = 'UPDATE courses SET ' + ', '.join(update_fields) + ' WHERE course_id = ?'
        
        conn.execute(sql, params)
        if conn.total_changes > 0:
            conn.commit()
            return jsonify({'success': True, 'message': '课程信息更新成功'})
        else:
            return jsonify({'success': False, 'message': '课程不存在'}), 404
    finally:
        conn.close()

@app.route('/api/courses/<course_id>', methods=['DELETE'])
def delete_course(course_id):
    """删除课程"""
    conn = get_db()
    conn.execute('DELETE FROM courses WHERE course_id = ?', (course_id,))
    
    if conn.total_changes > 0:
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': '课程删除成功'})
    else:
        conn.close()
        return jsonify({'success': False, 'message': '课程不存在'}), 404

# ========== 选课管理 ==========

@app.route('/api/enrollments', methods=['GET'])
def get_enrollments():
    """获取所有选课记录"""
    conn = get_db()
    cursor = conn.execute('''
        SELECT e.*, s.name as student_name, c.course_name
        FROM enrollments e
        LEFT JOIN students s ON e.student_id = s.student_id
        LEFT JOIN courses c ON e.course_id = c.course_id
        WHERE e.status = '已选'
        ORDER BY e.enroll_time DESC
    ''')
    enrollments = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'data': enrollments})

@app.route('/api/enrollments/student/<student_id>', methods=['GET'])
def get_student_enrollments(student_id):
    """获取学生的选课记录（课表）"""
    conn = get_db()
    cursor = conn.execute('''
        SELECT e.*, c.course_name, c.credits, c.schedule, c.classroom, t.name as teacher_name
        FROM enrollments e
        LEFT JOIN courses c ON e.course_id = c.course_id
        LEFT JOIN teachers t ON c.teacher_id = t.teacher_id
        WHERE e.student_id = ? AND e.status = '已选'
        ORDER BY c.schedule
    ''', (student_id,))
    enrollments = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'data': enrollments})

@app.route('/api/enrollments/course/<course_id>', methods=['GET'])
def get_course_students(course_id):
    """获取课程的学生名单"""
    conn = get_db()
    cursor = conn.execute('''
        SELECT e.*, s.name as student_name, s.major, s.grade
        FROM enrollments e
        LEFT JOIN students s ON e.student_id = s.student_id
        WHERE e.course_id = ? AND e.status = '已选'
        ORDER BY s.student_id
    ''', (course_id,))
    students = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'data': students})

@app.route('/api/enrollments', methods=['POST'])
def enroll_course():
    """学生选课"""
    data = request.get_json()
    
    required_fields = ['student_id', 'course_id']
    for field in required_fields:
        if field not in data:
            return jsonify({'success': False, 'message': f'缺少必填字段: {field}'}), 400
    
    student_id = data['student_id']
    course_id = data['course_id']
    
    conn = get_db()
    try:
        # 1. 检查学生是否存在
        cursor = conn.execute('SELECT * FROM students WHERE student_id = ?', (student_id,))
        if not cursor.fetchone():
            return jsonify({'success': False, 'message': '学生不存在'}), 404
        
        # 2. 检查课程是否存在
        cursor = conn.execute('SELECT * FROM courses WHERE course_id = ?', (course_id,))
        course = cursor.fetchone()
        if not course:
            return jsonify({'success': False, 'message': '课程不存在'}), 404
        
        # 3. 检查是否已选该课程
        cursor = conn.execute('''
            SELECT * FROM enrollments 
            WHERE student_id = ? AND course_id = ? AND status = '已选'
        ''', (student_id, course_id))
        if cursor.fetchone():
            return jsonify({'success': False, 'message': '已选该课程'}), 400
        
        # 4. 检查课程容量
        cursor = conn.execute('''
            SELECT COUNT(*) as count 
            FROM enrollments 
            WHERE course_id = ? AND status = '已选'
        ''', (course_id,))
        current_count = cursor.fetchone()['count']
        if current_count >= course['capacity']:
            return jsonify({'success': False, 'message': '课程已满'}), 400
        
        # 5. 检查时间冲突
        cursor = conn.execute('''
            SELECT c.schedule 
            FROM enrollments e
            LEFT JOIN courses c ON e.course_id = c.course_id
            WHERE e.student_id = ? AND e.status = '已选'
        ''', (student_id,))
        existing_schedules = [row['schedule'] for row in cursor.fetchall()]
        if course['schedule'] in existing_schedules:
            return jsonify({'success': False, 'message': '选课时间冲突'}), 400
        
        # 6. 执行选课
        conn.execute('''
            INSERT INTO enrollments (student_id, course_id, status)
            VALUES (?, ?, '已选')
        ''', (student_id, course_id))
        conn.commit()
        
        return jsonify({'success': True, 'message': '选课成功'}), 201
    finally:
        conn.close()

@app.route('/api/enrollments/<enrollment_id>', methods=['PUT'])
def drop_course(enrollment_id):
    """学生退课"""
    conn = get_db()
    try:
        conn.execute('UPDATE enrollments SET status = ? WHERE enrollment_id = ?', ('退课', enrollment_id))
        
        if conn.total_changes > 0:
            conn.commit()
            return jsonify({'success': True, 'message': '退课成功'})
        else:
            return jsonify({'success': False, 'message': '选课记录不存在'}), 404
    finally:
        conn.close()

# ========== 成绩管理 ==========

@app.route('/api/grades', methods=['GET'])
def get_grades():
    """获取所有成绩记录"""
    conn = get_db()
    cursor = conn.execute('''
        SELECT g.*, s.name as student_name, c.course_name
        FROM grades g
        LEFT JOIN students s ON g.student_id = s.student_id
        LEFT JOIN courses c ON g.course_id = c.course_id
        ORDER BY g.student_id, g.course_id
    ''')
    grades = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'data': grades})

@app.route('/api/grades/student/<student_id>', methods=['GET'])
def get_student_grades(student_id):
    """获取学生成绩"""
    conn = get_db()
    cursor = conn.execute('''
        SELECT g.*, c.course_name, c.credits
        FROM grades g
        LEFT JOIN courses c ON g.course_id = c.course_id
        WHERE g.student_id = ?
        ORDER BY c.course_id
    ''', (student_id,))
    grades = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'data': grades})

@app.route('/api/grades/course/<course_id>', methods=['GET'])
def get_course_grades(course_id):
    """获取课程成绩列表"""
    conn = get_db()
    cursor = conn.execute('''
        SELECT g.*, s.name as student_name, s.major
        FROM grades g
        LEFT JOIN students s ON g.student_id = s.student_id
        WHERE g.course_id = ?
        ORDER BY g.score DESC
    ''', (course_id,))
    grades = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify({'success': True, 'data': grades})

@app.route('/api/grades', methods=['POST'])
def add_grade():
    """录入成绩"""
    data = request.get_json()
    
    required_fields = ['student_id', 'course_id', 'score']
    for field in required_fields:
        if field not in data:
            return jsonify({'success': False, 'message': f'缺少必填字段: {field}'}), 400
    
    score = float(data['score'])
    if score < 0 or score > 100:
        return jsonify({'success': False, 'message': '分数必须在0-100之间'}), 400
    
    # 计算等级
    if score >= 90:
        grade_level = 'A'
    elif score >= 80:
        grade_level = 'B'
    elif score >= 70:
        grade_level = 'C'
    elif score >= 60:
        grade_level = 'D'
    else:
        grade_level = 'F'
    
    conn = get_db()
    try:
        conn.execute('''
            INSERT OR REPLACE INTO grades (student_id, course_id, score, grade_level, comment)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            data['student_id'],
            data['course_id'],
            score,
            grade_level,
            data.get('comment', '')
        ))
        conn.commit()
        return jsonify({'success': True, 'message': '成绩录入成功'}), 201
    except sqlite3.Error as e:
        return jsonify({'success': False, 'message': f'录入失败: {str(e)}'}), 400
    finally:
        conn.close()

@app.route('/api/grades/<student_id>/<course_id>', methods=['PUT'])
def update_grade(student_id, course_id):
    """更新成绩"""
    data = request.get_json()
    
    if 'score' not in data:
        return jsonify({'success': False, 'message': '缺少分数字段'}), 400
    
    score = float(data['score'])
    if score < 0 or score > 100:
        return jsonify({'success': False, 'message': '分数必须在0-100之间'}), 400
    
    # 计算等级
    if score >= 90:
        grade_level = 'A'
    elif score >= 80:
        grade_level = 'B'
    elif score >= 70:
        grade_level = 'C'
    elif score >= 60:
        grade_level = 'D'
    else:
        grade_level = 'F'
    
    conn = get_db()
    try:
        conn.execute('''
            UPDATE grades 
            SET score = ?, grade_level = ?, comment = ?
            WHERE student_id = ? AND course_id = ?
        ''', (
            score,
            grade_level,
            data.get('comment', ''),
            student_id,
            course_id
        ))
        
        if conn.total_changes > 0:
            conn.commit()
            return jsonify({'success': True, 'message': '成绩更新成功'})
        else:
            return jsonify({'success': False, 'message': '成绩记录不存在'}), 404
    finally:
        conn.close()

@app.route('/api/grades/statistics/course/<course_id>', methods=['GET'])
def get_course_statistics(course_id):
    """获取课程成绩统计"""
    conn = get_db()
    cursor = conn.execute('''
        SELECT 
            COUNT(*) as total_students,
            AVG(score) as avg_score,
            MAX(score) as max_score,
            MIN(score) as min_score
        FROM grades
        WHERE course_id = ? AND score IS NOT NULL
    ''', (course_id,))
    stats = cursor.fetchone()
    
    if stats and stats['total_students'] > 0:
        stats = dict(stats)
        stats['course_id'] = course_id
        cursor = conn.execute('SELECT course_name FROM courses WHERE course_id = ?', (course_id,))
        course = cursor.fetchone()
        if course:
            stats['course_name'] = course['course_name']
        conn.close()
        return jsonify({'success': True, 'data': stats})
    else:
        conn.close()
        return jsonify({'success': False, 'message': '该课程暂无成绩数据'}), 404

# ========== 首页路由 ==========

@app.route('/')
def index():
    return app.send_static_file('index.html')

if __name__ == '__main__':
    # 初始化数据库
    init_db()
    # 启动服务器
    app.run(debug=True, host='0.0.0.0', port=5000)
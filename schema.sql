-- 学生选课管理系统 - 数据库建表SQL
-- 数据库：student_course_management
-- 版本：1.0

-- 1. 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS student_course_management 
DEFAULT CHARACTER SET utf8mb4 
DEFAULT COLLATE utf8mb4_unicode_ci;

USE student_course_management;

-- 2. 学生表 (students)
-- 存储学生基本信息
CREATE TABLE IF NOT EXISTS students (
    student_id VARCHAR(20) PRIMARY KEY COMMENT '学号（主键）',
    name VARCHAR(50) NOT NULL COMMENT '姓名',
    gender ENUM('男', '女') NOT NULL COMMENT '性别',
    major VARCHAR(50) NOT NULL COMMENT '专业',
    grade VARCHAR(20) NOT NULL COMMENT '年级',
    phone VARCHAR(20) COMMENT '联系电话',
    email VARCHAR(100) COMMENT '邮箱',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='学生信息表';

-- 3. 教师表 (teachers)
-- 存储教师基本信息
CREATE TABLE IF NOT EXISTS teachers (
    teacher_id VARCHAR(20) PRIMARY KEY COMMENT '教师编号（主键）',
    name VARCHAR(50) NOT NULL COMMENT '姓名',
    gender ENUM('男', '女') NOT NULL COMMENT '性别',
    department VARCHAR(50) NOT NULL COMMENT '院系',
    phone VARCHAR(20) COMMENT '联系电话',
    email VARCHAR(100) COMMENT '邮箱'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='教师信息表';

-- 4. 课程表 (courses)
-- 存储课程基本信息
CREATE TABLE IF NOT EXISTS courses (
    course_id VARCHAR(20) PRIMARY KEY COMMENT '课程编号（主键）',
    course_name VARCHAR(100) NOT NULL COMMENT '课程名称',
    credits DECIMAL(3,1) NOT NULL COMMENT '学分',
    teacher_id VARCHAR(20) COMMENT '授课教师编号（外键）',
    capacity INT NOT NULL DEFAULT 30 COMMENT '课程容量',
    schedule VARCHAR(50) NOT NULL COMMENT '上课时间',
    classroom VARCHAR(50) COMMENT '上课地点',
    FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id) 
        ON DELETE SET NULL 
        ON UPDATE CASCADE COMMENT '教师删除时课程教师字段设为NULL'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='课程信息表';

-- 5. 选课记录表 (enrollments)
-- 记录学生选课关系
CREATE TABLE IF NOT EXISTS enrollments (
    enrollment_id INT PRIMARY KEY AUTO_INCREMENT COMMENT '选课记录ID（主键，自增）',
    student_id VARCHAR(20) NOT NULL COMMENT '学生学号（外键）',
    course_id VARCHAR(20) NOT NULL COMMENT '课程编号（外键）',
    enroll_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '选课时间',
    status ENUM('已选', '退课') DEFAULT '已选' COMMENT '选课状态',
    FOREIGN KEY (student_id) REFERENCES students(student_id) 
        ON DELETE CASCADE 
        ON UPDATE CASCADE COMMENT '学生删除时级联删除选课记录',
    FOREIGN KEY (course_id) REFERENCES courses(course_id) 
        ON DELETE CASCADE 
        ON UPDATE CASCADE COMMENT '课程删除时级联删除选课记录',
    UNIQUE KEY uk_student_course (student_id, course_id) COMMENT '学生不能重复选同一门课'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='选课记录表';

-- 6. 成绩表 (grades)
-- 记录学生课程成绩
CREATE TABLE IF NOT EXISTS grades (
    grade_id INT PRIMARY KEY AUTO_INCREMENT COMMENT '成绩记录ID（主键，自增）',
    student_id VARCHAR(20) NOT NULL COMMENT '学生学号（外键）',
    course_id VARCHAR(20) NOT NULL COMMENT '课程编号（外键）',
    score DECIMAL(5,2) COMMENT '分数（0-100）',
    grade_level CHAR(2) COMMENT '等级（A/B/C/D/F）',
    comment VARCHAR(200) COMMENT '评语',
    FOREIGN KEY (student_id) REFERENCES students(student_id) 
        ON DELETE CASCADE 
        ON UPDATE CASCADE COMMENT '学生删除时级联删除成绩',
    FOREIGN KEY (course_id) REFERENCES courses(course_id) 
        ON DELETE CASCADE 
        ON UPDATE CASCADE COMMENT '课程删除时级联删除成绩',
    UNIQUE KEY uk_student_course_grade (student_id, course_id) COMMENT '同一学生同一课程只有一个成绩',
    CONSTRAINT chk_score_range CHECK (score >= 0 AND score <= 100) COMMENT '分数范围约束'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='成绩表';

-- 7. 创建索引（优化查询性能）
-- 学生表索引
CREATE INDEX idx_students_name ON students(name);
CREATE INDEX idx_students_major ON students(major);

-- 教师表索引
CREATE INDEX idx_teachers_name ON teachers(name);

-- 课程表索引
CREATE INDEX idx_courses_name ON courses(course_name);
CREATE INDEX idx_courses_teacher ON courses(teacher_id);

-- 选课记录表索引
CREATE INDEX idx_enrollments_student ON enrollments(student_id);
CREATE INDEX idx_enrollments_course ON enrollments(course_id);

-- 成绩表索引
CREATE INDEX idx_grades_student ON grades(student_id);
CREATE INDEX idx_grades_course ON grades(course_id);

-- 8. 添加示例数据（可选）
-- 教师数据
INSERT INTO teachers (teacher_id, name, gender, department, phone, email) VALUES
('T001', '张三', '男', '计算机学院', '13800138001', 'zhangsan@university.edu'),
('T002', '李四', '女', '计算机学院', '13800138002', 'lisi@university.edu'),
('T003', '王五', '男', '数学学院', '13800138003', 'wangwu@university.edu'),
('T004', '赵六', '女', '电子工程学院', '13800138004', 'zhaoliu@university.edu'),
('T005', '钱七', '男', '计算机学院', '13800138005', 'qianqi@university.edu');

-- 课程数据
INSERT INTO courses (course_id, course_name, credits, teacher_id, capacity, schedule, classroom) VALUES
('C001', '数据库系统原理', 3.0, 'T001', 45, '周一3-4节', '教学楼A301'),
('C002', '数据结构与算法', 3.5, 'T002', 40, '周二1-2节', '教学楼B205'),
('C003', '高等数学', 4.0, 'T003', 60, '周三3-4节', '教学楼C101'),
('C004', '计算机网络', 3.0, 'T004', 35, '周四1-2节', '教学楼A402'),
('C005', '操作系统', 3.0, 'T005', 40, '周五3-4节', '教学楼B301'),
('C006', '软件工程', 3.0, 'T001', 30, '周一5-6节', '教学楼A301'),
('C007', '人工智能导论', 2.5, 'T002', 35, '周二5-6节', '教学楼B205'),
('C008', '数字电路', 3.0, 'T004', 40, '周三1-2节', '教学楼D101');

-- 学生数据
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
('2022005', '小龙', '男', '计算机科学与技术', '2022级', '13900139010', 'xiaolong@student.edu');

-- 示例选课记录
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
('2022005', 'C005', '2024-09-01 09:45:00', '已选');

-- 示例成绩记录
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
('2022002', 'C005', 87.5, 'B', '良好');

-- 查询验证
SELECT '学生表记录数:', COUNT(*) FROM students;
SELECT '教师表记录数:', COUNT(*) FROM teachers;
SELECT '课程表记录数:', COUNT(*) FROM courses;
SELECT '选课记录表记录数:', COUNT(*) FROM enrollments;
SELECT '成绩表记录数:', COUNT(*) FROM grades;
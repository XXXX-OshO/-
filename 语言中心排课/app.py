import streamlit as st
from datetime import datetime
import json
import os
import pandas as pd

# 设置页面配置
st.set_page_config(
    page_title="学校排课系统",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 初始化数据存储
if 'teachers' not in st.session_state:
    st.session_state.teachers = {}
    # 添加一些示例教师数据
    st.session_state.teachers = {
        "t001": {"id": "t001", "name": "张老师", "subject": "数学", "total_hours": 0},
        "t002": {"id": "t002", "name": "李老师", "subject": "语文", "total_hours": 0},
        "t003": {"id": "t003", "name": "王老师", "subject": "英语", "total_hours": 0}
    }

if 'courses' not in st.session_state:
    st.session_state.courses = []
    # 添加一些示例课程数据
    st.session_state.courses = [
        {"id": "c001", "teacher_id": "t001", "teacher_name": "张老师", "day": "周一", "start_time": "08:00", "end_time": "09:40", "subject": "数学", "classroom": "A101"},
        {"id": "c002", "teacher_id": "t002", "teacher_name": "李老师", "day": "周一", "start_time": "10:00", "end_time": "11:40", "subject": "语文", "classroom": "B102"},
        {"id": "c003", "teacher_id": "t003", "teacher_name": "王老师", "day": "周二", "start_time": "08:00", "end_time": "09:40", "subject": "英语", "classroom": "C103"}
    ]

# 保存数据到文件
def save_data():
    with open('teachers_data.json', 'w', encoding='utf-8') as f:
        json.dump(st.session_state.teachers, f, ensure_ascii=False)
    with open('courses_data.json', 'w', encoding='utf-8') as f:
        json.dump(st.session_state.courses, f, ensure_ascii=False)

# 从文件加载数据
def load_data():
    if os.path.exists('teachers_data.json'):
        with open('teachers_data.json', 'r', encoding='utf-8') as f:
            st.session_state.teachers = json.load(f)
    if os.path.exists('courses_data.json'):
        with open('courses_data.json', 'r', encoding='utf-8') as f:
            st.session_state.courses = json.load(f)

# 计算教师总课时
def calculate_teacher_hours():
    for teacher_id in st.session_state.teachers:
        teacher_courses = [course for course in st.session_state.courses if course['teacher_id'] == teacher_id]
        total_hours = 0
        for course in teacher_courses:
            start = datetime.strptime(course['start_time'], '%H:%M')
            end = datetime.strptime(course['end_time'], '%H:%M')
            duration = (end - start).total_seconds() / 3600
            total_hours += duration
        st.session_state.teachers[teacher_id]['total_hours'] = round(total_hours, 1)

# 加载已有数据
load_data()
calculate_teacher_hours()

# 侧边栏导航
st.sidebar.title("排课系统导航")
page = st.sidebar.radio(
    "选择功能",
    ["添加教师", "添加课程", "教师课表", "整体课表", "教师档案"]
)

# 主页面标题
st.title("学校排课系统📚")

# 添加教师页面
if page == "添加教师":
    st.header("添加新教师")
    with st.form("add_teacher_form"):
        teacher_name = st.text_input("教师姓名")
        teacher_subject = st.text_input("教授科目（可选）")
        submit_button = st.form_submit_button("添加教师")
        
        if submit_button:
            if not teacher_name:
                st.error("请填写教师姓名")
            else:
                # 检查教师是否已存在
                if any(teacher['name'] == teacher_name for teacher in st.session_state.teachers.values()):
                    st.error("该教师已存在")
                else:
                    # 生成教师ID
                    teacher_id = f"t{len(st.session_state.teachers) + 1:03d}"
                    st.session_state.teachers[teacher_id] = {
                        "id": teacher_id,
                        "name": teacher_name,
                        "subject": teacher_subject or "未设置",
                        "total_hours": 0
                    }
                    save_data()
                    st.success(f"成功添加教师：{teacher_name}")

    # 显示现有教师列表和删除功能
    st.subheader("现有教师列表")
    if st.session_state.teachers:
        # 直接使用教师值列表作为数据
        teachers_data = list(st.session_state.teachers.values())
        st.dataframe(teachers_data)
        
        # 添加删除教师功能
        st.subheader("删除教师")
        teacher_names = [teacher['name'] for teacher in st.session_state.teachers.values()]
        teacher_to_delete = st.selectbox("选择要删除的教师", teacher_names, key="delete_teacher_select")
        
        if st.button("删除所选教师", key="delete_teacher_button"):
            # 查找教师ID
            teacher_id_to_delete = None
            for teacher_id, teacher in st.session_state.teachers.items():
                if teacher['name'] == teacher_to_delete:
                    teacher_id_to_delete = teacher_id
                    break
            
            if teacher_id_to_delete:
                # 删除该教师的所有课程
                st.session_state.courses = [course for course in st.session_state.courses 
                                           if course['teacher_id'] != teacher_id_to_delete]
                
                # 删除教师
                del st.session_state.teachers[teacher_id_to_delete]
                save_data()
                st.success(f"成功删除教师：{teacher_to_delete}")
                # 刷新页面
                st.rerun()
    else:
        st.info("暂无教师数据")

# 添加课程页面
elif page == "添加课程":
    st.header("添加新课程")
    
    if not st.session_state.teachers:
        st.error("请先添加教师")
    else:
        with st.form("add_course_form"):
            # 选择教师
            teacher_names = [teacher['name'] for teacher in st.session_state.teachers.values()]
            selected_teacher_name = st.selectbox("选择教师", teacher_names)
            
            # 获取教师ID
            selected_teacher_id = None
            for teacher_id, teacher in st.session_state.teachers.items():
                if teacher['name'] == selected_teacher_name:
                    selected_teacher_id = teacher_id
                    break
            
            # 选择星期（多选）
            weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
            selected_days = st.multiselect("选择星期（可多选）", weekdays)
            
            # 选择时间
            col1, col2 = st.columns(2)
            with col1:
                start_time_str = st.text_input("开始时间 (格式: HH:MM)", "08:00")
            with col2:
                end_time_str = st.text_input("结束时间 (格式: HH:MM)", "09:40")
            
            # 输入课程信息
            classroom = st.text_input("教室")
            # 添加科目输入字段
            course_subject = st.text_input("教授科目")
            
            submit_button = st.form_submit_button("添加课程")
            
            if submit_button:
                # 验证输入
                if not selected_teacher_id or not selected_days or not start_time_str or not end_time_str or not classroom or not course_subject:
                    st.error("请填写所有必填字段")
                else:
                    try:
                        # 验证时间格式
                        start_time = datetime.strptime(start_time_str, '%H:%M')
                        end_time = datetime.strptime(end_time_str, '%H:%M')
                        
                        # 验证结束时间是否晚于开始时间
                        if end_time <= start_time:
                            st.error("结束时间必须晚于开始时间")
                        else:
                            # 检查时间冲突
                            conflict_found = False
                            conflict_day = ""
                            for day in selected_days:
                                for course in st.session_state.courses:
                                    if course['teacher_id'] == selected_teacher_id and course['day'] == day:
                                        course_start = datetime.strptime(course['start_time'], '%H:%M')
                                        course_end = datetime.strptime(course['end_time'], '%H:%M')
                                        if ((start_time >= course_start and start_time < course_end) or 
                                            (end_time > course_start and end_time <= course_end) or 
                                            (start_time <= course_start and end_time >= course_end)):
                                            conflict_found = True
                                            conflict_day = day
                                            break
                                if conflict_found:
                                    break
                            
                            if conflict_found:
                                st.error(f"该教师在{conflict_day}所选时间段已有课程安排，存在时间冲突")
                            else:
                                # 添加课程到每个选定的日期
                                new_courses_added = 0
                                for day in selected_days:
                                    # 生成课程ID
                                    course_id = f"c{len(st.session_state.courses) + 1:03d}"
                                    
                                    # 添加课程
                                    new_course = {
                                        "id": course_id,
                                        "teacher_id": selected_teacher_id,
                                        "teacher_name": selected_teacher_name,
                                        "day": day,
                                        "start_time": start_time_str,
                                        "end_time": end_time_str,
                                        "subject": course_subject,
                                        "classroom": classroom
                                    }
                                    st.session_state.courses.append(new_course)
                                    new_courses_added += 1
                                
                                # 更新教师课时
                                calculate_teacher_hours()
                                
                                # 保存数据
                                save_data()
                                
                                st.success(f"成功添加{new_courses_added}门课程：{selected_teacher_name} - {course_subject}")
                    except ValueError:
                        st.error("请输入正确的时间格式 (HH:MM)")
    
    # 显示现有课程列表和删除功能
    st.subheader("现有课程列表")
    if st.session_state.courses:
        # 直接使用课程列表作为数据
        st.dataframe(st.session_state.courses)
        
        # 添加删除课程功能
        st.subheader("删除课程")
        # 创建课程选择列表，显示教师、科目、时间等信息
        course_options = [f"{course['teacher_name']} - {course['subject']} - {course['day']} {course['start_time']}-{course['end_time']} ({course['classroom']})" 
                         for course in st.session_state.courses]
        
        if course_options:
            course_to_delete_idx = st.selectbox("选择要删除的课程", range(len(course_options)), 
                                              format_func=lambda x: course_options[x], 
                                              key="delete_course_select")
            
            if st.button("删除所选课程", key="delete_course_button"):
                # 删除课程
                deleted_course = st.session_state.courses.pop(course_to_delete_idx)
                # 更新教师课时
                calculate_teacher_hours()
                # 保存数据
                save_data()
                st.success(f"成功删除课程：{deleted_course['teacher_name']} - {deleted_course['subject']}")
                # 刷新页面
                st.rerun()
    else:
        st.info("暂无课程数据")

# 教师课表页面
elif page == "教师课表":
    st.header("查看教师课表")
    
    if not st.session_state.teachers:
        st.error("暂无教师数据")
    else:
        # 选择教师
        teacher_names = [teacher['name'] for teacher in st.session_state.teachers.values()]
        selected_teacher_name = st.selectbox("选择教师", teacher_names)
        
        # 筛选该教师的课程
        teacher_courses = [course for course in st.session_state.courses if course['teacher_name'] == selected_teacher_name]
        
        st.subheader(f"{selected_teacher_name} 的课表")
        
        if not teacher_courses:
            st.info(f"{selected_teacher_name} 暂无排课")
        else:
            # 获取所有时间段
            time_slots = sorted(list(set(course['start_time'] for course in teacher_courses)))
            
            # 创建星期列表
            weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
            
            # 创建课表数据结构
            schedule_data = {}
            for time in time_slots:
                schedule_data[time] = {}
                for day in weekdays:
                    schedule_data[time][day] = ""
            
            # 填充课程数据
            for course in teacher_courses:
                time_slot = course['start_time']
                day = course['day']
                # 如果该时间段已有课程，添加新行
                if schedule_data[time_slot][day]:
                    schedule_data[time_slot][day] += f"\n{course['subject']}（{course['classroom']}）"
                else:
                    schedule_data[time_slot][day] = f"{course['subject']}（{course['classroom']}）"
            
            # 转换为DataFrame并显示
            df = pd.DataFrame(schedule_data).transpose()
            # 调整列顺序为周一到周日
            df = df[weekdays]
            
            # 自定义CSS以优化表格显示
            st.markdown("""
            <style>
            .dataframe th {
                background-color: #f0f0f0;
                text-align: center;
            }
            .dataframe td {
                white-space: pre-line;
                text-align: center;
                vertical-align: middle;
            }
            </style>
            """, unsafe_allow_html=True)
            
            st.dataframe(df, use_container_width=True, hide_index=False)

# 整体课表页面
elif page == "整体课表":
    st.header("整体课表")
    
    if not st.session_state.courses:
        st.info("暂无课程数据")
    else:
        # 添加搜索和筛选功能
        st.subheader("筛选条件")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            # 时间筛选
            time_options = sorted(list(set(course['start_time'] for course in st.session_state.courses)))
            time_options.insert(0, "全部时间")
            selected_time = st.selectbox("选择时间", time_options)
        
        with col2:
            # 教师筛选
            teacher_options = [teacher['name'] for teacher in st.session_state.teachers.values()]
            teacher_options.insert(0, "全部教师")
            selected_teacher = st.selectbox("选择教师", teacher_options)
        
        with col3:
            # 星期筛选
            weekday_options = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
            weekday_options.insert(0, "全部星期")
            selected_weekday = st.selectbox("选择星期", weekday_options)
        
        # 应用筛选
        filtered_courses = st.session_state.courses.copy()
        
        if selected_time != "全部时间":
            filtered_courses = [course for course in filtered_courses if course['start_time'] == selected_time]
        
        if selected_teacher != "全部教师":
            filtered_courses = [course for course in filtered_courses if course['teacher_name'] == selected_teacher]
        
        if selected_weekday != "全部星期":
            filtered_courses = [course for course in filtered_courses if course['day'] == selected_weekday]
        
        if not filtered_courses:
            st.info("没有符合条件的课程")
        else:
            # 获取所有时间段
            time_slots = sorted(list(set(course['start_time'] for course in filtered_courses)))
            
            # 创建星期列表
            weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
            if selected_weekday != "全部星期":
                weekdays = [selected_weekday]
            
            # 创建课表数据结构
            schedule_data = {}
            for time in time_slots:
                schedule_data[time] = {}
                for day in weekdays:
                    schedule_data[time][day] = ""
            
            # 填充课程数据
            for course in filtered_courses:
                time_slot = course['start_time']
                day = course['day']
                # 课程信息包含教师姓名
                course_info = f"{course['subject']}\n{course['teacher_name']}\n{course['classroom']}"
                # 如果该时间段已有课程，添加新行
                if schedule_data[time_slot][day]:
                    schedule_data[time_slot][day] += f"\n\n{course_info}"
                else:
                    schedule_data[time_slot][day] = course_info
            
            # 转换为DataFrame并显示
            df = pd.DataFrame(schedule_data).transpose()
            # 调整列顺序
            df = df[weekdays]
            
            # 自定义CSS以优化表格显示
            st.markdown("""
            <style>
            .dataframe th {
                background-color: #f0f0f0;
                text-align: center;
            }
            .dataframe td {
                white-space: pre-line;
                text-align: center;
                vertical-align: middle;
                min-height: 80px;
            }
            </style>
            """, unsafe_allow_html=True)
            
            st.dataframe(df, use_container_width=True, hide_index=False)
            
            # 显示筛选结果统计
            st.markdown(f"**共找到 {len(filtered_courses)} 门符合条件的课程**")

# 教师档案页面
elif page == "教师档案":
    st.header("教师档案")
    
    if not st.session_state.teachers:
        st.error("暂无教师数据")
    else:
        # 计算每个教师的课时
        calculate_teacher_hours()
        
        # 转换并排序教师数据
        teachers_data = []
        for teacher in st.session_state.teachers.values():
            teachers_data.append({
                "教师姓名": teacher["name"],
                "教授科目": teacher["subject"],
                "总课时": teacher["total_hours"]
            })
        
        # 按总课时排序
        teachers_data.sort(key=lambda x: x["总课时"], reverse=True)
        
        st.dataframe(teachers_data)
        
        # 显示教师详情
        st.subheader("教师详情")
        teacher_names = [teacher['name'] for teacher in st.session_state.teachers.values()]
        selected_teacher_name = st.selectbox("选择教师查看详情", teacher_names)
        
        for teacher_id, teacher in st.session_state.teachers.items():
            if teacher['name'] == selected_teacher_name:
                st.markdown(f"**教师姓名**：{teacher['name']}")
                st.markdown(f"**教授科目**：{teacher['subject']}")
                st.markdown(f"**总课时**：{teacher['total_hours']} 小时")
                
                # 显示该教师的课程
                teacher_courses = [course for course in st.session_state.courses if course['teacher_id'] == teacher_id]
                if teacher_courses:
                    st.markdown("**课程安排**：")
                    # 按星期和时间排序
                    weekdays_order = {"周一": 0, "周二": 1, "周三": 2, "周四": 3, "周五": 4, "周六": 5, "周日": 6}
                    teacher_courses.sort(key=lambda x: (weekdays_order[x['day']], x['start_time']))
                    
                    # 转换课程数据格式
                    formatted_courses = []
                    for course in teacher_courses:
                        formatted_courses.append({
                            "星期": course["day"],
                            "开始时间": course["start_time"],
                            "结束时间": course["end_time"],
                            "科目": course["subject"],
                            "教室": course["classroom"]
                        })
                    
                    st.dataframe(formatted_courses)
                else:
                    st.info("暂无课程安排")
                break

# 自动保存数据
save_data()
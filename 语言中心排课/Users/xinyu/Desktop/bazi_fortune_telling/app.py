import streamlit as st
import pandas as pd
import requests
import json
from datetime import datetime
import time

# 设置页面配置
st.set_page_config(
    page_title="八字运势分析",
    page_icon="🪐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 全局配置
BAOBAO_API_URL = "https://api.doubao.com/v1/chat/completions"  # 豆包API地址（示例）

# 初始化session_state
if 'birth_info' not in st.session_state:
    st.session_state.birth_info = {}
if 'bazi_chart' not in st.session_state:
    st.session_state.bazi_chart = ""
if 'fortune_analysis' not in st.session_state:
    st.session_state.fortune_analysis = {}
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'input_type' not in st.session_state:
    st.session_state.input_type = "阳历"

# 应用标题
st.title("🔮 八字运势分析系统")

# 侧边栏介绍
with st.sidebar:
    st.header("关于系统")
    st.markdown("这是一个基于人工智能的八字运势分析系统，通过输入您的出生日期和时间，为您提供精准的运势分析。")
    
    st.header("使用说明")
    st.markdown("1. 选择阳历或阴历输入您的出生信息")
    st.markdown("2. 填写完整的出生年、月、日、时")
    st.markdown("3. 点击'开始排盘'获取您的八字命盘")
    st.markdown("4. 查看运势分析结果")
    st.markdown("5. 使用聊天框进行进一步咨询")

# 主页面内容
col1, col2 = st.columns([1, 2])

with col1:
    # 出生信息输入表单
    st.header("📅 出生信息")
    
    # 选择输入类型（阳历或阴历）
    input_type = st.radio(
        "选择日期类型",
        ["阳历", "阴历"],
        index=0 if st.session_state.input_type == "阳历" else 1,
        on_change=lambda: setattr(st.session_state, 'input_type', input_type)
    )
    st.session_state.input_type = input_type
    
    with st.form("birth_info_form"):
        # 年份选择器
        year = st.selectbox("年份", list(range(1920, 2025)), index=50)
        
        # 月份选择器
        if input_type == "阳历":
            month = st.selectbox("月份", list(range(1, 13)), index=0)
            # 根据月份动态生成日期选择器
            days_in_month = 31
            if month in [4, 6, 9, 11]:
                days_in_month = 30
            elif month == 2:
                days_in_month = 29 if (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0) else 28
            day = st.selectbox("日期", list(range(1, days_in_month + 1)), index=0)
        else:
            # 阴历月份
            month = st.selectbox("月份", list(range(1, 13)), index=0)
            # 简单处理，实际应用中需要根据阴阳历转换
            day = st.selectbox("日期", list(range(1, 30 + 1)), index=0)
        
        # 时辰选择器
        hour_options = [f"{i}时" for i in range(24)]
        hour = st.selectbox("时辰", hour_options, index=0)
        
        # 性别选择
        gender = st.radio("性别", ["男", "女"], index=0)
        
        # 提交按钮
        submit_button = st.form_submit_button("开始排盘")
        
        if submit_button:
            # 保存出生信息
            st.session_state.birth_info = {
                "year": year,
                "month": month,
                "day": day,
                "hour": hour,
                "gender": gender,
                "type": input_type
            }
            
            # 显示加载状态
            with st.spinner("正在为您排盘，请稍候..."):
                # 这里将调用豆包API进行排盘
                # 实际应用中需要实现与豆包API的交互
                # 由于是示例，这里使用模拟数据
                time.sleep(2)  # 模拟API请求延迟
                
                # 模拟排盘结果
                st.session_state.bazi_chart = f"{year}年{month}月{day}日{hour}生人八字排盘结果：\n\n"\
                                            f"年柱：{year%10} {year%12}\n"\
                                            f"月柱：{month*2} {month+6}\n"\
                                            f"日柱：{day+10} {day%12}\n"\
                                            f"时柱：{int(hour[:-1])+5} {int(hour[:-1])%12}"
                
                # 模拟运势分析结果
                st.session_state.fortune_analysis = {
                    "财运": 4,
                    "事业": 3.5,
                    "爱情": 4.5,
                    "健康": 3,
                    "整体评价": "您的八字格局不错，中年运势较好，适合稳扎稳打发展事业。"
                }
                
                st.success("排盘完成！")

# 显示排盘结果和运势分析
with col2:
    if st.session_state.bazi_chart:
        st.header("📊 八字命盘")
        st.code(st.session_state.bazi_chart, language="text")
        
        st.header("🌟 运势分析")
        
        # 创建评分卡片
        metrics_col1, metrics_col2, metrics_col3, metrics_col4 = st.columns(4)
        
        with metrics_col1:
            st.metric("财运", f"{'⭐' * int(st.session_state.fortune_analysis['财运'])}
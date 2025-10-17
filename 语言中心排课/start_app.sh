#!/bin/bash

# 检查是否已安装streamlit
if ! python3 -c "import streamlit" &> /dev/null; then
    echo "正在安装依赖包..."
    # 使用国内源加速安装并尝试使用预编译的numpy包
    pip3 install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
fi

# 启动应用
echo "正在启动排课系统..."
streamlit run app.py

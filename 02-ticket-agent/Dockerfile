FROM python:3.12-slim

WORKDIR /app

# 国内构建用清华源，避免超时
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

COPY . .

EXPOSE 8501

# headless 必须开：容器里没有浏览器，否则会卡在首次运行的引导页
# API Key 通过 docker run -e DEEPSEEK_API_KEY=xxx 传入，不打进镜像
CMD ["streamlit", "run", "app.py", "--server.headless=true", "--server.address=0.0.0.0", "--server.port=8501"]

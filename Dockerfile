# 使用官方的 Python 3.11.5 镜像作为基础镜像
FROM python:3.11.5-slim

ARG tmp_api_version=default_value
ENV API_VERSION=$tmp_api_version

# 设置工作目录
WORKDIR /app

# 复制项目的依赖文件
COPY requirements.txt .

# 安装项目依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制所有 .py 文件到工作目录
COPY *.py .

# 暴露应用运行的端口
EXPOSE 8080

# 使用 uvicorn 启动 FastAPI 应用
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
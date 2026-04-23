FROM python:3.11-slim
WORKDIR /app
RUN pip install requests pandas numpy psutil
COPY lei_core.py .
CMD ["python", "lei_core.py"]

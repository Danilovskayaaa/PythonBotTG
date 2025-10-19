FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY bot.py .
ENV TELEGRAM_TOKEN="8347625063:AAG6eIMRN9sQqm1ZQCCopJXChOX0bpDgfbA"
ENV DB_HOST=host.docker.internal
ENV DB_PORT=5432
ENV DB_NAME=Samoletik
ENV DB_USER=postgres
ENV DB_PASSWORD=postgres
CMD ["python", "bot.py"]




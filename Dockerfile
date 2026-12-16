FROM python:3.15-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 LAB_DB=/lab/evidence/incident.db
WORKDIR /lab
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app app
COPY scripts scripts
COPY sql sql
RUN python -m scripts.generate && python -m scripts.investigate && chmod -R a+rX /lab
USER 10001:10001
EXPOSE 8080
CMD ["waitress-serve","--listen=0.0.0.0:8080","--call","app.web:create_app"]

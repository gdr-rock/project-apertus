FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
# Submission replay uses only the standard library; no package installation.
COPY src/submission_reproduce.py /app/src/submission_reproduce.py
COPY data/submission/canonical_cases.json /app/data/submission/canonical_cases.json
ENTRYPOINT ["python", "-B", "/app/src/submission_reproduce.py"]
CMD ["--live", "--output", "/output"]

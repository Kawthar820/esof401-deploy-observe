# Small Python base image
FROM python:3.12-slim
# Do not write .pyc files and flush logs immediately
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv
# Install dependencies first so Docker can cache this layer
COPY app/requirements.txt app/requirements.txt
RUN pip install --no-cache-dir -r app/requirements.txt
# Copy the application code
COPY app/ app/
EXPOSE 5000
# Run with a production server (gunicorn), not the Flask dev server
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "app.main:app"]

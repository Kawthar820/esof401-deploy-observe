"""Notes service - ESOF401 final project (small app with health, JSON logs, metrics)."""
import json
import logging
import os
import random
import time
import uuid

from flask import Flask, Response, g, jsonify, request
from prometheus_client import (CONTENT_TYPE_LATEST, Counter, Histogram,
                               generate_latest)

STUDENT = os.getenv("STUDENT_NAME", "YOUR_NAME")
STUDENT_ID = os.getenv("STUDENT_ID", "YOUR_ID")
LOG_FILE = os.getenv("LOG_FILE", "")  # e.g. /var/log/app/app.log (read by Promtail)


class JsonFormatter(logging.Formatter):
    """Format each log record as one JSON line (structured logging)."""

    def format(self, record):
        data = {
            "time": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "message": record.getMessage(),
            "student_id": STUDENT_ID,
        }
        data.update(getattr(record, "extra_fields", {}))
        return json.dumps(data)


def setup_logger():
    logger = logging.getLogger("notes")
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    handlers = [logging.StreamHandler()]
    if LOG_FILE:
        os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
        handlers.append(logging.FileHandler(LOG_FILE))
    for h in handlers:
        h.setFormatter(JsonFormatter())
        logger.addHandler(h)
    return logger


log = setup_logger()

REQUESTS = Counter("http_requests_total", "Total HTTP requests",
                   ["method", "endpoint", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Request latency in seconds",
                    ["endpoint"])

app = Flask(__name__)
NOTES = {}


@app.before_request
def start_timer():
    g.start = time.time()


@app.after_request
def record_metrics(resp):
    endpoint = request.url_rule.rule if request.url_rule else "unknown"
    if endpoint != "/metrics":
        REQUESTS.labels(request.method, endpoint, resp.status_code).inc()
        LATENCY.labels(endpoint).observe(time.time() - g.start)
    return resp


@app.get("/health")
def health():
    return jsonify(status="ok", student_id=STUDENT_ID, notes=len(NOTES))


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


@app.get("/notes")
def list_notes():
    log.info("listing notes", extra={"extra_fields": {"count": len(NOTES)}})
    return jsonify(list(NOTES.values()))


@app.post("/notes")
def create_note():
    body = request.get_json(silent=True) or {}
    text = body.get("text", "").strip()
    if not text:
        log.warning("rejected empty note")
        return jsonify(error="text is required"), 400
    note_id = str(uuid.uuid4())[:8]
    NOTES[note_id] = {"id": note_id, "text": text}
    log.info("note created", extra={"extra_fields": {"note_id": note_id}})
    return jsonify(NOTES[note_id]), 201


@app.get("/notes/<note_id>")
def get_note(note_id):
    note = NOTES.get(note_id)
    if note is None:
        log.error("note not found", extra={"extra_fields": {"note_id": note_id}})
        return jsonify(error="not found"), 404
    return jsonify(note)


@app.get("/slow")
def slow():
    delay = random.uniform(0.5, 2.0)
    time.sleep(delay)
    log.warning("slow request", extra={"extra_fields": {"delay_s": round(delay, 2)}})
    return jsonify(status="done", delay=round(delay, 2))


if __name__ == "__main__":
    log.info("starting notes service", extra={"extra_fields": {"student": STUDENT}})
    app.run(host="0.0.0.0", port=5000)

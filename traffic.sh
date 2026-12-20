#!/usr/bin/env bash
# Generate normal traffic + errors + slow requests
BASE=${1:-http://localhost:5000}
for i in $(seq 1 30); do
  curl -s -X POST "$BASE/notes" -H "Content-Type: application/json" -d "{\"text\":\"note $i\"}" >/dev/null
  curl -s "$BASE/notes" >/dev/null
  curl -s "$BASE/health" >/dev/null
done
for i in $(seq 1 15); do
  curl -s "$BASE/notes/does-not-exist" >/dev/null                                  # 404 + ERROR log
  curl -s -X POST "$BASE/notes" -H "Content-Type: application/json" -d '{}' >/dev/null  # 400 + WARNING log
done
for i in $(seq 1 5); do curl -s "$BASE/slow" >/dev/null; done                      # slow requests
echo "Traffic done"

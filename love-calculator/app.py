import hashlib
import os

import redis
from flask import Flask, render_template_string, request

app = Flask(__name__)

# The hostname "redis" is the name of the Redis service in compose.yaml.
# Docker's built-in DNS turns that name into the Redis container's IP.
REDIS_HOST = os.getenv("REDIS_HOST", "redis")
db = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)

PAGE = """
<!DOCTYPE html>
<html>
<head>
  <title>Love Calculator</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 480px; margin: 40px auto; padding: 0 16px; }
    input, button { padding: 8px; margin: 4px 0; width: 100%; box-sizing: border-box; }
    .result { font-size: 1.4em; margin: 16px 0; }
  </style>
</head>
<body>
  <h1>Love Calculator</h1>
  <form method="post">
    <input name="name1" placeholder="First name" required>
    <input name="name2" placeholder="Second name" required>
    <button type="submit">Calculate</button>
  </form>
  {% if result %}
    <p class="result">{{ result.a }} + {{ result.b }} = <strong>{{ result.score }}%</strong></p>
  {% endif %}
  <h3>Last 10 calculations (stored in Redis)</h3>
  <ul>
    {% for item in history %}<li>{{ item }}</li>{% else %}<li>None yet</li>{% endfor %}
  </ul>
</body>
</html>
"""


def love_score(a, b):
    """Return a repeatable score from 0 to 100 for two names (order does not matter)."""
    names = sorted([a.strip().lower(), b.strip().lower()])
    digest = hashlib.sha256("".join(names).encode()).hexdigest()
    return int(digest, 16) % 101


@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    if request.method == "POST":
        a = request.form.get("name1", "").strip()
        b = request.form.get("name2", "").strip()
        if a and b:
            score = love_score(a, b)
            result = {"a": a, "b": b, "score": score}
            db.lpush("history", f"{a} + {b} = {score}%")
            db.ltrim("history", 0, 9)  # keep only the latest 10
    history = db.lrange("history", 0, 9)
    return render_template_string(PAGE, result=result, history=history)


@app.route("/health")
def health():
    return {"status": "ok", "redis": db.ping()}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)

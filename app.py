from flask import Flask, request, jsonify
import jwt
import datetime
from functools import wraps
import requests

app = Flask(__name__)

SECRET_KEY = "mysecretkey"

# mock database
tasks = []
users = {
    "student": "1234"
}

# =========================
# JWT Decorator
# =========================
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None

        if 'Authorization' in request.headers:
            bearer = request.headers['Authorization']
            token = bearer.replace("Bearer ", "")

        if not token:
            return jsonify({
                "error": {
                    "code": 401,
                    "message": "Token is missing"
                }
            }), 401

        try:
            jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        except:
            return jsonify({
                "error": {
                    "code": 401,
                    "message": "Token is invalid"
                }
            }), 401

        return f(*args, **kwargs)

    return decorated


# =========================
# 1. LOGIN
# =========================
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    if not data or not data.get("username") or not data.get("password"):
        return jsonify({
            "error": {
                "code": 400,
                "message": "Username and password required"
            }
        }), 400

    username = data["username"]
    password = data["password"]

    if users.get(username) == password:
        token = jwt.encode({
            "user": username,
            "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)
        }, SECRET_KEY, algorithm="HS256")

        return jsonify({"token": token})

    return jsonify({
        "error": {
            "code": 401,
            "message": "Invalid credentials"
        }
    }), 401


# =========================
# 2. GET TASKS
# =========================
@app.route('/tasks', methods=['GET'])
@token_required
def get_tasks():
    return jsonify({"tasks": tasks})


# =========================
# 3. CREATE TASK
# =========================
@app.route('/tasks', methods=['POST'])
@token_required
def create_task():
    data = request.get_json()

    if not data or not data.get("title"):
        return jsonify({
            "error": {
                "code": 400,
                "message": "Title is required"
            }
        }), 400

    new_task = {
        "id": len(tasks) + 1,
        "title": data["title"],
        "status": data.get("status", "pending")
    }

    tasks.append(new_task)

    return jsonify({"message": "Task created"})


# =========================
# 4. EXTERNAL API
# =========================
@app.route('/external-tasks', methods=['GET'])
@token_required
def external_tasks():
    try:
        # เปลี่ยน URL นี้เป็นของเพื่อนจริง
        response = requests.get("https://jsonplaceholder.typicode.com/todos")

        if response.status_code != 200:
            raise Exception("External API error")

        external_data = response.json()[:5]

        return jsonify({
            "my_tasks": tasks,
            "external_tasks": external_data
        })

    except:
        return jsonify({
            "error": {
                "code": 500,
                "message": "Failed to fetch external API"
            }
        }), 500

@app.route('/')
def home():
    return {
        "message": "Task API is running",
        "endpoints": [
            "/login",
            "/tasks",
            "/external-tasks"
        ]
    }

# =========================
# RUN
# =========================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
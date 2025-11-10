# File: app.py
from flask import Flask, request, render_template, jsonify, send_from_directory
from flask_socketio import SocketIO, emit
import os
import sys
import io
import threading
import time
from contextlib import redirect_stdout, redirect_stderr
from werkzeug.utils import secure_filename
from main import run_model # Import our new function

# Create folders for uploads and results
# 'static' is a special folder name in Flask for files the web can see
os.makedirs("uploads", exist_ok=True)
os.makedirs("static", exist_ok=True)

# Global variable to store logs for the current session
current_logs = []
log_lock = threading.Lock()

app = Flask(__name__)
app.config["UPLOADS_FOLDER"] = "uploads"
app.config["STATIC_FOLDER"] = "static"
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Initialize SocketIO
socketio = SocketIO(app, cors_allowed_origins="*")

# Global variable to store logs for the current session
current_logs = []
log_lock = threading.Lock()
active_sessions = set()  # Track active WebSocket sessions

# --- Page Routes ---

@app.route("/")
def home():
    """Serves the landing page (index.html)"""
    return render_template("index.html")

@app.route("/app")
def application_page():
    """Serves the main application page"""
    return render_template("app_page.html")

# --- API Route ---

@app.route("/process", methods=["POST"])
def process_image():
    """
    API endpoint to process the image and task.
    Takes an 'image' file and 'task' text from a form.
    Returns JSON with the path to the result image.
    """
    try:
        # Clear previous logs and notify clients
        with log_lock:
            current_logs.clear()
        socketio.emit('logs_cleared', namespace='/logs')
            
        # Redirect stdout to capture logs
        log_capture = LogCapture()
        
        # 1. Get data from the request
        if 'image' not in request.files:
            return jsonify({"error": "No image file provided"}), 400
        
        file = request.files['image']
        task = request.form['task']

        if file.filename == '' or not task:
            return jsonify({"error": "Missing image or task"}), 400

        # 2. Save the uploaded image securely
        filename = secure_filename(file.filename)
        upload_path = os.path.join(app.config["UPLOADS_FOLDER"], filename)
        file.save(upload_path)

        # 3. Run your model logic with log capture
        with redirect_stdout(log_capture), redirect_stderr(log_capture):
            result_image_path = run_model(upload_path, task)

        if result_image_path:
            # 4. Signal processing complete
            socketio.emit('processing_complete', {'success': True}, namespace='/logs')
            return jsonify({"result_path": result_image_path})
        else:
            socketio.emit('processing_complete', {'success': False}, namespace='/logs')
            return jsonify({"error": "Model processing failed"}), 500

    except Exception as e:
        socketio.emit('processing_complete', {'success': False, 'error': str(e)}, namespace='/logs')
        return jsonify({"error": str(e)}), 500

# --- Route to serve result images ---
# This is needed so the <img> tag in HTML can find the result.
@app.route('/static/<filename>')
def send_static_file(filename):
    return send_from_directory(app.config["STATIC_FOLDER"], filename)

class LogCapture:
    """Custom stdout/stderr capture that stores logs in memory and broadcasts via WebSocket"""
    def __init__(self):
        self.logs = []
        
    def write(self, text):
        if text.strip():  # Only capture non-empty lines
            log_message = text.strip()
            with log_lock:
                current_logs.append({
                    'message': log_message,
                    'timestamp': time.time()
                })
                # Keep only last 100 logs to prevent memory issues
                if len(current_logs) > 100:
                    current_logs.pop(0)
            
            # Broadcast new log to all connected clients
            if active_sessions:
                socketio.emit('new_log', {'message': log_message}, namespace='/logs')
                
        # Also write to original stdout for server logs
        sys.__stdout__.write(text)
        
    def flush(self):
        sys.__stdout__.flush()

# WebSocket event handlers
@socketio.on('connect', namespace='/logs')
def handle_connect():
    """Handle client connection to log namespace"""
    active_sessions.add(request.sid)
    print(f"Client {request.sid} connected to logs")
    
    # Send existing logs to the newly connected client
    with log_lock:
        logs_copy = current_logs.copy()
    
    if logs_copy:
        emit('all_logs', {'logs': [log['message'] for log in logs_copy]})

@socketio.on('disconnect', namespace='/logs')
def handle_disconnect():
    """Handle client disconnection from log namespace"""
    active_sessions.discard(request.sid)
    print(f"Client {request.sid} disconnected from logs")

@socketio.on('clear_logs', namespace='/logs')
def handle_clear_logs():
    """Handle request to clear logs"""
    with log_lock:
        current_logs.clear()
    socketio.emit('logs_cleared', namespace='/logs')


if __name__ == "__main__":
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
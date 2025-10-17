from flask import Flask, jsonify, render_template_string
import pyperclip
import threading
import time

app = Flask(__name__)

# Global variable to store clipboard content
current_clipboard_content = ""
last_updated = time.time()

def monitor_clipboard():
    """Monitor clipboard changes in a separate thread"""
    global current_clipboard_content, last_updated
    
    # Initialize with current clipboard content
    current_clipboard_content = pyperclip.paste()
    
    while True:
        try:
            new_content = pyperclip.paste()
            if new_content != current_clipboard_content:
                current_clipboard_content = new_content
                last_updated = time.time()
                print(f"Clipboard updated: {new_content[:50]}..." if len(new_content) > 50 else f"Clipboard updated: {new_content}")
        except Exception as e:
            print(f"Error reading clipboard: {e}")
        
        time.sleep(1)  # Check every second

# Start clipboard monitoring in a separate thread
clipboard_thread = threading.Thread(target=monitor_clipboard, daemon=True)
clipboard_thread.start()

# HTML template for the web interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PC Clipboard Viewer</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            text-align: center;
        }
        .clipboard-content {
            width: 100%;
            min-height: 200px;
            padding: 15px;
            border: 1px solid #ddd;
            border-radius: 5px;
            background-color: #fafafa;
            word-wrap: break-word;
            white-space: pre-wrap;
            font-family: monospace;
            font-size: 16px;
            margin: 20px 0;
        }
        .refresh-btn {
            background-color: #4CAF50;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
        }
        .refresh-btn:hover {
            background-color: #45a049;
        }
        .last-updated {
            color: #666;
            font-style: italic;
            margin-top: 10px;
        }
        .instructions {
            background-color: #e7f3ff;
            padding: 15px;
            border-left: 4px solid #2196F3;
            margin: 20px 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>PC Clipboard Viewer</h1>
        
        <div class="instructions">
            <strong>Instructions:</strong>
            <p>1. Keep this server running to continuously sync clipboard content</p>
            <p>2. Access this page from any device on the same network</p>
            <p>3. The clipboard content updates automatically</p>
        </div>
        
        <div id="clipboard-content" class="clipboard-content">{{ clipboard_content }}</div>
        
        <button class="refresh-btn" onclick="refreshContent()">Refresh</button>
        
        <div id="last-updated" class="last-updated">Last updated: {{ last_updated }}</div>
    </div>

    <script>
        // Function to refresh clipboard content
        function refreshContent() {
            fetch('/clipboard')
                .then(response => response.json())
                .then(data => {
                    document.getElementById('clipboard-content').textContent = data.clipboard;
                    document.getElementById('last-updated').textContent = 'Last updated: ' + new Date().toLocaleString();
                })
                .catch(error => console.error('Error:', error));
        }
        
        // Auto-refresh every 5 seconds
        setInterval(function() {
            fetch('/clipboard')
                .then(response => response.json())
                .then(data => {
                    const contentElement = document.getElementById('clipboard-content');
                    if (contentElement.textContent !== data.clipboard) {
                        contentElement.textContent = data.clipboard;
                        document.getElementById('last-updated').textContent = 'Last updated: ' + new Date().toLocaleString();
                    }
                })
                .catch(error => console.error('Error:', error));
        }, 5000);
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    """Serve the main web interface"""
    global current_clipboard_content, last_updated
    formatted_time = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(last_updated))
    return render_template_string(HTML_TEMPLATE, 
                                 clipboard_content=current_clipboard_content, 
                                 last_updated=formatted_time)

@app.route("/clipboard", methods=["GET"])
def get_clipboard():
    """API endpoint to get current clipboard content"""
    global current_clipboard_content, last_updated
    return jsonify({
        "clipboard": current_clipboard_content,
        "timestamp": last_updated
    })

if __name__ == "__main__":
    print("Starting Clipboard Server...")
    print("Access the clipboard at: http://localhost:5000")
    print("To access from other devices, use your computer's IP address")
    app.run(host="0.0.0.0", port=5000, debug=False)
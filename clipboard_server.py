from flask import Flask, jsonify, render_template_string
import pyperclip
import threading
import time
from flask import Response

app = Flask(__name__)

# Global variable to store clipboard content
current_clipboard_content = ""
last_updated = time.time()
clients = []  # List to store SSE clients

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
                
                # Send updates to all connected SSE clients
                message = f"data: {current_clipboard_content}\\n\\n"
                for client in clients[:]: # Use slice copy to avoid modification during iteration
                    try:
                        client.append(message)
                    except:
                        clients.remove(client)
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
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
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
            border: 2px solid #ddd;
            border-radius: 5px;
            background-color: #fafafa;
            word-wrap: break-word;
            white-space: pre-wrap;
            font-family: monospace;
            font-size: 16px;
            margin: 20px 0;
            outline: none;
            resize: vertical;
        }
        .button-group {
            display: flex;
            gap: 10px;
            margin: 10px 0;
            flex-wrap: wrap;
        }
        .refresh-btn, .copy-btn, .select-btn {
            padding: 12px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            flex: 1;
            min-width: 120px;
        }
        .refresh-btn {
            background-color: #4CAF50;
            color: white;
        }
        .copy-btn {
            background-color: #2196F3;
            color: white;
        }
        .select-btn {
            background-color: #FF9800;
            color: white;
        }
        .refresh-btn:hover, .copy-btn:hover, .select-btn:hover {
            opacity: 0.9;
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
        .status-indicator {
            display: inline-block;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            margin-right: 8px;
        }
        .status-connected {
            background-color: #4CAF50;
        }
        .status-disconnected {
            background-color: #f44336;
        }
        .notification {
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 15px;
            background-color: #4CAF50;
            color: white;
            border-radius: 5px;
            display: none;
            z-index: 1000;
            box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        }
        .notification.show {
            display: block;
        }
        .notification.error {
            background-color: #f44336;
        }
        .notification.info {
            background-color: #2196F3;
        }
        .mobile-hint {
            display: none;
            background-color: #fff3cd;
            border: 1px solid #ffeaa7;
            padding: 10px;
            border-radius: 5px;
            margin: 10px 0;
            text-align: center;
        }
        @media (max-width: 768px) {
            .mobile-hint {
                display: block;
            }
            .button-group {
                flex-direction: column;
            }
            .refresh-btn, .copy-btn, .select-btn {
                min-width: auto;
            }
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
            <p>3. The clipboard content updates automatically when you copy on your PC</p>
        </div>
        
        <div class="status">
            <span id="status-indicator" class="status-indicator status-disconnected"></span>
            <span id="status-text">Disconnected</span>
        </div>
        
        <div id="clipboard-content" class="clipboard-content" contenteditable="false" readonly>{{ clipboard_content }}</div>
        
        <div class="mobile-hint">
            <strong>On mobile:</strong> Use the "Select Text" button, then copy from the context menu
        </div>
        
        <div class="button-group">
            <button class="refresh-btn" onclick="refreshContent()">Refresh</button>
            <button class="select-btn" onclick="selectText()">Select Text</button>
            <button class="copy-btn" onclick="copyToClipboard()">Copy to Device</button>
        </div>
        
        <div id="last-updated" class="last-updated">Last updated: {{ last_updated }}</div>
    </div>
    
    <div id="notification" class="notification"></div>

    <script>
        // Function to refresh clipboard content
        function refreshContent() {
            fetch('/clipboard')
                .then(response => response.json())
                .then(data => {
                    document.getElementById('clipboard-content').textContent = data.clipboard;
                    document.getElementById('last-updated').textContent = 'Last updated: ' + new Date().toLocaleString();
                })
                .catch(error => {
                    console.error('Error:', error);
                    showNotification('Error refreshing clipboard', 'error');
                });
        }
        
        // Function to select all text in the content area
        function selectText() {
            const contentElement = document.getElementById('clipboard-content');
            if (document.createRange) {
                const range = document.createRange();
                range.selectNode(contentElement);
                
                window.getSelection().removeAllRanges();
                window.getSelection().addRange(range);
                
                showNotification('Text selected. Now copy using your device\\'s method.');
            } else {
                // Fallback for older browsers
                contentElement.focus();
                contentElement.select && contentElement.select();
                showNotification('Text selected. Now copy using your device\\'s method.');
            }
        }
        
        // Function to copy content to device clipboard with maximum compatibility
        function copyToClipboard() {
            const contentElement = document.getElementById('clipboard-content');
            const content = contentElement.textContent;
            
            // Try the modern Clipboard API first
            if (navigator.clipboard && window.isSecureContext) {
                navigator.clipboard.writeText(content)
                    .then(() => {
                        showNotification('Copied to device clipboard!');
                    })
                    .catch(err => {
                        console.error('Failed to copy: ', err);
                        // If modern API fails, fallback to select text method
                        fallbackCopyToClipboard();
                    });
            } else {
                // Fallback to selection method which works better on mobile
                fallbackCopyToClipboard();
            }
        }
        
        // Fallback method that selects the text and prompts user to copy
        function fallbackCopyToClipboard() {
            selectText();
            
            // Show a message to guide the user
            const isMobile = /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent);
            
            if (isMobile) {
                showNotification('Text selected! Press and hold to copy on mobile.', 'info');
            } else {
                showNotification('Text selected! Press Ctrl+C to copy.', 'info');
            }
        }
        
        // Show notification
        function showNotification(message, type = 'success') {
            const notification = document.getElementById('notification');
            notification.textContent = message;
            notification.className = 'notification show ' + type;
            
            setTimeout(() => {
                notification.className = 'notification';
            }, 4000);
        }
        
        // Establish SSE connection for real-time updates
        const eventSource = new EventSource('/events');
        
        eventSource.onopen = function() {
            document.getElementById('status-indicator').className = 'status-indicator status-connected';
            document.getElementById('status-text').textContent = 'Connected';
        };
        
        eventSource.onerror = function() {
            document.getElementById('status-indicator').className = 'status-indicator status-disconnected';
            document.getElementById('status-text').textContent = 'Disconnected';
        };
        
        eventSource.onmessage = function(event) {
            const contentElement = document.getElementById('clipboard-content');
            const newContent = event.data;
            
            if (contentElement.textContent !== newContent) {
                contentElement.textContent = newContent;
                document.getElementById('last-updated').textContent = 'Last updated: ' + new Date().toLocaleString();
            }
        };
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

@app.route('/events')
def events():
    """Server-Sent Events endpoint for real-time updates"""
    def event_stream():
        client_messages = []
        clients.append(client_messages)
        try:
            while True:
                if client_messages:
                    message = client_messages.pop(0)
                    yield message
                else:
                    time.sleep(0.1)  # Small delay to prevent busy waiting
        except GeneratorExit:
            clients.remove(client_messages)

    return Response(event_stream(), mimetype="text/plain")

if __name__ == "__main__":
    print("Starting Clipboard Server...")
    print("Access the clipboard at: http://localhost:5000")
    print("To access from other devices, use your computer's IP address")
    app.run(host="0.0.0.0", port=5000, debug=False)
# run.py
import os
import threading
import webbrowser
import time
from app import app   # <-- this imports your Flask app

# -------------------------------------------------
# 1. Silence TF/oneDNN warnings
# -------------------------------------------------
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"      # <-- turns off the float-round-off messages
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"      # 0=all, 1=filter INFO, 2=filter WARNING, 3=only ERROR

# -------------------------------------------------
# 2. Auto-open browser *after* server is up
# -------------------------------------------------
def open_browser():
    time.sleep(2)                     # give Flask a moment to bind
    webbrowser.open("http://127.0.0.1:5000")

if __name__ == "__main__":
    threading.Thread(target=open_browser, daemon=True).start()
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)
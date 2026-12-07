from pathlib import Path
import os

from flask import Flask, abort, send_from_directory

SITE_DIR = Path(__file__).resolve().parent
app = Flask(__name__)
PUBLIC_FILES = {"index.html", "contract.html", "contract.pdf"}


@app.get("/")
def index():
    return send_from_directory(SITE_DIR, "index.html")


@app.get("/<path:filename>")
def site_file(filename: str):
    # Only public site files: never expose app.py, requirements.txt, etc.
    clean = os.path.normpath(filename).replace(os.sep, "/")  # resolves "images/../app.py"
    if clean not in PUBLIC_FILES and not clean.startswith("images/"):
        abort(404)
    filename = clean
    return send_from_directory(SITE_DIR, filename)  # blocks path traversal itself


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))

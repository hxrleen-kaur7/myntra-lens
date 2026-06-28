"""
app.py
------
Flask backend for the LOOKDESK project.

Routes:
    GET  /              → serves the frontend (index.html)
    POST /api/upload    → receives an image, runs BLIP + parser,
                          returns structured tags as JSON
    GET  /api/trends    → returns tag frequency counts for the charts

Run with:
    python app.py

Then open http://localhost:5000 in your browser.
"""

import os
import uuid
from flask import Flask, request, jsonify, send_from_directory
from PIL import Image
from transformers import BlipProcessor, BlipForConditionalGeneration
from parser import parse_caption

# ---------------------------------------------------------------
# APP SETUP
# ---------------------------------------------------------------

app = Flask(__name__, static_folder=".")

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}

# In-memory store for trend data (replaced by MySQL later)
# Each entry looks like: {"color": "blue", "category": "dress", "fit": "fitted"}
tag_history = []

# ---------------------------------------------------------------
# LOAD BLIP ONCE at startup (not on every request — too slow)
# ---------------------------------------------------------------

print("Loading BLIP model... (this takes ~10 seconds)")
processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")
print("BLIP ready.")

# ---------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def caption_image(image_path):
    """Run BLIP on a saved image file and return the caption string."""
    image = Image.open(image_path).convert("RGB")
    inputs = processor(image, return_tensors="pt")
    output = model.generate(**inputs, max_new_tokens=50)
    caption = processor.decode(output[0], skip_special_tokens=True)
    return caption


def compute_trends():
    """Count color and category frequencies across all uploaded images."""
    color_counts = {}
    category_counts = {}

    for entry in tag_history:
        color = entry.get("color")
        category = entry.get("category")
        if color:
            color_counts[color] = color_counts.get(color, 0) + 1
        if category:
            category_counts[category] = category_counts.get(category, 0) + 1

    return {
        "colors": color_counts,
        "categories": category_counts,
        "total_uploads": len(tag_history),
    }

# ---------------------------------------------------------------
# ROUTES
# ---------------------------------------------------------------

@app.route("/")
def index():
    """Serve the frontend."""
    return send_from_directory(".", "index.html")


@app.route("/api/upload", methods=["POST"])
def upload():
    """
    Receive an image, run BLIP + parser, return tags as JSON.

    Expected request: multipart/form-data with field name "image"

    Returns JSON like:
    {
        "color": "blue",
        "category": "dress",
        "fit": "fitted",
        "raw_caption": "a woman wearing a blue floral dress"
    }
    """
    # --- validate the request ---
    if "image" not in request.files:
        return jsonify({"error": "No image field in request"}), 400

    file = request.files["image"]

    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Only JPG and PNG files are supported"}), 400

    # --- save to disk with a unique name so files don't overwrite each other ---
    ext = file.filename.rsplit(".", 1)[1].lower()
    unique_filename = f"{uuid.uuid4().hex}.{ext}"
    save_path = os.path.join(UPLOAD_FOLDER, unique_filename)
    file.save(save_path)

    # --- run BLIP ---
    try:
        caption = caption_image(save_path)
    except Exception as e:
        return jsonify({"error": f"BLIP failed: {str(e)}"}), 500

    # --- parse caption into structured tags ---
    tags = parse_caption(caption)

    # --- store in memory for trend tracking ---
    tag_history.append(tags)

    return jsonify(tags)


@app.route("/api/trends", methods=["GET"])
def trends():
    """Return aggregated trend data for the charts."""
    return jsonify(compute_trends())


# ---------------------------------------------------------------
# RUN
# ---------------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True, port=5000)

@app.route('/chart.min.js')
def serve_chartjs():
    return send_from_directory('.', 'chart.min.js')

@app.route('/api/reset', methods=['POST'])
def reset():
    global tag_history
    tag_history = []
    return jsonify({"status": "cleared"})
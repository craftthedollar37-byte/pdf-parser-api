import io
import os
import requests
import pdfplumber
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "ok", "message": "PDF parser running"}), 200

@app.route("/parse", methods=["POST"])
def parse_pdf():
    data = request.get_json(silent=True) or {}
    file_url = data.get("file_url", "").strip()

    if not file_url:
        return jsonify({"error": "file_url is required"}), 400

    if file_url.startswith("//"):
        file_url = "https:" + file_url

    try:
        resp = requests.get(file_url, timeout=30)
        resp.raise_for_status()

        rows = []
        with pdfplumber.open(io.BytesIO(resp.content)) as pdf:
            for page in pdf.pages:
                tables = page.extract_tables() or []
                for table in tables:
                    for raw_row in table:
                        cleaned = [(cell or "").strip() for cell in raw_row]
                        if not any(cleaned):
                            continue
                        rows.append({
                            "date": cleaned[0] if len(cleaned) > 0 else "",
                            "description": cleaned[1] if len(cleaned) > 1 else "",
                            "amount": cleaned[2] if len(cleaned) > 2 else "",
                            "balance": cleaned[3] if len(cleaned) > 3 else "",
                        })

        return jsonify({"rows": rows}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
      

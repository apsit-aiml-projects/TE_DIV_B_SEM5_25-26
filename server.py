from flask import Flask, request, jsonify
import subprocess
import os

app = Flask(__name__)

@app.route("/extract", methods=["POST"])
def extract():
    file = request.files["file"]
    file_path = os.path.join("uploads", file.filename)
    os.makedirs("uploads", exist_ok=True)
    file.save(file_path)

    subprocess.run(["python", "main.py", "-i", file_path])
    txt_path = os.path.splitext(file_path)[0] + "_final.txt"

    with open(txt_path, "r", encoding="utf-8") as f:
        content = f.read()
    return jsonify({"text": content})

@app.route("/summarize", methods=["POST"])
def summarize():
    text = request.json.get("text")
    with open("temp_input.txt", "w", encoding="utf-8") as f:
        f.write(text)

    subprocess.run(["python", "summarizer_final.py"])
    output_dir = r"D:\imgtotext - Copy\output"
    summary_files = [f for f in os.listdir(output_dir) if f.startswith("summary")]
    summary_path = os.path.join(output_dir, sorted(summary_files)[-1])

    with open(summary_path, "r", encoding="utf-8") as f:
        summary = f.read()
    return jsonify({"summary": summary})

if __name__ == "__main__":
    app.run(debug=True, port=5000)

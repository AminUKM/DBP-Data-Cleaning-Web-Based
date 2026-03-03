from flask import Flask, render_template, request, send_file
import os
import zipfile

# Import cleaning functions
from CLEANING_FUNCTION_CODE_KORPUS import clean_corpus_text
from DBP_Clean_Code import process_text

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
PROCESSED_FOLDER = "processed"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():
    files = request.files.getlist("files")
    output_paths = []

    for file in files:
        if file.filename == "":
            continue

        input_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(input_path)

        # Step 1: first cleaning (corpus)
        with open(input_path, "r", encoding="utf-8", errors="ignore") as f:
            raw = f.read()

        step1 = clean_corpus_text(raw)

        # Step 2: second cleaning (normalize)
        final_text = process_text(step1)

        output_filename = file.filename.replace(".txt", "_final.txt")
        output_path = os.path.join(PROCESSED_FOLDER, output_filename)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(final_text)

        output_paths.append(output_path)

    # If one file → direct download
    if len(output_paths) == 1:
        return send_file(output_paths[0], as_attachment=True)

    # If multiple files → ZIP
    zip_path = os.path.join(PROCESSED_FOLDER, "cleaned_files.zip")
    with zipfile.ZipFile(zip_path, "w") as zipf:
        for path in output_paths:
            zipf.write(path, os.path.basename(path))

    return send_file(zip_path, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)
from flask import Flask, request, render_template, send_file, redirect, url_for
import pandas as pd
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Component manager (CRUD)
components = {
}

@app.route("/", methods=["GET", "POST"])
def index():
    saved_files = []
    if request.method == "POST":
        # File upload (multiple files)
        uploaded_files = request.files.getlist("file")

        for file in uploaded_files:
            if file.filename == "":
                continue
            filepath = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(filepath)

            # Process file
            df = pd.read_excel(filepath)
            for comp, weight in components.items():
                df[f"{comp} (Calc)"] = df["Total"] * (weight / 100.0)
            df["Total (Calc)"] = df.filter(like="(Calc)").sum(axis=1)

            # Save updated file
            filename, ext = os.path.splitext(file.filename)
            new_filename = f"{filename}_updated{ext}"
            new_path = os.path.join(UPLOAD_FOLDER, new_filename)
            df.to_excel(new_path, index=False)
            saved_files.append(new_filename)

        # CRUD Operations on components
        if "add_component" in request.form:
            name = request.form["comp_name"].strip()
            weight = float(request.form["comp_weight"])
            if name:
                components[name] = weight
        elif "edit_component" in request.form:
            name = request.form["comp_name"].strip()
            weight = float(request.form["comp_weight"])
            if name in components:
                components[name] = weight
        elif "delete_component" in request.form:
            name = request.form["comp_name"].strip()
            if name in components:
                del components[name]

        if saved_files:
            return render_template("result.html", saved_files=saved_files)

    return render_template("index.html", components=components)


@app.route("/download/<filename>")
def download_file(filename):
    return send_file(os.path.join(UPLOAD_FOLDER, filename), as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)

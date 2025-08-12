from flask import Flask, render_template, url_for
from pathlib import Path

app = Flask(__name__)
IMG_DIR = Path("static/cats")
ALLOWED = {".png", ".jpg", ".jpeg", ".webp", ".gif"}

def get_cats():
    cats = []
    for p in sorted(IMG_DIR.iterdir()):
        if p.is_file() and p.suffix.lower() in ALLOWED:
            name = p.stem.replace("_", " ").replace("-", " ").title()
            cats.append({
                "name": name,
                "src": url_for("static", filename=f"cats/{p.name}")
            })
    return cats

@app.route("/")
def index():
    return render_template("index.html", cats=get_cats())

if __name__ == "__main__":
    app.run(debug=True)

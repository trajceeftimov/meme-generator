import base64, io, os, socket, textwrap
from flask import Flask, request
from PIL import Image, ImageDraw, ImageFont

app = Flask(__name__)

def draw_text(draw, text, w, y, font, anchor):
    if not text:
        return
    lines = textwrap.wrap(text.upper(), width=max(12, int(w / (font.size * 0.72))))
    line_h = font.size * 1.15
    if anchor == "mb":
        y -= line_h * (len(lines) - 1)
    for line in lines:
        draw.text((w / 2, y), line, font=font, fill="white", stroke_width=max(2, int(font.size / 14)), stroke_fill="black", anchor=anchor)
        y += line_h

@app.route("/", methods=["GET", "POST"])
def index():
    meme = ""
    if request.method == "POST":
        img = Image.open(request.files["image"].stream).convert("RGB")
        draw = ImageDraw.Draw(img)
        w, h = img.size
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", max(22, int(min(w, h) / 14)))
        draw_text(draw, request.form.get("top", ""), w, h * 0.04, font, "mt")
        draw_text(draw, request.form.get("bottom", ""), w, h * 0.96, font, "mb")
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=92)
        b64 = base64.b64encode(buf.getvalue()).decode()
        meme = f'<div class="res"><h3>Generiran meme</h3><img src="data:image/jpeg;base64,{b64}"><a href="data:image/jpeg;base64,{b64}" download="meme.jpg" class="dl">Prenesi sliko</a></div>'
    return f'''<!DOCTYPE html><html lang="sl"><head><meta charset="UTF-8"><title>Docker Meme Generator</title><style>
        *{{box-sizing:border-box;font-family:system-ui,-apple-system,sans-serif}}
        body{{background:#0f172a;color:#f8fafc;margin:0;padding:40px 20px;display:flex;justify-content:center}}
        .card{{background:#1e293b;padding:28px;border-radius:14px;width:100%;max-width:540px;box-shadow:0 10px 25px rgba(0,0,0,.4)}}
        .badge{{background:#0284c7;color:#fff;padding:6px 12px;border-radius:99px;font-size:13px;font-weight:600;display:inline-block;margin-bottom:14px}}
        h1{{margin:0 0 20px;font-size:26px}}
        label{{display:block;font-size:14px;color:#94a3b8;margin-bottom:6px}}
        input[type=text],input[type=file]{{width:100%;padding:10px 12px;margin-bottom:16px;border-radius:8px;border:1px solid #334155;background:#0f172a;color:#fff;font-size:15px}}
        button,.dl{{width:100%;padding:12px;background:#2563eb;color:#fff;border:none;border-radius:8px;font-size:16px;font-weight:600;cursor:pointer;text-align:center;display:block;text-decoration:none}}
        button:hover,.dl:hover{{background:#1d4ed8}}
        .res{{margin-top:24px;border-top:1px solid #334155;padding-top:20px}}
        img{{width:100%;border-radius:8px;margin-bottom:12px}}
    </style></head><body><div class="card">
        <div class="badge">Docker kontejner ID: {socket.gethostname()}</div>
        <h1>Meme Generator</h1>
        <form method="POST" enctype="multipart/form-data">
            <label>Izberi sliko</label><input type="file" name="image" accept="image/*" required>
            <label>Zgornji tekst</label><input type="text" name="top" placeholder="KO SE DOCKER BUILD">
            <label>Spodnji tekst</label><input type="text" name="bottom" placeholder="KONCNO USPE V PRVO">
            <button type="submit">Generiraj Meme</button>
        </form>{meme}
    </div></body></html>'''

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))

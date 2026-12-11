import os, sqlite3, uuid, json
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename

BASE=Path(__file__).parent
UPLOAD=BASE/"uploads"
UPLOAD.mkdir(exist_ok=True)
DB=BASE/"studio.db"
ALLOWED_IMAGES={"png","jpg","jpeg","webp"}
ALLOWED_VIDEOS={"mp4","mov","webm"}
app=Flask(__name__)
app.config["MAX_CONTENT_LENGTH"]=500*1024*1024

def db():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
    c.execute("""CREATE TABLE IF NOT EXISTS characters(
      id TEXT PRIMARY KEY, name TEXT NOT NULL, prompt TEXT NOT NULL,
      images TEXT NOT NULL, created_at DATETIME DEFAULT CURRENT_TIMESTAMP)""")
    c.execute("""CREATE TABLE IF NOT EXISTS jobs(
      id TEXT PRIMARY KEY, character_id TEXT, video TEXT, status TEXT,
      provider_job_id TEXT, output TEXT, created_at DATETIME DEFAULT CURRENT_TIMESTAMP)""")
    c.commit(); return c

def ext_ok(name, allowed):
    return "." in name and name.rsplit(".",1)[1].lower() in allowed

@app.get("/")
def home(): return render_template("index.html")

@app.get("/api/characters")
def characters():
    c=db(); rows=c.execute("SELECT * FROM characters ORDER BY created_at DESC").fetchall(); c.close()
    return jsonify([dict(r, images=json.loads(r["images"])) for r in rows])

@app.post("/api/characters")
def save_character():
    name=request.form.get("name","").strip()
    prompt=request.form.get("prompt","").strip()
    imgs=request.files.getlist("images")
    if not name or not prompt: return jsonify(error="Character name and identity prompt are required."),400
    if not 1 <= len(imgs) <= 8: return jsonify(error="Upload between 1 and 8 reference images."),400
    saved=[]
    for f in imgs:
        if not f.filename or not ext_ok(f.filename,ALLOWED_IMAGES): return jsonify(error="Only JPG, PNG or WEBP images are allowed."),400
        fn=f"{uuid.uuid4().hex}_{secure_filename(f.filename)}"; f.save(UPLOAD/fn); saved.append(fn)
    cid=uuid.uuid4().hex
    c=db(); c.execute("INSERT INTO characters(id,name,prompt,images) VALUES(?,?,?,?)",(cid,name,prompt,json.dumps(saved))); c.commit(); c.close()
    return jsonify(id=cid,name=name,prompt=prompt,images=saved)

@app.delete("/api/characters/<cid>")
def delete_character(cid):
    c=db(); row=c.execute("SELECT images FROM characters WHERE id=?",(cid,)).fetchone()
    if not row: c.close(); return jsonify(error="Character not found"),404
    for fn in json.loads(row["images"]):
        try: (UPLOAD/fn).unlink()
        except OSError: pass
    c.execute("DELETE FROM characters WHERE id=?",(cid,)); c.commit(); c.close()
    return jsonify(ok=True)

@app.post("/api/generate")
def generate():
    # Secure provider integration is intentionally not faked.
    mode=request.form.get("mode","saved")
    cid=request.form.get("character_id","")
    video=request.files.get("video")
    if not video or not video.filename or not ext_ok(video.filename,ALLOWED_VIDEOS):
        return jsonify(error="Upload an MP4, MOV or WEBM reference video."),400
    if mode=="saved":
        c=db(); row=c.execute("SELECT id FROM characters WHERE id=?",(cid,)).fetchone(); c.close()
        if not row: return jsonify(error="Choose a saved character."),400
    else:
        image=request.files.get("character_image")
        if not image or not image.filename or not ext_ok(image.filename,ALLOWED_IMAGES):
            return jsonify(error="Upload a character image."),400
    vname=f"{uuid.uuid4().hex}_{secure_filename(video.filename)}"; video.save(UPLOAD/vname)
    # No AI provider has been configured. Return honest setup state.
    return jsonify(status="provider_required",
      message="Uploads are received, but video generation is not active yet. Add an AI video provider API key and adapter on the server.",
      reference_video=vname),202

@app.get("/uploads/<path:name>")
def uploaded(name): return send_from_directory(UPLOAD,name)

@app.get("/health")
def health(): return jsonify(ok=True)

if __name__=="__main__":
    app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)),debug=True)

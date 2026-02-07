
from flask import Flask, jsonify, request, send_file, render_template_string
import glob, json, os
from main import generate

app=Flask(__name__)
OUTPUT="output"
MUSIC="music"

HTML='''
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Epic Devotional Radio</title>
<style>
body{margin:0;font-family:system-ui;background:#0f172a;color:#fff;transition:.3s}
.light{background:#f1f5f9;color:#111}
header{padding:15px;background:#020617;display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.light header{background:#fff}
button,select,input{padding:10px;border-radius:10px;border:none}
.grid{display:grid;grid-template-columns:1fr;gap:18px;padding:18px}
@media(min-width:700px){.grid{grid-template-columns:1fr 1fr}}
.card{background:#020617;border-radius:16px;padding:16px}
.light .card{background:#fff}
img{width:100%;border-radius:12px}
h2{margin:5px 0}
audio{width:100%;margin-top:8px}
</style>
</head>
<body id="body">

<header>
<label>🌙</label><input type="checkbox" onchange="toggleTheme(this)">
<select id="voice">
<option>en-US-AriaNeural</option>
<option>en-US-GuyNeural</option>
<option>en-US-DavisNeural</option>
<option>en-GB-RyanNeural</option>
</select>
<button onclick="gen()">Generate Today</button>

<form action="/upload" method="post" enctype="multipart/form-data">
<input type="file" name="music">
<button>Upload Music</button>
</form>
</header>

<div class="grid" id="grid"></div>

<script>
function toggleTheme(cb){
document.body.className=cb.checked?"light":""
}

async function load(){
let r=await fetch("/list")
let j=await r.json()
let html=""
j.forEach(d=>{
html+=`
<div class="card">
<h2>${d.date} - ${d.topic}</h2>
<img src="${d.image}">
<p>${d.text.substring(0,400)}...</p>
<audio controls src="/audio/${d.date}"></audio>
</div>`
})
document.getElementById("grid").innerHTML=html
}
load()

async function gen(){
let v=document.getElementById("voice").value
await fetch("/generate?voice="+v)
load()
}
</script>
</body>
</html>
'''

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/generate")
def gen():
    voice=request.args.get("voice","en-US-AriaNeural")
    topic=os.getenv("WEEKLY_TOPIC","Hope")
    d=generate(topic,voice)
    return jsonify(d)

@app.route("/list")
def listd():
    files=sorted(glob.glob(f"{OUTPUT}/*.json"),reverse=True)
    out=[]
    for f in files:
        with open(f) as j:
            out.append(json.load(j))
    return jsonify(out)

@app.route("/audio/<d>")
def audio(d):
    return send_file(f"{OUTPUT}/{d}.mp3")

@app.route("/upload",methods=["POST"])
def up():
    f=request.files["music"]
    os.makedirs(MUSIC,exist_ok=True)
    f.save(f"{MUSIC}/{f.filename}")
    return "ok"

app.run(host="0.0.0.0",port=8095)

from flask import Flask, request, send_file, jsonify
import io
import docx2txt
import pytesseract
from docx import Document
from fpdf import FPDF
from PIL import Image
from pdf2image import convert_from_bytes
import textract  # для .doc

app = Flask(__name__)

@app.route('/download', methods=['POST'])
def download():
    data = request.json
    text = data.get('text', '')
    fmt = data.get('format', 'txt')
    buf = io.BytesIO()
    if fmt == 'txt':
        buf.write(text.encode('utf-8'))
    elif fmt == 'word':
        doc = Document()
        doc.add_paragraph(text)
        doc.save(buf)
    elif fmt == 'pdf':
        pdf = FPDF()
        pdf.add_page()
        try:
            pdf.add_font('DejaVu', '', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', uni=True)
            pdf.set_font('DejaVu', '', 12)
        except:
            pdf.set_font('Arial', '', 12)
        pdf.multi_cell(0, 10, text)
        pdf.output(buf)
    buf.seek(0)
    ext = 'docx' if fmt == 'word' else fmt
    return send_file(buf, as_attachment=True, download_name=f"result.{ext}")

@app.route('/process', methods=['POST'])
def process():
    file = request.files.get('file')
    if not file:
        return jsonify({'success': False, 'error': 'файл не завантажено'})
    filename = file.filename.lower()
    try:
        file.seek(0)
        file_bytes = file.read()
        if filename.endswith('.docx'):
            text = docx2txt.process(io.BytesIO(file_bytes))
        elif filename.endswith('.doc'):
            text = textract.process(io.BytesIO(file_bytes)).decode('utf-8', errors='ignore')
        elif filename.endswith('.pdf'):
            images = convert_from_bytes(file_bytes)
            text = '\n\n'.join(pytesseract.image_to_string(img, lang='rus+ukr+eng') for img in images[:5])
        elif filename.endswith(('.jpg', '.jpeg', '.png', '.bmp', '.tiff')):
            text = pytesseract.image_to_string(Image.open(io.BytesIO(file_bytes)), lang='rus+ukr+eng')
        else:
            return jsonify({'success': False, 'error': 'формат не підтримується'})
        return jsonify({'success': True, 'text': text.strip() or 'Текст не знайдено'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/')
def home():
    return '''<!DOCTYPE html><html><head><meta charset="UTF-8"><title>DOC-CONVERT PRO</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
<style>
body{margin:0;padding:15px;background:#f4f7f6;font-family:sans-serif;display:flex;flex-direction:column;height:100vh;}
header{background:#fff;padding:12px 25px;margin-bottom:15px;border-radius:10px;display:flex;justify-content:space-between;align-items:center;box-shadow:0 2px 5px rgba(0,0,0,0.1);}
.logo{font-weight:bold;color:#e74c3c;font-size:24px;}
.container{display:flex;gap:18px;flex:1;min-height:0;}
.col{background:white;border-radius:12px;padding:20px;flex:1;display:flex;flex-direction:column;box-shadow:0 2px 8px rgba(0,0,0,0.05);}
.box{flex:1;border:1px solid #e0e6ed;border-radius:8px;padding:10px;overflow:auto;background:#fafafa;outline:none;white-space:pre-wrap;}
.upload{border:2px dashed #3498db;padding:30px;text-align:center;cursor:pointer;background:#f0f7ff;border-radius:10px;}
.btn{padding:14px;border:none;border-radius:8px;color:white;font-weight:bold;cursor:pointer;width:100%;margin-top:5px;}
.go{background:#e74c3c;} .copy{background:#27ae60;}
.dl-group{display:grid;grid-template-columns:1fr 1fr 1fr;gap:5px;margin-top:5px;}
.w{background:#2b579a;} .p{background:#c0392b;} .t{background:#444;}
textarea.box{width:100%;height:100%;resize:none;border:none;}
</style></head>
<body>
<header><div class="logo"><i class="fas fa-file-invoice"></i> DOC-CONVERT</div>
<select id="langSel" onchange="setL(this.value)" style="padding:8px;border-radius:8px;font-size:16px;cursor:pointer;">
    <option value="ru">🇷🇺 RU</option><option value="en">🇺🇸 EN</option><option value="de">🇩🇪 DE</option><option value="es">🇪🇸 ES</option><option value="pt">🇵Т PT</option>
</select></header>
<div class="container">
<div class="col"><h2 id="h1">1. ФАЙЛ</h2><div class="upload" onclick="document.getElementById('f').click()"><input type="file" id="f" style="display:none" onchange="document.getElementById('fi').innerText=this.files[0].name"><div id="fi">Нажмите для выбора</div></div><button class="btn go" id="btnGo" onclick="proc()">🚀 РАСПОЗНАТЬ</button><div id="st" style="text-align:center;margin-top:10px;font-weight:bold;color:#3498db;"></div></div>
<div class="col"><h2 id="h2">2. ПРЕДПРОСМОТР</h2><div id="pre" class="box">Здесь будет файл</div></div>
<div class="col"><h2 id="h3">3. РЕЗУЛЬТАТ</h2><textarea id="res" class="box"></textarea><button class="btn copy" id="btnCopy" onclick="copyT()">📋 КОПИРОВАТЬ</button><div class="dl-group"><button class="btn w" onclick="dl('word')">WORD</button><button class="btn p" onclick="dl('pdf')">PDF</button><button class="btn t" onclick="dl('txt')">TXT</button></div></div>
</div>
<script>
const dict = {
  ru: {h1:"1. ФАЙЛ", h2:"2. ПРЕДПРОСМОТР", h3:"3. РЕЗУЛЬТАТ", fi:"Нажмите для выбора", go:"🚀 РАСПОЗНАТЬ", copy:"📋 КОПИРОВАТЬ", wait:"⏳ Ждите...", ok:"✅ Готово"},
  en: {h1:"1. FILE", h2:"2. PREVIEW", h3:"3. RESULT", fi:"Click to upload", go:"🚀 RECOGNIZE", copy:"📋 COPY", wait:"⏳ Wait...", ok:"✅ Done"},
  de: {h1:"1. DATEI", h2:"2. VORSCHAU", h3:"3. ERGEBNIS", fi:"Klicken", go:"🚀 START", copy:"📋 KOPIEREN", wait:"⏳ Warten...", ok:"✅ Fertig"},
  es: {h1:"1. ARCHIVO", h2:"2. VISTA PREVIA", h3:"3. RESULTADO", fi:"Clic", go:"🚀 RECONOCER", copy:"📋 COPIAR", wait:"⏳ Espera...", ok:"✅ Listo"},
  pt: {h1:"1. ARQUIVO", h2:"2. PRÉVIA", h3:"3. RESULTADO", fi:"Clique", go:"🚀 PROCESSAR", copy:"📋 COPIAR", wait:"⏳ Espera...", ok:"✅ Pronto"}
};
let cur = "ru";
function setL(l) {
  cur = l;
  const d = dict[l] || dict['ru'];
  document.getElementById('h1').innerText = d.h1;
  document.getElementById('h2').innerText = d.h2;
  document.getElementById('h3').innerText = d.h3;
  document.getElementById('fi').innerText = d.fi;
  document.getElementById('btnGo').innerText = d.go;
  document.getElementById('btnCopy').innerText = d.copy;
}
async function proc() {
  const f = document.getElementById('f').files[0];
  if (!f) return;
  document.getElementById('st').innerText = dict[cur].wait;
  const fd = new FormData();
  fd.append('file', f);
  try {
    const r = await fetch('/process', {method: 'POST', body: fd});
    const d = await r.json();
    if (d.success) {
      document.getElementById('res').value = d.text;
      document.getElementById('st').innerText = dict[cur].ok;
    } else {
      document.getElementById('st').innerText = "❌ " + (d.error || "Помилка");
    }
  } catch (err) {
    document.getElementById('st').innerText = "❌ Мережа";
  }
}
function copyT() {
  const r = document.getElementById('res');
  r.select();
  document.execCommand('copy');
  alert('OK');
}
async function dl(f) {
  const t = document.getElementById('res').value;
  if (!t) return;
  const r = await fetch('/download', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({text: t, format: f})
  });
  const b = await r.blob();
  const a = document.createElement('a');
  a.href = URL.createObjectURL(b);
  a.download = "result." + (f === 'word' ? 'docx' : f);
  a.click();
}
setL('ru');
</script></body></html>'''
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8502, debug=False)

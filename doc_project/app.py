from flask import Flask, request, send_file, jsonify, render_template
import io, docx2txt, pytesseract, os
from docx import Document
from fpdf import FPDF
from PIL import Image
from pdf2image import convert_from_bytes

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/process', methods=['POST'])
def process():
    try:
        file = request.files.get('file')
        ui_lang = request.form.get('lang', 'rus')
        
        lang_map = {
            'ru': 'rus+ukr+eng',
            'ua': 'ukr+eng',
            'en': 'eng',
            'de': 'deu+eng',
            'pl': 'pol+eng'
        }
        tess_lang = lang_map.get(ui_lang, 'rus+ukr+eng')

        if not file: return jsonify({'success': False, 'error': 'No file'})
        file_bytes = file.read()
        fname = file.filename.lower()
        
        if fname.endswith(('.jpg','.jpeg','.png')):
            text = pytesseract.image_to_string(Image.open(io.BytesIO(file_bytes)), lang=tess_lang)
        elif fname.endswith('.pdf'):
            images = convert_from_bytes(file_bytes)
            text = '\n\n'.join([pytesseract.image_to_string(img, lang=tess_lang) for img in images[:5]])
        elif fname.endswith('.docx'):
            text = docx2txt.process(io.BytesIO(file_bytes))
        else: return jsonify({'success': False, 'error': 'Format Error'})
        
        return jsonify({'success': True, 'text': text.strip()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/download', methods=['POST'])
def download():
    data = request.json
    text, fmt = data.get('text', ''), data.get('format', 'txt')
    buf = io.BytesIO()
    if fmt in ['word', 'docx']:
        doc = Document(); doc.add_paragraph(text); doc.save(buf)
    elif fmt == 'pdf':
        pdf = FPDF(); pdf.add_page()
        try:
            pdf.add_font('DejaVu', '', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
            pdf.set_font('DejaVu', '', 12)
        except: pdf.set_font('Arial', '', 12)
        pdf.multi_cell(0, 10, text); pdf.output(buf)
    else: buf.write(text.encode('utf-8'))
    buf.seek(0)
    return send_file(buf, as_attachment=True, download_name=f"res.{fmt}")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8502)

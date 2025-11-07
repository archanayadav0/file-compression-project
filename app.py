from flask import Flask, render_template, request, send_from_directory
import os
from huffman import Huffman

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/compress', methods=['POST'])
def compress():
    file = request.files['file']
    if not file:
        return render_template('result.html', message="❌ No file selected!")

    # Save uploaded file
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(input_path)

    # Output compressed file
    output_path = os.path.join(app.config['UPLOAD_FOLDER'], "compressed.huff")

    try:
        h = Huffman()
        h.compressFile(input_path, output_path)
        return render_template(
            'result.html',
            message="✅ File Compressed Successfully!",
            filename="compressed.huff"
        )
    except Exception as e:
        return render_template('result.html', message=f"⚠️ Error: {e}")

@app.route('/decompress', methods=['POST'])
def decompress():
    file = request.files['file']
    if not file:
        return render_template('result.html', message="❌ No file selected!")

    # Save uploaded file
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(input_path)

    try:
        h = Huffman()
        decoded_text = h.decompressFile(input_path)

        # Save decompressed text
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], "decompressed.txt")
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(decoded_text)

        return render_template(
            'result.html',
            message="✅ File Decompressed Successfully!",
            filename="decompressed.txt"
        )
    except Exception as e:
        return render_template('result.html', message=f"⚠️ Error: {e}")

@app.route('/download/<filename>')
def download(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)

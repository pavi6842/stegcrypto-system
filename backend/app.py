import os
import uuid
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename

from utils.crypto_utils import encrypt_message, decrypt_message, generate_key
from utils.stego_utils import embed_message_lsb, extract_message_lsb

app = Flask(__name__)
# Enable CORS for frontend integration
CORS(app)

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__name__)), 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Ensure the upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/api/embed', methods=['POST'])
def embed():
    """
    Endpoint to receive an image, a secret message, encrypt the message, 
    embed it via LSB, and return the modified stego image + AES key.
    """
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    message = request.form.get('message')

    if file.filename == '':
        return jsonify({'error': 'No selected image'}), 400
    if not message:
        return jsonify({'error': 'No secret message provided'}), 400

    if file and allowed_file(file.filename):
        # Save original file temporarily
        filename = secure_filename(file.filename)
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{uuid.uuid4()}_{filename}")
        file.save(input_path)

        try:
            # Generate AES Key and Encrypt
            aes_key = generate_key()
            encrypted_b64 = encrypt_message(message, aes_key)

            print(f"Original msg: {message}")
            print(f"Encrypted b64: {encrypted_b64}")

            # Define output stego image path
            output_filename = f"stego_{uuid.uuid4()}.png"
            output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)

            # Embed encrypted string into the image
            embed_message_lsb(input_path, encrypted_b64, output_path)

            return jsonify({
                'message': 'Message successfully encrypted and embedded.',
                'aes_key': aes_key,
                'stego_image_url': f'/api/download/{output_filename}'
            }), 200

        except Exception as e:
            return jsonify({'error': str(e)}), 500
        finally:
            # Basic cleanup of the original file
            if os.path.exists(input_path):
                os.remove(input_path)
    
    return jsonify({'error': 'Invalid file type. Only PNG, JPG, JPEG allowed.'}), 400


@app.route('/api/extract', methods=['POST'])
def extract():
    """
    Endpoint to receive a stego image and AES key, extract the encrypted LSB data,
    decrypt it, and return the plaintext secret message.
    """
    if 'stego_image' not in request.files:
        return jsonify({'error': 'No stego image provided'}), 400
    
    file = request.files['stego_image']
    aes_key = request.form.get('aes_key')

    if file.filename == '':
        return jsonify({'error': 'No selected image'}), 400
    if not aes_key:
        return jsonify({'error': 'No AES key provided for decryption'}), 400

    if file and allowed_file(file.filename):
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{uuid.uuid4()}_extract.png")
        file.save(input_path)

        try:
            # Extract the raw data from LSB
            extracted_data = extract_message_lsb(input_path)

            print(f"Extracted raw data: {extracted_data}")

            # Decrypt the extracted string
            try:
                decrypted_message = decrypt_message(extracted_data, aes_key)
            except ValueError as e:
                return jsonify({'error': f"Decryption failed: {str(e)}"}), 400

            return jsonify({
                'success': True,
                'secret_message': decrypted_message
            }), 200

        except Exception as e:
            return jsonify({'error': str(e)}), 500
        finally:
            # Cleanup the extracted file
            if os.path.exists(input_path):
                os.remove(input_path)
                
    return jsonify({'error': 'Invalid file type.'}), 400


@app.route('/api/download/<filename>')
def download_file(filename):
    """
    Endpoint for frontend to retrieve the stego image.
    In a real app, you would want a scheduled cleanup of the uploads folder.
    """
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True, download_name=filename, mimetype='image/png')
    return jsonify({'error': 'File not found'}), 404

if __name__ == '__main__':
    app.run(debug=True, port=5000)

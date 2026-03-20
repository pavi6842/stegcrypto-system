const API_URL = 'http://127.0.0.1:5000/api';

// Tab Switching Logic
function switchTab(tabId) {
    // Buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    document.querySelector(`.tab-btn[onclick="switchTab('${tabId}')"]`).classList.add('active');

    // Sections
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    document.getElementById(`${tabId}-section`).classList.add('active');
}

// Toast Notification Logic
function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast ${type} show`;
    
    setTimeout(() => {
        toast.className = 'toast hidden';
    }, 4000);
}

// Copy to Clipboard
function copyKey() {
    const keyText = document.getElementById('display-aes-key').textContent;
    navigator.clipboard.writeText(keyText).then(() => {
        showToast('AES Key copied to clipboard!', 'success');
    }).catch(err => {
        showToast('Failed to copy text: ' + err, 'error');
    });
}

// Embed Form Submission
document.getElementById('embed-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const imageInput = document.getElementById('embed-image');
    const messageInput = document.getElementById('secret-message');
    const btn = document.getElementById('embed-btn');
    const resultBox = document.getElementById('embed-result');
    
    if (imageInput.files.length === 0) {
        showToast('Please select an image', 'error');
        return;
    }

    const formData = new FormData();
    formData.append('image', imageInput.files[0]);
    formData.append('message', messageInput.value);

    try {
        btn.disabled = true;
        btn.textContent = 'Processing...';

        const response = await fetch(`${API_URL}/embed`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            document.getElementById('display-aes-key').textContent = data.aes_key;
            document.getElementById('download-stego-btn').href = `http://127.0.0.1:5000${data.stego_image_url}`;
            resultBox.classList.remove('hidden');
            showToast('Encryption & Steganography successful!', 'success');
        } else {
            showToast(data.error || 'Something went wrong', 'error');
        }
    } catch (error) {
        showToast('Failed to connect to the server', 'error');
        console.error(error);
    } finally {
        btn.disabled = false;
        btn.textContent = 'Encrypt + Embed';
    }
});

// Extract Form Submission
document.getElementById('extract-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const imageInput = document.getElementById('extract-image');
    const keyInput = document.getElementById('aes-key-input');
    const btn = document.getElementById('extract-btn');
    const resultBox = document.getElementById('extract-result');
    
    if (imageInput.files.length === 0) {
        showToast('Please select a stego image', 'error');
        return;
    }

    const formData = new FormData();
    formData.append('stego_image', imageInput.files[0]);
    formData.append('aes_key', keyInput.value);

    try {
        btn.disabled = true;
        btn.textContent = 'Processing...';

        const response = await fetch(`${API_URL}/extract`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            document.getElementById('display-decrypted-text').textContent = data.secret_message;
            resultBox.classList.remove('hidden');
            showToast('Decryption successful!', 'success');
        } else {
            showToast(data.error || 'Decryption failed', 'error');
            resultBox.classList.add('hidden');
        }
    } catch (error) {
        showToast('Failed to connect to the server', 'error');
        console.error(error);
    } finally {
        btn.disabled = false;
        btn.textContent = 'Extract + Decrypt';
    }
});

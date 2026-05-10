// DOM Elements
const qrForm = document.getElementById('qrForm');
const dataInput = document.getElementById('data');
const colorInput = document.getElementById('color');
const bgColorInput = document.getElementById('bg_color');
const sizeInput = document.getElementById('size');
const preview = document.getElementById('preview');
const loading = document.getElementById('loading');
const errorMessage = document.getElementById('errorMessage');
const successMessage = document.getElementById('successMessage');
const actionButtons = document.getElementById('actionButtons');
const downloadBtn = document.getElementById('downloadBtn');
const copyBtn = document.getElementById('copyBtn');

let currentQRId = null;

// Event Listeners
colorInput.addEventListener('input', updateColorValue);
bgColorInput.addEventListener('input', updateBgColorValue);
sizeInput.addEventListener('input', updateSizeValue);
qrForm.addEventListener('submit', handleGenerateQR);
downloadBtn.addEventListener('click', handleDownload);
copyBtn.addEventListener('click', handleCopy);

// Update color display
function updateColorValue() {
    document.getElementById('colorValue').textContent = colorInput.value.toUpperCase();
}

function updateBgColorValue() {
    document.getElementById('bgColorValue').textContent = bgColorInput.value.toUpperCase();
}

function updateSizeValue() {
    document.getElementById('sizeValue').textContent = sizeInput.value;
}

// Show/Hide Messages
function showMessage(element, message, duration = 3000) {
    element.textContent = message;
    element.classList.remove('hidden');
    if (duration) {
        setTimeout(() => element.classList.add('hidden'), duration);
    }
}

function hideMessage(element) {
    element.classList.add('hidden');
}

// Generate QR Code
async function handleGenerateQR(e) {
    e.preventDefault();

    const data = dataInput.value.trim();
    if (!data) {
        showMessage(errorMessage, 'Please enter data to generate QR code', 2000);
        return;
    }

    loading.classList.remove('hidden');
    hideMessage(errorMessage);
    hideMessage(successMessage);
    actionButtons.classList.add('hidden');

    try {
        const response = await fetch('/api/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                data: data,
                color: colorInput.value,
                bg_color: bgColorInput.value,
                size: parseInt(sizeInput.value),
            }),
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || 'Failed to generate QR code');
        }

        currentQRId = result.id;
        displayQRCode(result.image_url);
        showMessage(successMessage, result.message, 2000);
    } catch (error) {
        showMessage(errorMessage, error.message, 3000);
    } finally {
        loading.classList.add('hidden');
    }
}

// Display QR Code
function displayQRCode(imageUrl) {
    preview.innerHTML = `<img src="${imageUrl}" alt="Generated QR Code">`;
    actionButtons.classList.remove('hidden');
}

// Download QR Code
async function handleDownload() {
    if (!currentQRId) return;

    try {
        const response = await fetch(`/api/download/${currentQRId}`);
        if (!response.ok) throw new Error('Download failed');

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `qrcode_${currentQRId}.png`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);

        showMessage(successMessage, 'QR code downloaded successfully!', 2000);
    } catch (error) {
        showMessage(errorMessage, 'Failed to download QR code', 2000);
    }
}

// Copy QR Code to Clipboard
async function handleCopy() {
    const img = preview.querySelector('img');
    if (!img) return;

    try {
        const canvas = document.createElement('canvas');
        const ctx = canvas.getContext('2d');
        const image = new Image();
        image.crossOrigin = 'anonymous';
        image.onload = () => {
            canvas.width = image.width;
            canvas.height = image.height;
            ctx.drawImage(image, 0, 0);
            canvas.toBlob((blob) => {
                navigator.clipboard.write([
                    new ClipboardItem({ 'image/png': blob }),
                ]).then(() => {
                    showMessage(successMessage, 'QR code copied to clipboard!', 2000);
                }).catch(() => {
                    showMessage(errorMessage, 'Failed to copy QR code', 2000);
                });
            });
        };
        image.src = img.src;
    } catch (error) {
        showMessage(errorMessage, 'Failed to copy QR code', 2000);
    }
}

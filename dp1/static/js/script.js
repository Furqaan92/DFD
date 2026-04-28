const el = (id) => document.getElementById(id);
const uploadBox = el('uploadBox');
const fileInput = el('fileInput');
const startBtn = el('startAnalysisBtn');
const resetBtn = el('resetBtn');
const previewVideo = el('previewVideo');
const previewImage = el('previewImage');
const previewPlaceholder = el('previewPlaceholder');
const previewMeta = el('previewMeta');
const uploadText = uploadBox ? uploadBox.querySelector('.upload-text') : null;
const resultContainer = el('resultContainer');

const validVideo = ['video/mp4', 'video/quicktime', 'video/x-msvideo', 'video/x-matroska', 'video/x-flv'];
const validImage = ['image/png', 'image/jpeg'];
const videoExt = ['mp4', 'avi', 'mov', 'mkv', 'flv', 'wmv'];
const imageExt = ['png', 'jpg', 'jpeg'];

let selectedFile = null;
let previewUrl = null;

if (!uploadBox || !fileInput || !startBtn || !resetBtn || !previewVideo || !previewImage || !previewPlaceholder || !previewMeta || !resultContainer) {
    console.error('UI elements missing: upload controls not initialized.');
}

const getTypeFlags = (file) => {
    const ext = (file.name.split('.').pop() || '').toLowerCase();
    return {
        isVideo: validVideo.includes(file.type) || videoExt.includes(ext),
        isImage: validImage.includes(file.type) || imageExt.includes(ext)
    };
};

const setActiveNav = (id) =>
    document.querySelectorAll('.navbar-menu a[href^="#"]').forEach((a) =>
        a.classList.toggle('active', a.getAttribute('href') === id)
    );

document.querySelectorAll('.navbar-menu a[href^="#"]').forEach((a) => {
    a.addEventListener('click', (e) => {
        const id = a.getAttribute('href');
        const target = id ? document.querySelector(id) : null;
        if (!target) return;
        e.preventDefault();
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
});

const sections = [...document.querySelectorAll('.navbar-menu a[href^="#"]')]
    .map((a) => document.querySelector(a.getAttribute('href')))
    .filter(Boolean);

const syncActiveNavOnScroll = () => {
    if (!sections.length) return;
    const probeY = window.scrollY + (window.innerHeight * 0.35);
    let active = sections[0];
    for (const section of sections) {
        if (section.offsetTop <= probeY) active = section;
        else break;
    }
    setActiveNav(`#${active.id}`);
};

window.addEventListener('scroll', syncActiveNavOnScroll, { passive: true });
window.addEventListener('resize', syncActiveNavOnScroll);
syncActiveNavOnScroll();

const clearPreview = () => {
    previewVideo.pause();
    previewVideo.removeAttribute('src');
    previewImage.removeAttribute('src');
    if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
        previewUrl = null;
    }
    previewVideo.hidden = true;
    previewImage.hidden = true;
    previewPlaceholder.hidden = false;
    previewMeta.textContent = 'Drop a file to preview it here';
};

const showPreview = (file, { isVideo, isImage }) => {
    clearPreview();
    const url = URL.createObjectURL(file);
    previewUrl = url;
    previewMeta.textContent = `${file.name} • ${(file.size / (1024 * 1024)).toFixed(1)} MB`;
    previewPlaceholder.hidden = true;
    if (isVideo) {
        previewVideo.src = url;
        previewVideo.hidden = false;
        previewVideo.load();
        return;
    }
    if (isImage) {
        previewImage.src = url;
        previewImage.hidden = false;
        return;
    }
    previewPlaceholder.hidden = false;
};

const pickFile = (file) => {
    const flags = getTypeFlags(file);
    if (!flags.isVideo && !flags.isImage) return alert('Upload video (MP4/AVI/MOV/MKV/FLV/WMV) or image (PNG/JPEG).');
    const maxSize = flags.isVideo ? 100 : 2;
    if (file.size > maxSize * 1024 * 1024) return alert(`File size must be less than ${maxSize} MB.`);
    selectedFile = file;
    showPreview(file, flags);
    if (startBtn) {
        startBtn.disabled = false;
        startBtn.textContent = 'Start Analysis';
    }
    if (resetBtn) resetBtn.disabled = false;
};

['dragenter', 'dragover', 'dragleave', 'drop'].forEach((eventName) => {
    document.addEventListener(eventName, (e) => e.preventDefault());
});

if (uploadBox && fileInput) {
    uploadBox.addEventListener('click', () => fileInput.click());
    uploadBox.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadBox.style.borderColor = '#4c63ff';
    });
    uploadBox.addEventListener('dragleave', () => (uploadBox.style.borderColor = ''));
    uploadBox.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadBox.style.borderColor = '';
        if (e.dataTransfer.files[0]) pickFile(e.dataTransfer.files[0]);
    });
    fileInput.addEventListener('change', (e) => e.target.files[0] && pickFile(e.target.files[0]));
}

const renderResult = (data) => {
    if (!resultContainer) return;
    resultContainer.innerHTML = `
        <div style="margin-top:1rem; padding: 1.25rem; background-color: rgba(255,255,255,0.04); border-radius: 14px; border: 1px solid rgba(255,255,255,0.10);">
            <h3 style="margin: 0 0 0.5rem 0; color: ${data.label === 'AUTHENTIC' ? '#7CFFB0' : '#FF6B6B'}; font-size: 1.25rem;">
                ${data.label}
            </h3>
            <p style="margin: 0.5rem 0; color: rgba(255,255,255,0.78);">
                <strong>Authenticity Score:</strong> ${data.authenticity_score}%
            </p>
            <p style="margin: 0.5rem 0; color: rgba(255,255,255,0.78);">
                <strong>Confidence:</strong> ${data.confidence}%
            </p>
        </div>
    `;
};

const resetAll = () => {
    selectedFile = null;
    if (fileInput) fileInput.value = '';
    if (resultContainer) resultContainer.innerHTML = '';
    if (startBtn) {
        startBtn.disabled = true;
        startBtn.textContent = 'Start Analysis';
    }
    if (resetBtn) resetBtn.disabled = true;
    if (uploadText) uploadText.textContent = 'Drop a video or image here or click to upload — MP4/AVI/MOV/MKV/FLV/WMV or PNG/JPEG';
    clearPreview();
};

const analyzeSelectedFile = async () => {
    if (!selectedFile) return;
    if (startBtn) {
        startBtn.disabled = true;
        startBtn.textContent = 'Analyzing...';
    }
    if (resetBtn) resetBtn.disabled = true;
    uploadBox.style.opacity = '0.6';
    uploadBox.style.pointerEvents = 'none';
    if (uploadText) uploadText.textContent = 'Analyzing... this may take a moment';
    const formData = new FormData();
    formData.append('file', selectedFile);
    try {
        const response = await fetch('/predict', { method: 'POST', body: formData });
        const data = await response.json();
        if (data.error) throw new Error(data.error);
        renderResult(data);
    } catch (err) {
        alert(`Error: ${err.message || 'Failed to analyze file.'}`);
    } finally {
        uploadBox.style.opacity = '1';
        uploadBox.style.pointerEvents = 'auto';
        if (uploadText) uploadText.textContent = 'Drop a video or image here or click to upload — MP4/AVI/MOV/MKV/FLV/WMV or PNG/JPEG';
        if (startBtn) {
            startBtn.disabled = false;
            startBtn.textContent = 'Start Analysis';
        }
        if (resetBtn) resetBtn.disabled = !selectedFile;
    }
};

if (startBtn) {
    startBtn.addEventListener('click', analyzeSelectedFile);
}
if (resetBtn) {
    resetBtn.addEventListener('click', resetAll);
}

if (previewVideo && previewImage && previewPlaceholder && previewMeta) resetAll();

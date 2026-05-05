// 全局变量
let currentMode = null;
let cameraStream = null;
let videoStream = null;
let videoInterval = null;
let isDetecting = false; // 检测锁，防止帧堆积

// DOM元素
const modeBtns = document.querySelectorAll('.mode-btn');
const cameraMode = document.getElementById('camera-mode');
const videoMode = document.getElementById('video-mode');
const welcomePanel = document.getElementById('welcome-panel');
const cameraPreview = document.getElementById('camera-preview');
const photoCanvas = document.getElementById('photo-canvas');
const captureBtn = document.getElementById('capture-btn');
const videoStreamEl = document.getElementById('video-stream');
const videoCanvas = document.getElementById('video-canvas');
const startVideoBtn = document.getElementById('start-video');
const stopVideoBtn = document.getElementById('stop-video');
const resultContainer = document.getElementById('result-container');
const resultImage = document.getElementById('result-image');
const resultStats = document.getElementById('result-stats');
const loading = document.getElementById('loading');

// 模式切换
modeBtns.forEach(btn => {
    btn.addEventListener('click', () => {
        if (btn.classList.contains('disabled')) return;
        const mode = btn.dataset.mode;
        switchMode(mode);
    });
});

function switchMode(mode) {
    currentMode = mode;
    
    // 更新按钮状态
    modeBtns.forEach(btn => {
        btn.classList.toggle('active', btn.dataset.mode === mode);
    });
    
    // 隐藏欢迎面板
    if (welcomePanel) {
        welcomePanel.style.display = 'none';
    }
    
    // 更新面板显示
    cameraMode.classList.toggle('active', mode === 'camera');
    videoMode.classList.toggle('active', mode === 'video');
    
    // 停止其他模式的流
    if (mode !== 'camera' && cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
        cameraStream = null;
    }
    if (mode !== 'video' && videoStream) {
        isDetecting = false; // 停止检测标志
        videoStream.getTracks().forEach(track => track.stop());
        videoStream = null;
        if (videoInterval) {
            clearTimeout(videoInterval);
            videoInterval = null;
        }
        startVideoBtn.style.display = 'inline-flex';
        stopVideoBtn.style.display = 'none';
    }
    
    // 初始化对应模式
    if (mode === 'camera') {
        initCamera();
    } else if (mode === 'video') {
        initVideo();
    }
    
    // 隐藏结果
    resultContainer.style.display = 'none';
}

// 初始化摄像头
async function initCamera() {
    try {
        cameraStream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: 'user', width: 640, height: 480 }
        });
        cameraPreview.srcObject = cameraStream;
    } catch (error) {
        alert('无法访问摄像头: ' + error.message);
        console.error(error);
    }
}

// 拍照
captureBtn.addEventListener('click', () => {
    const ctx = photoCanvas.getContext('2d');
    photoCanvas.width = cameraPreview.videoWidth;
    photoCanvas.height = cameraPreview.videoHeight;
    ctx.drawImage(cameraPreview, 0, 0);
    
    const dataUrl = photoCanvas.toDataURL('image/jpeg');
    sendImageForDetection(dataUrl);
});

// 初始化视频流
async function initVideo() {
    try {
        videoStream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: 'user', width: 640, height: 480 }
        });
        videoStreamEl.srcObject = videoStream;
    } catch (error) {
        alert('无法访问摄像头: ' + error.message);
        console.error(error);
    }
}

// 开始视频检测
startVideoBtn.addEventListener('click', () => {
    startVideoBtn.style.display = 'none';
    stopVideoBtn.style.display = 'inline-flex';
    
    // 使用递归方式代替setInterval，确保前一帧处理完再发送下一帧
    const detectFrame = async () => {
        if (!isDetecting) return; // 如果已停止，不再继续
        
        const ctx = videoCanvas.getContext('2d');
        videoCanvas.width = videoStreamEl.videoWidth;
        videoCanvas.height = videoStreamEl.videoHeight;
        ctx.drawImage(videoStreamEl, 0, 0);
        
        const dataUrl = videoCanvas.toDataURL('image/jpeg', 0.8);
        await sendVideoFrameForDetection(dataUrl);
        
        // 检测完成后，等待200ms再发送下一帧（约5 FPS）
        if (isDetecting) {
            videoInterval = setTimeout(detectFrame, 200);
        }
    };
    
    isDetecting = true;
    detectFrame();
});

// 停止视频检测
stopVideoBtn.addEventListener('click', () => {
    isDetecting = false; // 停止检测标志
    
    if (videoInterval) {
        clearTimeout(videoInterval);
        videoInterval = null;
    }
    
    // 停止摄像头流
    if (videoStream) {
        videoStream.getTracks().forEach(track => track.stop());
        videoStream = null;
    }
    
    startVideoBtn.style.display = 'inline-flex';
    stopVideoBtn.style.display = 'none';
    resultContainer.style.display = 'none';
    
    // 重新初始化摄像头，准备下次使用
    initVideo();
});

// 发送图片进行检测
async function sendImageForDetection(dataUrl) {
    showLoading();

    try {
        // 将 data URL 转为 Blob，以 multipart/form-data 上传
        const res = await fetch(dataUrl);
        const blob = await res.blob();
        const formData = new FormData();
        formData.append('image', blob, 'capture.jpg');

        const response = await fetch('http://localhost:5000/api/detect/image', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.success) {
            showResult(data.image, data.detections);
        } else {
            alert('检测失败: ' + data.error);
        }
    } catch (error) {
        alert('网络错误: ' + error.message);
        console.error(error);
    } finally {
        hideLoading();
    }
}

// 发送视频帧进行检测
async function sendVideoFrameForDetection(dataUrl) {
    try {
        const response = await fetch('http://localhost:5000/api/detect/video', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ frame: dataUrl })
        });
        
        const data = await response.json();
        
        if (data.success && isDetecting) {
            showResult(data.image, data.detections);
        }
    } catch (error) {
        console.error('Video detection error:', error);
    }
}

// 显示结果
function showResult(imageUrl, detections) {
    resultImage.src = imageUrl;
    
    // 统计各类别数量
    const counts = {
        'with_mask': 0,
        'without_mask': 0,
        'mask_weared_incorrect': 0
    };
    
    detections.forEach(det => {
        counts[det.class]++;
    });
    
    // 生成统计卡片
    const labels = {
        'with_mask': '戴口罩',
        'without_mask': '未戴口罩',
        'mask_weared_incorrect': '戴口罩不正确'
    };
    
    resultStats.innerHTML = Object.entries(counts).map(([cls, count]) => `
        <div class="stat-card ${cls}">
            <h3>${labels[cls]}</h3>
            <div class="value">${count}</div>
        </div>
    `).join('');
    
    resultContainer.style.display = 'block';
}

// 显示加载动画
function showLoading() {
    loading.style.display = 'flex';
}

// 隐藏加载动画
function hideLoading() {
    loading.style.display = 'none';
}

// 页面卸载时清理资源
window.addEventListener('beforeunload', () => {
    isDetecting = false; // 停止检测标志
    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
    }
    if (videoStream) {
        videoStream.getTracks().forEach(track => track.stop());
    }
    if (videoInterval) {
        clearTimeout(videoInterval);
    }
});

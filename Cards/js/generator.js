/**
 * 卡片生成器功能
 * 处理表单、预览、卡片生成
 */

// 配置数据
const cardConfig = {
    type: 'greeting',
    title: '',
    subtitle: '',
    message: '',
    signature: '',
    images: [],
    video: null,
    music: '',
    particleEffect: 'auto',
    fontStyle: 'default'
};

// ==================== 初始化 ====================

document.addEventListener('DOMContentLoaded', () => {
    initCardTypeSelector();
    initFileUploads();
    initFormHandler();
    initRealTimePreview();

    const selectedType = sessionStorage.getItem('selectedCardType');
    if (selectedType) {
        selectCardType(selectedType);
        sessionStorage.removeItem('selectedCardType');
    }
});

// ==================== 卡片类型选择 ====================

function initCardTypeSelector() {
    const options = document.querySelectorAll('.type-option');
    options.forEach(option => {
        option.addEventListener('click', () => {
            selectCardType(option.dataset.type);
        });
    });
}

function selectCardType(type) {
    cardConfig.type = type;
    document.querySelectorAll('.type-option').forEach(opt => {
        opt.classList.toggle('selected', opt.dataset.type === type);
    });
    updateDefaultContent(type);
}

function updateDefaultContent(type) {
    const defaults = {
        greeting: {
            title: '生日快乐',
            subtitle: '祝你生日快乐',
            message: '愿你的每一天都充满阳光与温暖，\n愿你的每一个梦想都能开花结果。\n在这特别的日子里，\n送上我最真挚的祝福！',
            signature: '来自朋友的祝福'
        },
        postcard: {
            title: '你好',
            subtitle: '来自远方的问候',
            message: '见信如晤，\n\n愿你在这里感受到我的思念与祝福。\n期待与你再次相见！',
            signature: '想念你的朋友'
        },
        invitation: {
            title: '诚挚邀请',
            subtitle: '期待您的光临',
            message: '尊敬的嘉宾：\n\n诚挚地邀请您参加我们的活动。\n\n时间：待定\n地点：待定\n\n您的到来将使蓬荜生辉！',
            signature: '邀请人'
        },
        memorial: {
            title: '纪念',
            subtitle: '珍藏美好时光',
            message: '时光荏苒，\n\n那些美好的记忆永远珍藏在心间。\n愿这份回忆带给你温暖与力量。',
            signature: '纪念'
        },
        business: {
            title: '您好',
            subtitle: '很高兴认识您',
            message: '我是[您的名字]，\n\n从事[行业/职业]，\n\n期待与您的交流与合作！',
            signature: '[您的联系方式]'
        }
    };

    const config = defaults[type] || defaults.greeting;
    document.getElementById('cardTitle').value = config.title;
    document.getElementById('cardSubtitle').value = config.subtitle;
    document.getElementById('cardMessage').value = config.message;
    document.getElementById('cardSignature').value = config.signature;
    updatePreview();
}

// ==================== 文件上传 ====================

function initFileUploads() {
    const imageUpload = document.getElementById('imageUpload');
    const imageInput = document.getElementById('imageInput');
    const imagePlaceholder = imageUpload.querySelector('.upload-placeholder');

    imageUpload.addEventListener('click', () => imageInput.click());
    imageInput.addEventListener('change', handleImageUpload);

    // 拖拽上传
    imageUpload.addEventListener('dragover', (e) => {
        e.preventDefault();
        imagePlaceholder.style.borderColor = 'var(--primary-color)';
        imagePlaceholder.style.background = '#f8f9ff';
    });

    imageUpload.addEventListener('dragleave', (e) => {
        e.preventDefault();
        imagePlaceholder.style.borderColor = '#ddd';
        imagePlaceholder.style.background = '';
    });

    imageUpload.addEventListener('drop', (e) => {
        e.preventDefault();
        imagePlaceholder.style.borderColor = '#ddd';
        imagePlaceholder.style.background = '';
        handleImageDrop(e.dataTransfer.files);
    });

    const videoUpload = document.getElementById('videoUpload');
    const videoInput = document.getElementById('videoInput');
    const videoPlaceholder = videoUpload.querySelector('.upload-placeholder');

    videoUpload.addEventListener('click', () => videoInput.click());
    videoInput.addEventListener('change', handleVideoUpload);

    // 拖拽上传
    videoUpload.addEventListener('dragover', (e) => {
        e.preventDefault();
        videoPlaceholder.style.borderColor = 'var(--primary-color)';
        videoPlaceholder.style.background = '#f8f9ff';
    });

    videoUpload.addEventListener('dragleave', (e) => {
        e.preventDefault();
        videoPlaceholder.style.borderColor = '#ddd';
        videoPlaceholder.style.background = '';
    });

    videoUpload.addEventListener('drop', (e) => {
        e.preventDefault();
        videoPlaceholder.style.borderColor = '#ddd';
        videoPlaceholder.style.background = '';
        handleVideoDrop(e.dataTransfer.files);
    });
}

function handleImageUpload(e) {
    handleImageDrop(e.target.files);
}

function handleImageDrop(files) {
    const preview = document.getElementById('imagePreview');
    Array.from(files).forEach(file => {
        if (!file.type.startsWith('image/')) return;
        const reader = new FileReader();
        reader.onload = (e) => {
            const dataUrl = e.target.result;
            cardConfig.images.push(dataUrl);
            const item = document.createElement('div');
            item.className = 'preview-item';
            item.innerHTML = `<img src="${dataUrl}" alt="预览"><button type="button" class="remove-btn" onclick="removeImage(${cardConfig.images.length - 1})">close</button>`;
            preview.appendChild(item);
        };
        reader.readAsDataURL(file);
    });
}

function removeImage(index) {
    cardConfig.images.splice(index, 1);
    updateImagePreview();
}

function updateImagePreview() {
    const preview = document.getElementById('imagePreview');
    preview.innerHTML = '';
    cardConfig.images.forEach((dataUrl, index) => {
        const item = document.createElement('div');
        item.className = 'preview-item';
        item.innerHTML = `<img src="${dataUrl}" alt="预览"><button type="button" class="remove-btn" onclick="removeImage(${index})">close</button>`;
        preview.appendChild(item);
    });
}

function handleVideoUpload(e) {
    handleVideoDrop(e.target.files);
}

function handleVideoDrop(files) {
    const file = files[0];
    if (!file || !file.type.startsWith('video/')) return;
    const reader = new FileReader();
    reader.onload = (e) => {
        cardConfig.video = e.target.result;
        updateVideoPreview();
    };
    reader.readAsDataURL(file);
}

function updateVideoPreview() {
    const preview = document.getElementById('videoPreview');
    preview.innerHTML = '';
    if (cardConfig.video) {
        const item = document.createElement('div');
        item.className = 'preview-item';
        item.style.aspectRatio = '16/9';
        item.innerHTML = `<video src="${cardConfig.video}" controls></video><button type="button" class="remove-btn" onclick="removeVideo()">close</button>`;
        preview.appendChild(item);
    }
}

function removeVideo() {
    cardConfig.video = null;
    updateVideoPreview();
}

// ==================== 表单处理 ====================

function initFormHandler() {
    const form = document.getElementById('cardForm');
    form.addEventListener('submit', handleFormSubmit);
}

function handleFormSubmit(e) {
    e.preventDefault();
    cardConfig.title = document.getElementById('cardTitle').value;
    cardConfig.subtitle = document.getElementById('cardSubtitle').value;
    cardConfig.message = document.getElementById('cardMessage').value;
    cardConfig.signature = document.getElementById('cardSignature').value;
    cardConfig.music = document.getElementById('musicSelect').value;
    cardConfig.particleEffect = document.getElementById('particleSelect').value;
    cardConfig.fontStyle = document.getElementById('fontSelect').value;
    showLoading();
    setTimeout(() => generateCard(), 1500);
}

// ==================== 实时预览 ====================

function initRealTimePreview() {
    const inputs = document.querySelectorAll('#cardForm input:not([type=file]), #cardForm textarea, #cardForm select');
    inputs.forEach(input => {
        input.addEventListener('input', updatePreview);
    });
}

function updatePreview() {
    const preview = document.getElementById('previewContent');
    const type = cardConfig.type;
    const title = document.getElementById('cardTitle').value || '卡片标题';
    const subtitle = document.getElementById('cardSubtitle').value || '';
    const message = document.getElementById('cardMessage').value;
    const signature = document.getElementById('cardSignature').value;
    const particleEffect = document.getElementById('particleSelect')?.value || 'auto';
    const fontStyle = document.getElementById('fontSelect')?.value || 'default';
    const colors = {
        greeting: ['#f093fb', '#f5576c'],
        postcard: ['#4facfe', '#00f2fe'],
        invitation: ['#a8edea', '#fed6e3'],
        memorial: ['#d299c2', '#fef9d7'],
        business: ['#667eea', '#764ba2']
    };
    const [c1, c2] = colors[type] || colors.greeting;

    // 效果图标映射
    const effectIcons = {
        auto: '🎆',
        fireworks: '🎆',
        snow: '❄️',
        confetti: '🎊',
        sakura: '🌸',
        geometric: '🔷',
        stars: '⭐',
        bubbles: '🫧'
    };

    const effectIcon = effectIcons[particleEffect] || '✨';

    preview.innerHTML = `
        <div style="background: linear-gradient(135deg, ${c1}, ${c2}); border-radius: 16px; padding: 30px; text-align: center; color: white; position: relative; overflow: hidden; box-shadow: 0 10px 40px rgba(0,0,0,0.2);">
            <div style="position: absolute; top: 0; left: 0; width: 100%; height: 100%; background: radial-gradient(circle at 50% 50%, rgba(255,255,255,0.1) 0%, transparent 70%); pointer-events: none;"></div>
            <div style="position: relative; z-index: 1;">
                <div style="font-size: 0.8em; opacity: 0.7; margin-bottom: 10px;">
                    ${effectIcon} ${getEffectName(particleEffect)}
                </div>
                <h2 style="font-size: 1.8em; margin-bottom: 8px; text-shadow: 0 2px 10px rgba(0,0,0,0.2);">${escapeHtml(title)}</h2>
                ${subtitle ? `<p style="opacity: 0.9; margin-bottom: 15px;">${escapeHtml(subtitle)}</p>` : ''}
                <div style="font-size: 3em; margin: 20px 0; animation: floatIcon 3s ease-in-out infinite;">${getTypeIcon(type)}</div>
                ${message ? `<p style="font-size: 0.85em; opacity: 0.8; margin-bottom: 15px; font-style: italic;">"${escapeHtml(message.substring(0, 50))}${message.length > 50 ? '...' : ''}"</p>` : ''}
                ${signature ? `<p style="font-size: 0.8em; opacity: 0.7;">— ${escapeHtml(signature)} —</p>` : ''}
                <p style="font-size: 0.9em; opacity: 0.9; margin-top: 15px;">🎨 字体: ${getFontName(fontStyle)}</p>
            </div>
            <style>
                @keyframes floatIcon {
                    0%, 100% { transform: translateY(0) scale(1); }
                    50% { transform: translateY(-10px) scale(1.05); }
                }
            </style>
        </div>
        ${cardConfig.images.length > 0 ? `
        <div style="margin-top: 15px; display: grid; grid-template-columns: repeat(auto-fill, minmax(80px, 1fr)); gap: 10px;">
            ${cardConfig.images.map((img, i) => `
                <div style="aspect-ratio: 1; border-radius: 8px; overflow: hidden; background: #f0f0f0;">
                    <img src="${img}" style="width: 100%; height: 100%; object-fit: cover;" alt="预览">
                </div>
            `).join('')}
        </div>
        ` : ''}
        ${cardConfig.video ? `
        <div style="margin-top: 15px; padding: 10px; background: #f0f0f0; border-radius: 8px; text-align: center; font-size: 0.85em; color: #666;">
            🎬 已添加视频
        </div>
        ` : ''}
    `;
}

function getEffectName(effect) {
    const names = {
        auto: '自动效果',
        fireworks: '烟花',
        snow: '雪花',
        confetti: '彩带',
        sakura: '樱花',
        geometric: '几何',
        stars: '星空',
        bubbles: '气泡'
    };
    return names[effect] || '自动效果';
}

function getFontName(font) {
    const names = {
        default: '默认字体',
        elegant: '典雅宋体',
        modern: '现代黑体',
        handwriting: '手写风格',
        artistic: '艺术字体'
    };
    return names[font] || '默认字体';
}

function getTypeIcon(type) {
    const icons = { greeting: '🎁', postcard: '🌄', invitation: '💌', memorial: '📸', business: '💼' };
    return icons[type] || '🎁';
}

// ==================== 卡片生成 ====================

function generateCard() {
    const cardHTML = createCardHTML();
    const blob = new Blob([cardHTML], { type: 'text/html' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `电子卡片_${cardConfig.title}_${Date.now()}.html`;
    a.click();
    URL.revokeObjectURL(url);
    hideLoading();
    alert('卡片生成成功！\n\n您可以：\n1. 通过电子邮件发送\n2. 作为文件附件添加\n3. 直接在浏览器中打开');
    const previewWindow = window.open('', '_blank');
    previewWindow.document.write(cardHTML);
    previewWindow.document.close();
}

function createCardHTML() {
    const colors = {
        greeting: { front: '#f093fb', back: '#f5576c', primary: '#f5576c', effect: 'fireworks' },
        postcard: { front: '#4facfe', back: '#00f2fe', primary: '#0099cc', effect: 'snow' },
        invitation: { front: '#f5af19', back: '#f12711', primary: '#d4a574', effect: 'confetti' },
        memorial: { front: '#89f7fe', back: '#66a6ff', primary: '#6c5ce7', effect: 'sakura' },
        business: { front: '#667eea', back: '#764ba2', primary: '#667eea', effect: 'geometric' }
    };
    const theme = colors[cardConfig.type] || colors.greeting;

    // 粒子效果选择
    let selectedEffect = cardConfig.particleEffect;
    if (selectedEffect === 'auto') {
        selectedEffect = theme.effect;
    }

    // 字体风格选择
    const fontFamilies = {
        default: "'Segoe UI', 'Microsoft YaHei', sans-serif",
        elegant: "'Noto Serif SC', 'Songti SC', serif",
        modern: "'Roboto', 'Helvetica Neue', sans-serif",
        handwriting: "'Caveat', 'KaiTi', cursive",
        artistic: "'Playfair Display', 'STXingkai', serif"
    };
    const selectedFont = fontFamilies[cardConfig.fontStyle] || fontFamilies.default;
    const messageLines = cardConfig.message.split('\n').map(line => escapeHtml(line)).filter(line => line.trim());
    const imagesHTML = cardConfig.images.map(img => `<div class="image-item"><img src="${img}" alt="图片"></div>`).join('');
    const videoHTML = cardConfig.video ? `<div class="video-box"><video src="${cardConfig.video}" controls></video></div>` : '';
    const musicUrls = {
        romantic: 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3',
        happy: 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3',
        elegant: 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-3.mp3',
        nostalgic: 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-4.mp3',
        business: 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-5.mp3'
    };
    const musicSrc = musicUrls[cardConfig.music] || '';

    return `<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>${escapeHtml(cardConfig.title)}</title>
    ${musicSrc ? `<audio id="bgMusic" loop><source src="${musicSrc}" type="audio/mpeg"></audio>` : ''}
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: ${selectedFont};
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            background: linear-gradient(135deg, #0a0a1a 0%, #1a1a3a 50%, #0a0a1a 100%);
            overflow: hidden;
            position: relative;
        }
        /* 卡片容器 */
        .card-wrapper {
            position: relative;
            perspective: 3000px;
        }
        /* 可折叠卡片 - 初始水平放置 */
        .card-foldable {
            width: 700px;
            height: 980px;
            position: relative;
            transform-style: preserve-3d;
            transform: rotateX(0deg) rotateY(0deg);
            transition: all 1.5s cubic-bezier(0.645, 0.045, 0.355, 1), width 0.3s cubic-bezier(0.645, 0.045, 0.355, 1);
        }
        /* 第一阶段：竖直倾斜 */
        .card-foldable.phase1 {
            transform: rotateX(60deg) rotateY(0deg);
        }
        /* 第二阶段：打开 */
        .card-foldable.phase2 {
            width: 1400px;
        }
        /* 左页 - 初始完全隐藏，向右移动 */
        .page-left {
            position: absolute;
            left: -700px;
            top: 0;
            width: 700px;
            height: 100%;
            transform: rotateY(0deg);
            opacity: 0;
            visibility: hidden;
            transition: all 0.3s cubic-bezier(0.645, 0.045, 0.355, 1);
            z-index: 1;
        }
        .card-foldable.phase2 .page-left {
            left: 0;
            opacity: 1;
            visibility: visible;
        }
        .page-left .page-front {
            position: absolute;
            width: 100%;
            height: 100%;
            backface-visibility: hidden;
            overflow: hidden;
            background: linear-gradient(135deg, rgba(255, 236, 210, 0.98), rgba(252, 182, 159, 0.98));
            border-radius: 25px 0 0 25px;
            box-shadow: -5px 0 30px rgba(0, 0, 0, 0.3);
        }
        .page-left .page-back {
            position: absolute;
            width: 100%;
            height: 100%;
            backface-visibility: hidden;
            transform: rotateY(180deg);
            background: linear-gradient(135deg, ${theme.front}, ${theme.back});
            border-radius: 25px 0 0 25px;
        }
        /* 右页 - 封面 */
        .page-right {
            position: absolute;
            right: 0;
            top: 0;
            width: 700px;
            height: 100%;
            transform-origin: center center;
            transform-style: preserve-3d;
            transition: transform 0.3s cubic-bezier(0.645, 0.045, 0.355, 1);
            z-index: 5;
            cursor: pointer;
        }
        .card-foldable.phase2 .page-right {
            transform: rotateY(180deg);
        }
        .page-right .page-front {
            position: absolute;
            width: 100%;
            height: 100%;
            backface-visibility: hidden;
            background: linear-gradient(135deg, ${theme.front} 0%, ${theme.back} 100%);
            border-radius: 0 25px 25px 0;
            box-shadow: 5px 0 30px rgba(0, 0, 0, 0.3);
        }
        .page-right .page-back {
            position: absolute;
            width: 100%;
            height: 100%;
            backface-visibility: hidden;
            transform: rotateY(180deg);
            background: linear-gradient(135deg, rgba(255, 236, 210, 0.98), rgba(252, 182, 159, 0.98));
            border-radius: 0 25px 25px 0;
        }
        /* 粒子画布 - 从卡片中飘出 */
        #particleCanvas {
            position: fixed;
            top: 0;
            left: 50%;
            transform: translateX(-50%);
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 0;
        }
        /* 封面内容 */
        .cover-content {
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            padding: 60px;
            text-align: center;
            color: white;
            position: relative;
        }
        .cover-content::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background:
                radial-gradient(circle at 30% 20%, rgba(255, 255, 255, 0.1) 0%, transparent 50%),
                radial-gradient(circle at 70% 80%, rgba(255, 255, 255, 0.1) 0%, transparent 50%);
        }
        .card-title-cover {
            font-size: 3em;
            font-weight: 300;
            letter-spacing: 8px;
            margin-bottom: 20px;
            text-shadow: 0 0 30px rgba(255, 255, 255, 0.8), 0 0 60px rgba(255, 255, 255, 0.6);
            animation: titleGlow 3s ease-in-out infinite;
        }
        @keyframes titleGlow {
            0%, 100% { text-shadow: 0 0 30px rgba(255, 255, 255, 0.8), 0 0 60px rgba(255, 255, 255, 0.6); }
            50% { text-shadow: 0 0 50px rgba(255, 255, 255, 1), 0 0 100px rgba(255, 255, 255, 0.8); }
        }
        .card-subtitle-cover {
            font-size: 1.4em;
            opacity: 0.95;
            margin-bottom: 40px;
            letter-spacing: 4px;
        }
        .center-icon-cover {
            font-size: 9em;
            margin: 40px 0;
            animation: iconFloat 4s ease-in-out infinite;
            filter: drop-shadow(0 20px 40px rgba(0, 0, 0, 0.5));
        }
        @keyframes iconFloat {
            0%, 100% { transform: translateY(0) scale(1); }
            50% { transform: translateY(-30px) scale(1.05); }
        }
        .open-hint {
            font-size: 1.1em;
            opacity: 0.9;
            margin-top: 40px;
            letter-spacing: 2px;
            animation: hintPulse 2s ease-in-out infinite;
        }
        @keyframes hintPulse {
            0%, 100% { opacity: 0.9; transform: scale(1); }
            50% { opacity: 0.6; transform: scale(0.98); }
        }
        /* 内容区域 */
        .content-wrapper {
            height: 100%;
            overflow-y: auto;
            overflow-x: hidden;
            padding: 40px;
            position: relative;
            z-index: 2;
            -webkit-overflow-scrolling: touch;
        }
        .content-wrapper::-webkit-scrollbar {
            width: 6px;
        }
        .content-wrapper::-webkit-scrollbar-track {
            background: rgba(0, 0, 0, 0.05);
            border-radius: 3px;
        }
        .content-wrapper::-webkit-scrollbar-thumb {
            background: rgba(0, 0, 0, 0.2);
            border-radius: 3px;
        }
        .content-wrapper::-webkit-scrollbar-thumb:hover {
            background: rgba(0, 0, 0, 0.3);
        }
        .content-inner {
            opacity: 0;
            transition: opacity 0.8s ease 0.5s;
        }
        .card-foldable.phase2 .content-inner {
            opacity: 1;
        }
        .close-btn {
            position: absolute;
            top: 15px;
            right: 15px;
            width: 40px;
            height: 40px;
            background: rgba(255, 255, 255, 0.9);
            backdrop-filter: blur(10px);
            border-radius: 50%;
            display: flex;
            justify-content: center;
            align-items: center;
            cursor: pointer;
            font-size: 1.2em;
            transition: all 0.3s ease;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
            z-index: 100;
        }
        .close-btn:hover {
            transform: rotate(90deg) scale(1.1);
        }
        .content-section {
            margin-bottom: 20px;
            animation: slideInUp 0.6s ease-out forwards;
            opacity: 0;
        }
        .content-section:nth-child(2) { animation-delay: 0.1s; }
        .content-section:nth-child(3) { animation-delay: 0.2s; }
        .content-section:nth-child(4) { animation-delay: 0.3s; }
        @keyframes slideInUp {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        /* 消息框 */
        .message-box {
            background: rgba(255, 255, 255, 0.95);
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.12);
            position: relative;
            overflow: hidden;
        }
        .message-box::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            border: 2px solid transparent;
            border-image: linear-gradient(135deg, #ffd700, #ff6b6b, #4ecdc4, #ffd700) 1;
            border-radius: 15px;
            pointer-events: none;
        }
        .message-box h3 {
            font-size: 1.4em;
            margin-bottom: 15px;
            text-align: center;
            background: linear-gradient(135deg, ${theme.primary}, ${theme.primary});
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            font-weight: 600;
        }
        .message-box p {
            line-height: 2;
            margin-bottom: 8px;
            font-size: 1em;
            color: #2d3436;
            text-indent: 2em;
        }
        /* 图片展示 */
        .image-showcase {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 12px;
        }
        .image-item {
            aspect-ratio: 1;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.15);
            transition: all 0.3s ease;
            cursor: pointer;
        }
        .image-item:hover {
            transform: translateY(-3px) scale(1.02);
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.2);
        }
        .image-item img { width: 100%; height: 100%; object-fit: cover; }
        /* 视频 */
        .video-box {
            width: 100%;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.15);
        }
        .video-box video { width: 100%; display: block; }
        /* 签名 */
        .signature {
            text-align: center;
            padding: 15px;
            margin-top: 10px;
        }
        .signature p {
            font-style: italic;
            font-size: 1em;
            color: #555;
            opacity: 0.8;
        }
        /* 左页装饰（封面背面） */
        .left-page-decor {
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            color: white;
            text-align: center;
            padding: 60px;
        }
        .left-page-decor::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background:
                radial-gradient(circle at 50% 30%, rgba(255, 255, 255, 0.1) 0%, transparent 50%),
                radial-gradient(circle at 50% 70%, rgba(255, 255, 255, 0.05) 0%, transparent 50%);
        }
        .decor-icon {
            font-size: 8em;
            opacity: 0.4;
            margin-bottom: 30px;
        }
        /* 左页背面装饰 */
        .left-back-decor {
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            color: white;
            text-align: center;
            padding: 60px;
        }
        .left-back-decor .decor-icon {
            font-size: 8em;
            margin-bottom: 20px;
        }
        /* 右页背面装饰 */
        .right-back-decor {
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            color: #666;
            text-align: center;
            padding: 60px;
        }
        .right-back-decor .decor-icon {
            font-size: 6em;
            margin-bottom: 20px;
        }
        /* 音乐按钮 */
        .music-btn {
            position: fixed;
            top: 30px;
            right: 30px;
            width: 55px;
            height: 55px;
            background: linear-gradient(135deg, rgba(255, 255, 255, 0.2), rgba(255, 255, 255, 0.1));
            backdrop-filter: blur(15px);
            border-radius: 50%;
            border: 2px solid rgba(255, 255, 255, 0.4);
            cursor: pointer;
            display: flex;
            justify-content: center;
            align-items: center;
            z-index: 1000;
            transition: all 0.4s ease;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.3);
        }
        .music-btn:hover { transform: scale(1.1) rotate(15deg); }
        .music-btn.playing { animation: musicPlaying 2s ease-in-out infinite; }
        .music-icon { font-size: 24px; color: white; }
        @keyframes musicPlaying {
            0%, 100% { box-shadow: 0 8px 25px rgba(0, 0, 0, 0.3); }
            50% { box-shadow: 0 8px 35px rgba(255, 107, 157, 0.5); }
        }
        @media (max-width: 1500px) {
            .card-wrapper { transform: scale(0.9); }
        }
        @media (max-width: 1100px) {
            .card-wrapper { transform: scale(0.7); }
        }
        @media (max-width: 700px) {
            .card-wrapper { transform: scale(0.5); }
        }
    </style>
</head>
<body>
    <canvas id="particleCanvas"></canvas>
    ${musicSrc ? `
    <div class="music-btn" id="musicBtn" onclick="toggleMusic()">
        <span class="music-icon">🎵</span>
    </div>
    ` : ''}
    <div class="card-wrapper">
        <div class="card-foldable" id="cardFoldable">
            <!-- 左页 - 初始隐藏，打开后展开到左侧 -->
            <div class="page-left">
                <div class="page-front">
                    <div class="content-wrapper">
                        <div class="content-inner">
                            ${messageLines.length ? `
                            <div class="content-section">
                                <div class="message-box">
                                    <h3>祝福语</h3>
                                    ${messageLines.map(line => `<p>${line}</p>`).join('')}
                                </div>
                            </div>
                            ` : ''}
                            ${cardConfig.images.length ? `
                            <div class="content-section">
                                <div class="image-showcase">
                                    ${imagesHTML}
                                </div>
                            </div>
                            ` : ''}
                            ${videoHTML}
                            ${cardConfig.signature ? `
                            <div class="content-section signature">
                                <p>— ${escapeHtml(cardConfig.signature)} —</p>
                            </div>
                            ` : ''}
                        </div>
                    </div>
                </div>
                <div class="page-back">
                    <div class="left-back-decor">
                        <div class="decor-icon">🌟</div>
                        <p style="font-size: 1.3em;">美好祝福</p>
                    </div>
                </div>
            </div>
            <!-- 右页 - 封面，点击后向左翻转 -->
            <div class="page-right" onclick="openCard()">
                <div class="page-front">
                    <div class="cover-content">
                        <h1 class="card-title-cover">${escapeHtml(cardConfig.title)}</h1>
                        ${cardConfig.subtitle ? `<p class="card-subtitle-cover">${escapeHtml(cardConfig.subtitle)}</p>` : ''}
                        <div class="center-icon-cover">${getTypeIcon(cardConfig.type)}</div>
                        <p class="open-hint">点击打开卡片</p>
                    </div>
                </div>
                <div class="page-back">
                    <div class="content-wrapper">
                        <div class="close-btn" onclick="event.stopPropagation(); closeCard()">✕</div>
                        <div class="right-back-decor">
                            <div class="decor-icon">💝</div>
                            <p style="font-size: 1.3em;">查看左侧内容</p>
                            <p style="margin-top: 15px; font-size: 0.9em; opacity: 0.7;">关闭卡片返回封面</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <script>
        // 粒子系统 - 从卡片中飘出
        const canvas = document.getElementById('particleCanvas');
        const ctx = canvas.getContext('2d');
        let particles = [];
        let animationId;
        let isCardOpen = false;

        // 设置画布尺寸为全屏
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
        window.addEventListener('resize', () => {
            canvas.width = window.innerWidth;
            canvas.height = window.innerHeight;
        });

        // 粒子类型
        const particleType = '${selectedEffect}';

        class Particle {
            constructor() {
                this.reset();
            }
            reset() {
                // 粒子从卡片中心产生
                const centerX = window.innerWidth / 2;
                const centerY = window.innerHeight / 2;
                this.x = centerX + (Math.random() - 0.5) * 700;
                this.y = centerY + (Math.random() - 0.5) * 980;
                this.size = Math.random() * 4 + 2;
                this.speedY = Math.random() * 2 + 1;
                this.speedX = (Math.random() - 0.5) * 1;
                this.opacity = Math.random() * 0.7 + 0.3;
                this.rotation = Math.random() * 360;
                this.rotationSpeed = (Math.random() - 0.5) * 2;
                this.color = this.getColor();
                this.shape = this.getShape();
            }
            getShape() {
                const shapes = {
                    fireworks: 'circle',
                    snow: 'snowflake',
                    confetti: 'rect',
                    sakura: 'petal',
                    geometric: 'triangle',
                    stars: 'star',
                    bubbles: 'circle'
                };
                return shapes[particleType] || 'circle';
            }
            getColor() {
                const colors = {
                    fireworks: ['#ff6b6b', '#ffd93d', '#4ecdc4', '#a855f7', '#f093fb'],
                    snow: ['#ffffff', '#e0e7ff', '#c7d2fe', '#fff'],
                    confetti: ['#ff6b6b', '#ffd93d', '#4ecdc4', '#a855f7', '#f093fb', '#00d4aa'],
                    sakura: ['#ffb7c5', '#ffd1dc', '#ffc0cb', '#fff'],
                    geometric: ['#667eea', '#764ba2', '#f093fb', '#ffd93d'],
                    stars: ['#ffffff', '#fffacd', '#ffd700', '#ffff00'],
                    bubbles: ['rgba(255,255,255,0.4)', 'rgba(173,216,230,0.5)', 'rgba(135,206,250,0.4)']
                };
                const colorSet = colors[particleType] || colors.fireworks;
                return colorSet[Math.floor(Math.random() * colorSet.length)];
            }
            update() {
                this.y -= this.speedY;  // 向上飘
                this.x += this.speedX;
                this.rotation += this.rotationSpeed;

                // 超出屏幕顶部后重置
                if (this.y < -50) {
                    if (isCardOpen) {
                        this.reset();
                    }
                }
            }
            draw() {
                ctx.save();
                ctx.globalAlpha = this.opacity;
                ctx.fillStyle = this.color;
                ctx.translate(this.x, this.y);
                ctx.rotate(this.rotation * Math.PI / 180);

                switch(this.shape) {
                    case 'circle':
                        ctx.beginPath();
                        ctx.arc(0, 0, this.size, 0, Math.PI * 2);
                        ctx.fill();
                        break;
                    case 'snowflake':
                        this.drawSnowflake();
                        break;
                    case 'rect':
                        ctx.fillRect(-this.size, -this.size/2, this.size * 2, this.size);
                        break;
                    case 'petal':
                        this.drawPetal();
                        break;
                    case 'triangle':
                        this.drawTriangle();
                        break;
                    case 'star':
                        this.drawStar();
                        break;
                }
                ctx.restore();
            }
            drawSnowflake() {
                ctx.strokeStyle = this.color;
                ctx.lineWidth = 1.5;
                for (let i = 0; i < 6; i++) {
                    ctx.beginPath();
                    ctx.moveTo(0, 0);
                    ctx.lineTo(0, -this.size * 2);
                    ctx.stroke();
                    ctx.rotate(Math.PI / 3);
                }
            }
            drawPetal() {
                ctx.beginPath();
                ctx.moveTo(0, 0);
                ctx.bezierCurveTo(this.size, -this.size, this.size * 2, -this.size/2, this.size * 2, 0);
                ctx.bezierCurveTo(this.size * 2, this.size/2, this.size, this.size, 0, 0);
                ctx.fill();
            }
            drawTriangle() {
                ctx.beginPath();
                ctx.moveTo(0, -this.size * 1.5);
                ctx.lineTo(-this.size, this.size);
                ctx.lineTo(this.size, this.size);
                ctx.closePath();
                ctx.fill();
            }
            drawStar() {
                const spikes = 5;
                const outerRadius = this.size * 1.5;
                const innerRadius = this.size * 0.6;
                let rot = Math.PI / 2 * 3;
                let step = Math.PI / spikes;

                ctx.beginPath();
                ctx.moveTo(0, -outerRadius);
                for (let i = 0; i < spikes; i++) {
                    let x = Math.cos(rot) * outerRadius;
                    let y = Math.sin(rot) * outerRadius;
                    ctx.lineTo(x, y);
                    rot += step;

                    x = Math.cos(rot) * innerRadius;
                    y = Math.sin(rot) * innerRadius;
                    ctx.lineTo(x, y);
                    rot += step;
                }
                ctx.closePath();
                ctx.fill();
            }
        }

        // 动画循环
        function animate() {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            particles.forEach(p => {
                if (isCardOpen) {
                    p.update();
                    p.draw();
                }
            });
            animationId = requestAnimationFrame(animate);
        }
        animate();

        // 卡片交互
        var cardFoldable = document.getElementById('cardFoldable');
        var isOpen = false;
        ${musicSrc ? `
        var music = document.getElementById('bgMusic');
        var musicBtn = document.getElementById('musicBtn');
        var isPlaying = false;
        function toggleMusic() {
            if (isPlaying) {
                music.pause();
                musicBtn.classList.remove('playing');
            } else {
                music.play().catch(function() {});
                musicBtn.classList.add('playing');
            }
            isPlaying = !isPlaying;
        }
        ` : ''}

        function openCard() {
            if (!isOpen) {
                // 第一阶段：卡片竖直倾斜
                cardFoldable.classList.add('phase1');

                // 第二阶段：打开卡片
                setTimeout(() => {
                    cardFoldable.classList.add('phase2');
                    isCardOpen = true;
                    isOpen = true;

                    // 开始产生粒子
                    const particleCount = particleType === 'stars' ? 100 :
                                         particleType === 'bubbles' ? 30 :
                                         particleType === 'fireworks' ? 70 : 50;
                    for (let i = 0; i < particleCount; i++) {
                        particles.push(new Particle());
                    }
                    ${musicSrc ? `if (!isPlaying) { setTimeout(function() { music.play().catch(function() {}); musicBtn.classList.add('playing'); isPlaying = true; }, 500); }` : ''}
                }, 1000);
            }
        }

        function closeCard() {
            cardFoldable.classList.remove('phase1', 'phase2');
            isOpen = false;
            isCardOpen = false;
            particles = [];
        }
    </script>
</body>
</html>`;
}

// ==================== 工具函数 ====================

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showLoading() {
    document.getElementById('loadingOverlay').style.display = 'flex';
}

function hideLoading() {
    document.getElementById('loadingOverlay').style.display = 'none';
}

function previewCard() {
    cardConfig.title = document.getElementById('cardTitle').value;
    cardConfig.subtitle = document.getElementById('cardSubtitle').value;
    cardConfig.message = document.getElementById('cardMessage').value;
    cardConfig.signature = document.getElementById('cardSignature').value;
    cardConfig.music = document.getElementById('musicSelect').value;
    cardConfig.particleEffect = document.getElementById('particleSelect').value;
    cardConfig.fontStyle = document.getElementById('fontSelect').value;
    const cardHTML = createCardHTML();
    const previewWindow = window.open('', '_blank');
    previewWindow.document.write(cardHTML);
    previewWindow.document.close();
}

function resetForm() {
    if (confirm('确定要重置所有内容吗？')) {
        document.getElementById('cardForm').reset();
        cardConfig.images = [];
        cardConfig.video = null;
        cardConfig.particleEffect = 'auto';
        cardConfig.fontStyle = 'default';
        updateImagePreview();
        updateVideoPreview();
        updatePreview();
        selectCardType('greeting');
    }
}

// 导出
window.selectCardType = selectCardType;
window.removeImage = removeImage;
window.removeVideo = removeVideo;
window.previewCard = previewCard;
window.resetForm = resetForm;

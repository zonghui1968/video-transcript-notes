// ==================== 电子卡片主程序 ====================

class ElectronicCard {
    constructor() {
        this.card = document.getElementById('card');
        this.cardContainer = document.getElementById('cardContainer');
        this.closeBtn = document.getElementById('closeBtn');
        this.musicControl = document.getElementById('musicControl');
        this.burstContainer = document.getElementById('burstContainer');
        this.canvas = document.getElementById('particles');
        this.ctx = this.canvas.getContext('2d');
        this.particles = [];
        this.isPlaying = false;

        this.init();
    }

    init() {
        this.setupCanvas();
        this.createParticles();
        this.bindEvents();
        this.animateParticles();
    }

    // ==================== 画布设置 ====================
    setupCanvas() {
        this.resizeCanvas();
        window.addEventListener('resize', () => this.resizeCanvas());
    }

    resizeCanvas() {
        this.canvas.width = window.innerWidth;
        this.canvas.height = window.innerHeight;
    }

    // ==================== 粒子系统 ====================
    createParticles() {
        const particleCount = 80;
        for (let i = 0; i < particleCount; i++) {
            this.particles.push({
                x: Math.random() * this.canvas.width,
                y: Math.random() * this.canvas.height,
                size: Math.random() * 3 + 1,
                speedX: Math.random() * 0.5 - 0.25,
                speedY: Math.random() * 0.5 - 0.25,
                opacity: Math.random() * 0.5 + 0.2,
                hue: Math.random() * 60 + 30
            });
        }
    }

    animateParticles() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

        this.particles.forEach(particle => {
            particle.x += particle.speedX;
            particle.y += particle.speedY;

            if (particle.x < 0) particle.x = this.canvas.width;
            if (particle.x > this.canvas.width) particle.x = 0;
            if (particle.y < 0) particle.y = this.canvas.height;
            if (particle.y > this.canvas.height) particle.y = 0;

            this.ctx.beginPath();
            this.ctx.arc(particle.x, particle.y, particle.size, 0, Math.PI * 2);
            this.ctx.fillStyle = `hsla(${particle.hue}, 100%, 70%, ${particle.opacity})`;
            this.ctx.fill();

            this.ctx.beginPath();
            this.ctx.arc(particle.x, particle.y, particle.size * 2, 0, Math.PI * 2);
            this.ctx.fillStyle = `hsla(${particle.hue}, 100%, 70%, ${particle.opacity * 0.3})`;
            this.ctx.fill();
        });

        requestAnimationFrame(() => this.animateParticles());
    }

    // ==================== 事件绑定 ====================
    bindEvents() {
        this.card.addEventListener('click', (e) => {
            if (!this.card.classList.contains('open')) {
                this.openCard(e);
            }
        });

        this.closeBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            this.closeCard();
        });

        this.musicControl.addEventListener('click', () => this.toggleMusic());
    }

    // ==================== 卡片操作 ====================
    openCard(event) {
        this.createBurstEffect(event.clientX, event.clientY);

        setTimeout(() => {
            this.card.classList.add('open');
            this.card.classList.add('burst');
        }, 100);

        setTimeout(() => {
            this.playMusic();
        }, 300);
    }

    closeCard() {
        this.card.classList.remove('open');
        this.card.classList.remove('burst');
    }

    // ==================== 爆炸效果 ====================
    createBurstEffect(x, y) {
        const colors = ['#ff6b9d', '#ffd93d', '#6bcf7f', '#4ecdc4', '#a855f7', '#f093fb'];
        const particleCount = 40;

        for (let i = 0; i < particleCount; i++) {
            const particle = document.createElement('div');
            particle.className = 'burst-particle';

            const angle = (Math.PI * 2 * i) / particleCount;
            const velocity = 100 + Math.random() * 150;
            const size = 5 + Math.random() * 15;

            particle.style.cssText = `
                width: ${size}px;
                height: ${size}px;
                background: ${colors[Math.floor(Math.random() * colors.length)]};
                --tx: ${Math.cos(angle) * velocity}px;
                --ty: ${Math.sin(angle) * velocity}px;
                box-shadow: 0 0 ${size}px ${colors[Math.floor(Math.random() * colors.length)]};
            `;

            this.burstContainer.appendChild(particle);
            setTimeout(() => particle.remove(), 1000);
        }
    }

    // ==================== 音乐控制 ====================
    toggleMusic() {
        if (this.isPlaying) {
            this.pauseMusic();
        } else {
            this.playMusic();
        }
    }

    playMusic() {
        this.musicControl.classList.add('playing');
        this.isPlaying = true;
        console.log('音乐播放中...');
    }

    pauseMusic() {
        this.musicControl.classList.remove('playing');
        this.isPlaying = false;
        console.log('音乐已暂停');
    }
}

// ==================== 内容配置 ====================

class CardContent {
    constructor() {
        this.defaultContent = {
            title: '致特别的你',
            subtitle: '一份特别的礼物',
            greeting: [
                '愿你的每一天都充满阳光与温暖，',
                '愿你的每一个梦想都能开花结果。',
                '在这特别的日子里，',
                '送上我最真挚的祝福！'
            ],
            signature: '来自朋友的祝福'
        };
    }

    // 安全地创建文本节点
    safeSetText(element, text) {
        element.textContent = '';
        element.appendChild(document.createTextNode(text));
    }

    // 自定义卡片内容（使用安全的 DOM 操作）
    setContent(config) {
        const titleEl = document.querySelector('.card-title');
        const subtitleEl = document.querySelector('.card-subtitle');
        const greetingEl = document.querySelector('.greeting-text');
        const signatureEl = document.querySelector('.signature p');

        if (config.title) this.safeSetText(titleEl, config.title);
        if (config.subtitle) this.safeSetText(subtitleEl, config.subtitle);
        if (config.signature) this.safeSetText(signatureEl, `— ${config.signature} —`);

        if (config.greeting && Array.isArray(config.greeting)) {
            greetingEl.innerHTML = '';

            const h2 = document.createElement('h2');
            this.safeSetText(h2, config.greetingTitle || '祝福语');
            greetingEl.appendChild(h2);

            config.greeting.forEach(line => {
                const p = document.createElement('p');
                this.safeSetText(p, line);
                greetingEl.appendChild(p);
            });
        }
    }

    // 添加图片
    addImage(index, src) {
        const galleryItem = document.querySelectorAll('.gallery-item')[index];
        if (galleryItem) {
            const img = document.createElement('img');
            img.src = src;
            img.alt = '图片';
            img.style.cssText = 'width:100%;height:100%;object-fit:cover;border-radius:15px;';
            galleryItem.innerHTML = '';
            galleryItem.appendChild(img);
        }
    }

    // 添加视频
    addVideo(src) {
        const videoContainer = document.querySelector('.video-container');
        if (videoContainer) {
            const video = document.createElement('video');
            video.controls = true;
            video.style.cssText = 'width:100%;border-radius:15px;box-shadow:0 5px 15px rgba(0,0,0,0.1);';

            const source = document.createElement('source');
            source.src = src;
            source.type = 'video/mp4';

            video.appendChild(source);
            const text = document.createTextNode('您的浏览器不支持视频播放。');
            video.appendChild(text);

            videoContainer.innerHTML = '';
            videoContainer.appendChild(video);
        }
    }
}

// ==================== 初始化应用 ====================

document.addEventListener('DOMContentLoaded', () => {
    const card = new ElectronicCard();
    const contentManager = new CardContent();

    document.body.style.opacity = '0';
    setTimeout(() => {
        document.body.style.transition = 'opacity 0.5s ease';
        document.body.style.opacity = '1';
    }, 100);
});

window.CardContent = CardContent;
window.ElectronicCard = ElectronicCard;

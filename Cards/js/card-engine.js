/**
 * 多功能电子卡片 - 核心引擎
 * 负责3D效果、动画、交互等核心功能
 */

class CardEngine {
    constructor(config) {
        this.config = config || {};
        this.card = null;
        this.isPlaying = false;
        this.audio = null;
        this.particles = [];
        this.canvas = null;
        this.ctx = null;

        this.init();
    }

    /**
     * 初始化卡片引擎
     */
    init() {
        this.setupElements();
        this.setupCanvas();
        this.bindEvents();
        this.startParticles();
    }

    /**
     * 设置DOM元素引用
     */
    setupElements() {
        this.card = document.getElementById('card');
        this.cardFront = document.querySelector('.card-front');
        this.cardBack = document.querySelector('.card-back');
        this.musicBtn = document.getElementById('musicBtn');
        this.closeBtn = document.getElementById('closeBtn');
    }

    /**
     * 设置Canvas背景
     */
    setupCanvas() {
        this.canvas = document.createElement('canvas');
        this.canvas.id = 'particleCanvas';
        this.canvas.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 1;
        `;
        document.body.insertBefore(this.canvas, document.body.firstChild);
        this.ctx = this.canvas.getContext('2d');

        this.resizeCanvas();
        window.addEventListener('resize', () => this.resizeCanvas());
    }

    /**
     * 调整Canvas尺寸
     */
    resizeCanvas() {
        this.canvas.width = window.innerWidth;
        this.canvas.height = window.innerHeight;
    }

    /**
     * 绑定事件
     */
    bindEvents() {
        if (this.card) {
            this.card.addEventListener('click', (e) => {
                if (!this.card.classList.contains('open')) {
                    this.openCard(e);
                }
            });
        }

        if (this.closeBtn) {
            this.closeBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                this.closeCard();
            });
        }

        if (this.musicBtn) {
            this.musicBtn.addEventListener('click', () => this.toggleMusic());
        }
    }

    /**
     * 打开卡片
     */
    openCard(event) {
        // 创建打开动画效果
        this.createBurstEffect(event);

        // 延迟后打开卡片
        setTimeout(() => {
            this.card.classList.add('open');
        }, 100);

        // 播放音乐
        setTimeout(() => {
            this.playMusic();
        }, 300);
    }

    /**
     * 关闭卡片
     */
    closeCard() {
        this.card.classList.remove('open');
    }

    /**
     * 创建爆炸效果
     */
    createBurstEffect(event) {
        const x = event.clientX;
        const y = event.clientY;
        const colors = this.getThemeColors();
        const particleCount = 50;

        for (let i = 0; i < particleCount; i++) {
            const particle = document.createElement('div');
            const angle = (Math.PI * 2 * i) / particleCount;
            const velocity = 100 + Math.random() * 200;
            const size = 4 + Math.random() * 12;
            const color = colors[Math.floor(Math.random() * colors.length)];

            particle.style.cssText = `
                position: fixed;
                left: ${x}px;
                top: ${y}px;
                width: ${size}px;
                height: ${size}px;
                background: ${color};
                border-radius: 50%;
                pointer-events: none;
                z-index: 9999;
                box-shadow: 0 0 ${size * 2}px ${color};
            `;

            document.body.appendChild(particle);

            // 动画
            const animation = particle.animate([
                {
                    transform: 'translate(-50%, -50%) scale(1)',
                    opacity: 1
                },
                {
                    transform: `translate(
                        calc(-50% + ${Math.cos(angle) * velocity}px),
                        calc(-50% + ${Math.sin(angle) * velocity}px)
                    ) scale(0)`,
                    opacity: 0
                }
            ], {
                duration: 1000,
                easing: 'cubic-bezier(0, 0.5, 0.5, 1)'
            });

            animation.onfinish = () => particle.remove();
        }
    }

    /**
     * 获取主题颜色
     */
    getThemeColors() {
        const theme = this.config.theme || 'default';
        const colorSets = {
            greeting: ['#ff6b9d', '#f093fb', '#ffd93d', '#ff6b6b'],
            postcard: ['#4facfe', '#00f2fe', '#a8edea', '#fed6e3'],
            invitation: ['#a8edea', '#fed6e3', '#d299c2', '#fef9d7'],
            memorial: ['#d299c2', '#fef9d7', '#fbc2eb', '#a6c1ee'],
            business: ['#667eea', '#764ba2', '#f093fb', '#4facfe'],
            default: ['#667eea', '#764ba2', '#f093fb', '#ffd93d']
        };
        return colorSets[theme] || colorSets.default;
    }

    /**
     * 音乐控制
     */
    toggleMusic() {
        if (this.isPlaying) {
            this.pauseMusic();
        } else {
            this.playMusic();
        }
    }

    playMusic() {
        if (this.musicBtn) {
            this.musicBtn.classList.add('playing');
        }
        this.isPlaying = true;

        // 如果有音频文件，播放它
        if (this.audio) {
            this.audio.play().catch(e => console.log('音频播放失败:', e));
        }
    }

    pauseMusic() {
        if (this.musicBtn) {
            this.musicBtn.classList.remove('playing');
        }
        this.isPlaying = false;

        if (this.audio) {
            this.audio.pause();
        }
    }

    setAudio(src) {
        this.audio = new Audio(src);
        this.audio.loop = true;
    }

    /**
     * 粒子系统
     */
    startParticles() {
        this.createParticles();
        this.animateParticles();
    }

    createParticles() {
        const count = 60;
        for (let i = 0; i < count; i++) {
            this.particles.push({
                x: Math.random() * this.canvas.width,
                y: Math.random() * this.canvas.height,
                size: Math.random() * 3 + 1,
                speedX: (Math.random() - 0.5) * 0.5,
                speedY: (Math.random() - 0.5) * 0.5,
                opacity: Math.random() * 0.5 + 0.2,
                hue: Math.random() * 60 + 30
            });
        }
    }

    animateParticles() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

        this.particles.forEach(p => {
            p.x += p.speedX;
            p.y += p.speedY;

            if (p.x < 0) p.x = this.canvas.width;
            if (p.x > this.canvas.width) p.x = 0;
            if (p.y < 0) p.y = this.canvas.height;
            if (p.y > this.canvas.height) p.y = 0;

            this.ctx.beginPath();
            this.ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
            this.ctx.fillStyle = `hsla(${p.hue}, 100%, 70%, ${p.opacity})`;
            this.ctx.fill();

            this.ctx.beginPath();
            this.ctx.arc(p.x, p.y, p.size * 2, 0, Math.PI * 2);
            this.ctx.fillStyle = `hsla(${p.hue}, 100%, 70%, ${p.opacity * 0.3})`;
            this.ctx.fill();
        });

        requestAnimationFrame(() => this.animateParticles());
    }

    /**
     * 销毁引擎
     */
    destroy() {
        if (this.audio) {
            this.audio.pause();
            this.audio = null;
        }
        if (this.canvas) {
            this.canvas.remove();
        }
    }
}

// 导出
window.CardEngine = CardEngine;

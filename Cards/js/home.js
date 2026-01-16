/**
 * 首页功能脚本
 */

/**
 * 选择卡片类型并跳转到生成器
 */
function selectCardType(type) {
    sessionStorage.setItem('selectedCardType', type);
    window.location.href = 'card-generator.html';
}

/**
 * 跳转到卡片生成器
 */
function goToGenerator() {
    window.location.href = 'card-generator.html';
}

/**
 * 查看示例卡片
 */
function viewExamples() {
    showExamplesModal();
}

/**
 * 显示示例选择模态框
 */
function showExamplesModal() {
    const modal = document.createElement('div');
    modal.className = 'examples-modal';
    modal.innerHTML = `
        <div class="modal-overlay" onclick="closeExamplesModal()"></div>
        <div class="modal-content">
            <div class="modal-header">
                <h2>示例卡片预览</h2>
                <button class="modal-close" onclick="closeExamplesModal()">close</button>
            </div>
            <div class="modal-body">
                <div class="examples-grid">
                    <div class="example-item" onclick="viewExample('greeting')">
                        <div class="example-preview greeting-preview">
                            <span>GIFT</span>
                        </div>
                        <h4>Birthday Card</h4>
                    </div>
                    <div class="example-item" onclick="viewExample('postcard')">
                        <div class="example-preview postcard-preview">
                            <span>SCENE</span>
                        </div>
                        <h4>Postcard</h4>
                    </div>
                    <div class="example-item" onclick="viewExample('invitation')">
                        <div class="example-preview invitation-preview">
                            <span>INVITE</span>
                        </div>
                        <h4>Invitation</h4>
                    </div>
                    <div class="example-item" onclick="viewExample('memorial')">
                        <div class="example-preview memorial-preview">
                            <span>MEMORY</span>
                        </div>
                        <h4>Memorial Card</h4>
                    </div>
                    <div class="example-item" onclick="viewExample('business')">
                        <div class="example-preview business-preview">
                            <span>BUSINESS</span>
                        </div>
                        <h4>Digital Card</h4>
                    </div>
                </div>
            </div>
        </div>
    `;

    // Add styles
    const style = document.createElement('style');
    style.textContent = `
        .examples-modal {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: 1000;
            animation: fadeIn 0.3s ease;
        }
        .modal-overlay {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.6);
            backdrop-filter: blur(5px);
        }
        .modal-content {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: white;
            border-radius: 20px;
            width: 90%;
            max-width: 700px;
            max-height: 80vh;
            overflow: hidden;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            animation: scaleIn 0.3s ease;
        }
        .modal-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 24px;
            border-bottom: 1px solid #e0e0e0;
        }
        .modal-header h2 {
            font-size: 1.5em;
        }
        .modal-close {
            width: 36px;
            height: 36px;
            border: none;
            background: #f0f0f0;
            border-radius: 50%;
            font-size: 1.2em;
            cursor: pointer;
            transition: all 0.2s ease;
        }
        .modal-close:hover {
            background: #e0e0e0;
        }
        .modal-body {
            padding: 24px;
            overflow-y: auto;
            max-height: calc(80vh - 80px);
        }
        .examples-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 20px;
        }
        .example-item {
            text-align: center;
            cursor: pointer;
            transition: transform 0.3s ease;
        }
        .example-item:hover {
            transform: scale(1.05);
        }
        .example-preview {
            width: 100%;
            aspect-ratio: 3/4;
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.2em;
            font-weight: bold;
            color: white;
            margin-bottom: 12px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        }
        .greeting-preview { background: linear-gradient(135deg, #f093fb, #f5576c); }
        .postcard-preview { background: linear-gradient(135deg, #4facfe, #00f2fe); }
        .invitation-preview { background: linear-gradient(135deg, #a8edea, #fed6e3); color: #333; }
        .memorial-preview { background: linear-gradient(135deg, #d299c2, #fef9d7); color: #333; }
        .business-preview { background: linear-gradient(135deg, #667eea, #764ba2); }
        .example-item h4 { font-size: 1em; }
        @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
        @keyframes scaleIn {
            from { opacity: 0; transform: translate(-50%, -50%) scale(0.9); }
            to { opacity: 1; transform: translate(-50%, -50%) scale(1); }
        }
    `;

    document.head.appendChild(style);
    document.body.appendChild(modal);

    window.closeExamplesModal = function() {
        modal.remove();
        style.remove();
    };

    window.viewExample = function(type) {
        window.closeExamplesModal();
        selectCardType(type);
    };
}

// Page initialization
document.addEventListener('DOMContentLoaded', () => {
    // Page load animation
    document.body.style.opacity = '0';
    requestAnimationFrame(() => {
        document.body.style.transition = 'opacity 0.5s ease';
        document.body.style.opacity = '1';
    });

    // Add hover effect to card types
    const typeCards = document.querySelectorAll('.type-card');
    typeCards.forEach(card => {
        card.addEventListener('mousemove', (e) => {
            const rect = card.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            const centerX = rect.width / 2;
            const centerY = rect.height / 2;
            const rotateX = (y - centerY) / 10;
            const rotateY = (centerX - x) / 10;
            card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-10px) scale(1.05)`;
        });

        card.addEventListener('mouseleave', () => {
            card.style.transform = '';
        });
    });

    console.log('Multi-function E-Card - Home loaded');
});

// Export functions
window.selectCardType = selectCardType;
window.goToGenerator = goToGenerator;
window.viewExamples = viewExamples;

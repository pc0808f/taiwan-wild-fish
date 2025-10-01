/**
 * 台灣野生魚種卡片生成器 - 主要邏輯
 */

// 全域狀態
const state = {
    allFishes: [],          // 所有魚種資料
    filteredFishes: [],     // 過濾後的魚種
    selectedFishes: new Set(), // 已選擇的魚種 ID
    currentPreviewIndex: 0,  // 當前預覽索引
    currentPhotoIndex: 0,   // 當前照片索引
    settings: {},           // 卡片設定
    zoom: 0.5,              // 預覽縮放比例（預設 50%）
    autoFit: true,          // 自動適應視窗
    panX: 0,                // 平移 X
    panY: 0,                // 平移 Y
    isDragging: false,      // 是否正在拖曳
    dragStartX: 0,          // 拖曳起始 X
    dragStartY: 0           // 拖曳起始 Y
};

// DOM 元素
const elements = {
    fishList: document.getElementById('fishList'),
    searchInput: document.getElementById('searchInput'),
    filterNative: document.getElementById('filterNative'),
    filterAlien: document.getElementById('filterAlien'),
    selectAllBtn: document.getElementById('selectAllBtn'),
    clearAllBtn: document.getElementById('clearAllBtn'),
    invertBtn: document.getElementById('invertBtn'),
    selectionCount: document.getElementById('selectionCount'),
    canvasContainer: document.getElementById('canvasContainer'),
    previewCanvas: document.getElementById('previewCanvas'),
    previewTitle: document.getElementById('previewTitle'),
    previewIndex: document.getElementById('previewIndex'),
    prevBtn: document.getElementById('prevBtn'),
    nextBtn: document.getElementById('nextBtn'),
    zoomInBtn: document.getElementById('zoomInBtn'),
    zoomOutBtn: document.getElementById('zoomOutBtn'),
    zoom100Btn: document.getElementById('zoom100Btn'),
    fitBtn: document.getElementById('fitBtn'),
    zoomLevel: document.getElementById('zoomLevel'),
    photoSelector: document.getElementById('photoSelector'),
    photoSelectGroup: document.getElementById('photoSelectGroup'),
    photoCount: document.getElementById('photoCount'),
    currentPhotoPreview: document.getElementById('currentPhotoPreview'),
    generateBtn: document.getElementById('generateBtn'),
    generateCount: document.getElementById('generateCount'),
    progressBar: document.getElementById('progressBar'),
    openOutputBtn: document.getElementById('openOutputBtn'),
    // 樣式設定元素
    titleSize: document.getElementById('titleSize'),
    titleSizeValue: document.getElementById('titleSizeValue'),
    contentSize: document.getElementById('contentSize'),
    contentSizeValue: document.getElementById('contentSizeValue'),
    qrSize: document.getElementById('qrSize'),
    qrSizeValue: document.getElementById('qrSizeValue'),
    photoScale: document.getElementById('photoScale'),
    photoScaleValue: document.getElementById('photoScaleValue')
};

/**
 * 初始化應用
 */
async function init() {
    console.log('🐟 初始化應用...');

    try {
        // 設定 Canvas 初始尺寸（固定高度 500px）
        const canvasHeight = 500;
        elements.previewCanvas.height = canvasHeight;
        elements.previewCanvas.width = Math.floor(canvasHeight * 744 / 1039); // 保持卡片比例

        // 載入預設設定
        const settingsData = await API.getSettings();
        state.settings = settingsData.data;

        // 確保 photo_scale 有預設值（臨時修復）
        if (!state.settings.photo_scale) {
            state.settings.photo_scale = 100;
        }

        // 載入魚種資料
        const fishesData = await API.getFishes();
        state.allFishes = fishesData.data;
        state.filteredFishes = [...state.allFishes];

        // 渲染魚種清單
        renderFishList();

        // 更新統計
        updateSelectionCount();

        // 綁定事件
        bindEvents();

        console.log(`✓ 載入 ${state.allFishes.length} 種魚`);
    } catch (error) {
        console.error('初始化失敗:', error);
        elements.fishList.innerHTML = '<div class="loading">載入失敗，請重新整理頁面</div>';
    }
}

/**
 * 渲染魚種清單
 */
function renderFishList() {
    if (state.filteredFishes.length === 0) {
        elements.fishList.innerHTML = '<div class="loading">沒有符合條件的魚種</div>';
        return;
    }

    elements.fishList.innerHTML = state.filteredFishes.map((fish, index) => {
        const isSelected = state.selectedFishes.has(fish.id);
        const categoryClass = fish.category === '原生種' ? 'native' : 'alien';
        const photoUrl = fish.has_photo ? API.getPhotoUrl(fish.id) : '';
        // 使用 Notion 編號，若沒有則用序號
        const displayIndex = fish.notion_number || (index + 1);

        return `
            <div class="fish-item ${isSelected ? 'selected' : ''}" data-fish-id="${fish.id}">
                <span class="fish-number">${displayIndex}</span>
                <input type="checkbox" ${isSelected ? 'checked' : ''} onclick="toggleFish('${fish.id}', event)">
                ${fish.has_photo ? `<img src="${photoUrl}" class="fish-thumbnail" onerror="this.style.display='none'">` : ''}
                <div class="fish-info">
                    <div class="fish-name">${fish.name_simple}</div>
                    <div class="fish-category ${categoryClass}">${fish.category}</div>
                </div>
            </div>
        `;
    }).join('');
}

/**
 * 切換魚種選擇
 */
function toggleFish(fishId, event) {
    event.stopPropagation();

    if (state.selectedFishes.has(fishId)) {
        state.selectedFishes.delete(fishId);
    } else {
        state.selectedFishes.add(fishId);
    }

    renderFishList();
    updateSelectionCount();
    updatePreview();
}

/**
 * 更新選擇計數
 */
function updateSelectionCount() {
    const total = state.filteredFishes.length;
    const selected = state.selectedFishes.size;

    elements.selectionCount.textContent = `已選：${selected} / ${total}`;
    elements.generateCount.textContent = selected;

    // 更新預覽索引
    if (selected > 0) {
        elements.previewIndex.textContent = `${state.currentPreviewIndex + 1}/${selected}`;
    } else {
        elements.previewIndex.textContent = '0/0';
    }
}

/**
 * 過濾魚種
 */
function filterFishes() {
    const searchText = elements.searchInput.value.toLowerCase();
    const showNative = elements.filterNative.checked;
    const showAlien = elements.filterAlien.checked;

    state.filteredFishes = state.allFishes.filter(fish => {
        // 搜尋過濾
        const matchSearch = fish.name.toLowerCase().includes(searchText) ||
                          fish.scientific_name.toLowerCase().includes(searchText);

        // 分類過濾
        const matchCategory = (fish.category === '原生種' && showNative) ||
                            (fish.category === '外來種' && showAlien);

        return matchSearch && matchCategory;
    });

    renderFishList();
    updateSelectionCount();
}

/**
 * 全選
 */
function selectAll() {
    state.filteredFishes.forEach(fish => {
        state.selectedFishes.add(fish.id);
    });
    renderFishList();
    updateSelectionCount();
}

/**
 * 清除選擇
 */
function clearAll() {
    state.selectedFishes.clear();
    renderFishList();
    updateSelectionCount();
}

/**
 * 反選
 */
function invertSelection() {
    state.filteredFishes.forEach(fish => {
        if (state.selectedFishes.has(fish.id)) {
            state.selectedFishes.delete(fish.id);
        } else {
            state.selectedFishes.add(fish.id);
        }
    });
    renderFishList();
    updateSelectionCount();
}

/**
 * 更新預覽
 */
async function updatePreview() {
    const selectedArray = Array.from(state.selectedFishes);

    if (selectedArray.length === 0) {
        elements.previewTitle.textContent = '請選擇魚種';
        elements.photoSelectGroup.style.display = 'none';
        clearCanvas();
        return;
    }

    // 確保索引在範圍內
    if (state.currentPreviewIndex >= selectedArray.length) {
        state.currentPreviewIndex = 0;
    }

    const fishId = selectedArray[state.currentPreviewIndex];
    const fish = state.allFishes.find(f => f.id === fishId);

    if (!fish) return;

    // 重置照片索引
    if (state.currentPhotoIndex >= (fish.photo_count || 1)) {
        state.currentPhotoIndex = 0;
    }

    elements.previewTitle.textContent = fish.name;
    updateSelectionCount();

    // 更新照片選擇器
    updatePhotoSelector(fish);

    // 繪製預覽卡片（簡化版）
    await drawPreviewCard(fish);

    // 首次預覽時自動適應視窗
    if (state.autoFit) {
        fitToWindow();
    }
}

/**
 * 延遲更新預覽（防抖動）
 */
let previewUpdateTimer = null;
function updatePreviewWithDelay() {
    if (previewUpdateTimer) {
        clearTimeout(previewUpdateTimer);
    }
    previewUpdateTimer = setTimeout(() => {
        updatePreview();
    }, 300); // 300ms 延遲
}

/**
 * 繪製預覽卡片（使用 API 生成真實預覽）
 */
async function drawPreviewCard(fish) {
    const canvas = elements.previewCanvas;
    const ctx = canvas.getContext('2d');

    try {
        // 使用 API 生成預覽
        console.log('🔍 DEBUG: Calling generatePreview with photo_scale =', state.settings.photo_scale);
        const previewData = await API.generatePreview(
            fish.id,
            state.settings,
            state.currentPhotoIndex
        );

        if (previewData.preview_image) {
            // 載入 Base64 圖片到 Canvas
            const img = new Image();
            img.onload = () => {
                // 保持 Canvas 預設尺寸，不改變
                // canvas.width 和 canvas.height 保持不變（500px 高度）

                // 清空並繪製（縮放圖片以符合 Canvas 尺寸）
                ctx.clearRect(0, 0, canvas.width, canvas.height);

                // 計算縮放比例以符合 Canvas
                const scaleX = canvas.width / img.width;
                const scaleY = canvas.height / img.height;
                const scale = Math.min(scaleX, scaleY);

                const scaledWidth = img.width * scale;
                const scaledHeight = img.height * scale;

                // 置中繪製
                const x = (canvas.width - scaledWidth) / 2;
                const y = (canvas.height - scaledHeight) / 2;

                ctx.drawImage(img, x, y, scaledWidth, scaledHeight);
            };
            img.src = previewData.preview_image;
        }
    } catch (error) {
        console.error('生成預覽失敗:', error);

        // 降級：繪製簡單的錯誤訊息
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        // 繪製背景漸層
        const gradient = ctx.createLinearGradient(0, 0, 0, canvas.height);
        if (fish.category === '原生種') {
            gradient.addColorStop(0, '#4FC3F7');
            gradient.addColorStop(1, '#0288D1');
        } else {
            gradient.addColorStop(0, '#FFB74D');
            gradient.addColorStop(1, '#F57C00');
        }
        ctx.fillStyle = gradient;
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        // 繪製標題
        ctx.fillStyle = '#FFFFFF';
        ctx.font = 'bold 36px "Microsoft JhengHei"';
        ctx.textAlign = 'center';
        ctx.fillText(fish.name_simple, canvas.width / 2, 60);

        // 繪製學名
        ctx.font = 'italic 18px Arial';
        ctx.fillText(fish.scientific_name, canvas.width / 2, 100);

        // 繪製 QR Code 位置提示
        ctx.fillStyle = 'rgba(255, 255, 255, 0.3)';
        ctx.fillRect(canvas.width - 170, canvas.height - 170, 150, 150);
        ctx.fillStyle = '#FFFFFF';
        ctx.font = '14px "Microsoft JhengHei"';
        ctx.textAlign = 'center';
        ctx.fillText('QR Code', canvas.width - 95, canvas.height - 85);
    }
}

/**
 * 清空畫布
 */
function clearCanvas() {
    const canvas = elements.previewCanvas;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
}

/**
 * 上一張預覽
 */
function prevPreview() {
    if (state.currentPreviewIndex > 0) {
        state.currentPreviewIndex--;
        updatePreview();
    }
}

/**
 * 下一張預覽
 */
function nextPreview() {
    const selectedArray = Array.from(state.selectedFishes);
    if (state.currentPreviewIndex < selectedArray.length - 1) {
        state.currentPreviewIndex++;
        updatePreview();
    }
}

/**
 * 批次生成卡片
 */
async function generateCards() {
    const selectedArray = Array.from(state.selectedFishes);

    if (selectedArray.length === 0) {
        alert('請先選擇要生成的魚種');
        return;
    }

    if (!confirm(`確定要生成 ${selectedArray.length} 張卡片嗎？`)) {
        return;
    }

    try {
        // 顯示進度條
        elements.progressBar.style.display = 'block';

        const result = await API.generateCards(selectedArray, state.settings);

        alert(`成功生成 ${selectedArray.length} 張卡片！\n${result.message}`);

    } catch (error) {
        console.error('生成失敗:', error);
        alert('生成失敗：' + error.message);
    } finally {
        elements.progressBar.style.display = 'none';
    }
}

/**
 * 綁定事件
 */
function bindEvents() {
    // 搜尋與過濾
    elements.searchInput.addEventListener('input', filterFishes);
    elements.filterNative.addEventListener('change', filterFishes);
    elements.filterAlien.addEventListener('change', filterFishes);

    // 選擇控制
    elements.selectAllBtn.addEventListener('click', selectAll);
    elements.clearAllBtn.addEventListener('click', clearAll);
    elements.invertBtn.addEventListener('click', invertSelection);

    // 預覽控制
    elements.prevBtn.addEventListener('click', prevPreview);
    elements.nextBtn.addEventListener('click', nextPreview);

    // 縮放控制
    elements.zoomInBtn.addEventListener('click', zoomIn);
    elements.zoomOutBtn.addEventListener('click', zoomOut);
    elements.zoom100Btn.addEventListener('click', zoom100);
    elements.fitBtn.addEventListener('click', toggleAutoFit);

    // Canvas 拖曳
    bindCanvasDrag();

    // 生成按鈕
    elements.generateBtn.addEventListener('click', generateCards);

    // 開啟輸出資料夾
    elements.openOutputBtn.addEventListener('click', async () => {
        try {
            const result = await API.openOutputFolder();
            if (result.success) {
                console.log('✅ 已開啟輸出資料夾:', result.path);
            }
        } catch (error) {
            console.error('❌ 開啟資料夾失敗:', error);
            alert('開啟資料夾失敗，請確認輸出目錄存在');
        }
    });

    // 樣式設定滑桿（即時預覽）
    elements.titleSize.addEventListener('input', (e) => {
        const value = e.target.value;
        elements.titleSizeValue.textContent = `${value}pt`;
        state.settings.title_font_size = parseInt(value);
        updatePreviewWithDelay();
    });

    elements.contentSize.addEventListener('input', (e) => {
        const value = e.target.value;
        elements.contentSizeValue.textContent = `${value}pt`;
        state.settings.content_font_size = parseInt(value);
        updatePreviewWithDelay();
    });

    elements.qrSize.addEventListener('input', (e) => {
        const value = e.target.value;
        elements.qrSizeValue.textContent = `${value}px`;
        state.settings.qr_size = parseInt(value);
        updatePreviewWithDelay();
    });

    elements.photoScale.addEventListener('input', (e) => {
        const value = e.target.value;
        elements.photoScaleValue.textContent = `${value}%`;
        state.settings.photo_scale = parseInt(value);
        updatePreviewWithDelay();
    });

    // 分頁切換
    document.querySelectorAll('.tab').forEach(tab => {
        tab.addEventListener('click', () => {
            const tabName = tab.dataset.tab;
            switchTab(tabName);
        });
    });
}

/**
 * 縮放功能
 */
function zoomIn() {
    state.autoFit = false;
    state.zoom = Math.min(state.zoom + 0.1, 2.0);
    updateCanvasTransform();
    updateZoomUI();
}

function zoomOut() {
    state.autoFit = false;
    state.zoom = Math.max(state.zoom - 0.1, 0.2);
    updateCanvasTransform();
    updateZoomUI();
}

function zoom100() {
    state.autoFit = false;
    state.zoom = 1.0;
    state.panX = 0;
    state.panY = 0;
    updateCanvasTransform();
    updateZoomUI();
}

function toggleAutoFit() {
    state.autoFit = !state.autoFit;
    if (state.autoFit) {
        fitToWindow();
    }
    updateZoomUI();
}

function fitToWindow() {
    const container = elements.canvasContainer;
    const canvas = elements.previewCanvas;

    const containerWidth = container.clientWidth - 40;
    const containerHeight = container.clientHeight - 40;

    const scaleX = containerWidth / canvas.width;
    const scaleY = containerHeight / canvas.height;

    // 優先以高度為準，顯示完整卡片高度（100%）
    state.zoom = Math.min(scaleY, scaleX, 1.0);
    state.panX = 0;
    state.panY = 0;

    updateCanvasTransform();
    updateZoomUI();
}

function updateCanvasTransform() {
    const canvas = elements.previewCanvas;
    canvas.style.transform = `scale(${state.zoom}) translate(${state.panX}px, ${state.panY}px)`;
}

function updateZoomUI() {
    elements.zoomLevel.textContent = `${Math.round(state.zoom * 100)}%`;

    // 更新按鈕狀態
    elements.fitBtn.classList.toggle('active', state.autoFit);
    elements.zoom100Btn.classList.toggle('active', !state.autoFit && state.zoom === 1.0);
}

/**
 * Canvas 拖曳功能
 */
function bindCanvasDrag() {
    const container = elements.canvasContainer;

    container.addEventListener('mousedown', (e) => {
        if (state.autoFit) return;

        state.isDragging = true;
        state.dragStartX = e.clientX - state.panX;
        state.dragStartY = e.clientY - state.panY;
    });

    container.addEventListener('mousemove', (e) => {
        if (!state.isDragging) return;

        state.panX = e.clientX - state.dragStartX;
        state.panY = e.clientY - state.dragStartY;
        updateCanvasTransform();
    });

    container.addEventListener('mouseup', () => {
        state.isDragging = false;
    });

    container.addEventListener('mouseleave', () => {
        state.isDragging = false;
    });

    // 滾輪縮放
    container.addEventListener('wheel', (e) => {
        e.preventDefault();

        state.autoFit = false;

        if (e.deltaY < 0) {
            state.zoom = Math.min(state.zoom + 0.05, 2.0);
        } else {
            state.zoom = Math.max(state.zoom - 0.05, 0.2);
        }

        updateCanvasTransform();
        updateZoomUI();
    });
}

/**
 * 更新照片選擇器
 */
function updatePhotoSelector(fish) {
    if (!fish || !fish.photos || fish.photos.length === 0) {
        elements.photoSelectGroup.style.display = 'none';
        elements.currentPhotoPreview.innerHTML = '<p>此魚種沒有照片</p>';
        return;
    }

    // 顯示照片數量
    elements.photoCount.textContent = `(共 ${fish.photos.length} 張)`;

    if (fish.photos.length === 1) {
        // 只有一張照片，不顯示選擇器
        elements.photoSelectGroup.style.display = 'none';
        elements.currentPhotoPreview.innerHTML = `<img src="${API.getPhotoUrl(fish.id)}" alt="${fish.name}">`;
    } else {
        // 多張照片，顯示選擇器
        elements.photoSelectGroup.style.display = 'block';

        elements.photoSelector.innerHTML = fish.photos.map((photo, index) => {
            const isSelected = index === state.currentPhotoIndex;
            return `
                <div class="photo-option ${isSelected ? 'selected' : ''}" data-index="${index}">
                    <img src="/api/photo/${fish.id}?index=${index}" alt="照片 ${index + 1}">
                    <span class="photo-index">${index + 1}</span>
                </div>
            `;
        }).join('');

        // 綁定照片選擇事件（重要！）
        document.querySelectorAll('.photo-option').forEach(option => {
            option.addEventListener('click', function() {
                const index = parseInt(this.dataset.index);
                selectPhoto(index);
            });
        });

        // 更新當前照片預覽
        const currentPhoto = fish.photos[state.currentPhotoIndex];
        elements.currentPhotoPreview.innerHTML = `<img src="/api/photo/${fish.id}?index=${state.currentPhotoIndex}" alt="${fish.name}">`;
    }
}

/**
 * 選擇照片
 */
function selectPhoto(index) {
    console.log(`選擇照片 ${index}`);  // 除錯用
    state.currentPhotoIndex = index;
    updatePreview();
}

/**
 * 切換分頁
 */
function switchTab(tabName) {
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(tc => tc.classList.remove('active'));

    document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
    document.getElementById(`${tabName}Tab`).classList.add('active');
}

/**
 * 切換篩選器收合狀態
 */
function toggleFilter() {
    const filterContent = document.getElementById('filterContent');
    const toggleIcon = document.getElementById('filterToggleIcon');

    filterContent.classList.toggle('collapsed');
    toggleIcon.classList.toggle('collapsed');
}

// 啟動應用
window.addEventListener('DOMContentLoaded', init);

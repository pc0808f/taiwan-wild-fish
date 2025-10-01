/**
 * API 呼叫模組
 */

const API_BASE = '';  // 同源請求

const API = {
    /**
     * 取得所有魚種列表
     */
    async getFishes() {
        try {
            const response = await fetch(`${API_BASE}/api/fishes`);
            const data = await response.json();
            return data;
        } catch (error) {
            console.error('取得魚種列表失敗:', error);
            throw error;
        }
    },

    /**
     * 取得特定魚種詳細資料
     */
    async getFishDetail(fishId) {
        try {
            const response = await fetch(`${API_BASE}/api/fishes/${fishId}`);
            const data = await response.json();
            return data;
        } catch (error) {
            console.error('取得魚種詳細資料失敗:', error);
            throw error;
        }
    },

    /**
     * 取得魚種照片 URL
     */
    getPhotoUrl(fishId) {
        return `${API_BASE}/api/photo/${fishId}`;
    },

    /**
     * 取得預設設定
     */
    async getSettings() {
        try {
            const response = await fetch(`${API_BASE}/api/settings`);
            const data = await response.json();
            return data;
        } catch (error) {
            console.error('取得設定失敗:', error);
            throw error;
        }
    },

    /**
     * 生成卡片預覽
     */
    async generatePreview(fishId, settings, photoIndex = 0) {
        try {
            const response = await fetch(`${API_BASE}/api/preview`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    fish_id: fishId,
                    settings: settings,
                    photo_index: photoIndex
                })
            });
            const data = await response.json();
            return data;
        } catch (error) {
            console.error('生成預覽失敗:', error);
            throw error;
        }
    },

    /**
     * 批次生成卡片
     */
    async generateCards(fishIds, settings, outputFormat = 'jpg') {
        try {
            const response = await fetch(`${API_BASE}/api/generate`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    fish_ids: fishIds,
                    settings: settings,
                    output_format: outputFormat
                })
            });
            const data = await response.json();
            return data;
        } catch (error) {
            console.error('批次生成失敗:', error);
            throw error;
        }
    },

    /**
     * 生成列印 PDF
     */
    async generatePdf(fishIds, settings) {
        try {
            const response = await fetch(`${API_BASE}/api/generate-pdf`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    fish_ids: fishIds,
                    settings: settings
                })
            });
            const data = await response.json();
            return data;
        } catch (error) {
            console.error('生成 PDF 失敗:', error);
            throw error;
        }
    },

    /**
     * 開啟輸出資料夾
     */
    async openOutputFolder() {
        try {
            const response = await fetch(`${API_BASE}/api/open-output-folder`);
            const data = await response.json();
            return data;
        } catch (error) {
            console.error('開啟資料夾失敗:', error);
            throw error;
        }
    }
};

# AI Field Notes｜AI 技術觀察室

有一手來源、手機友善的繁體中文技術早報。

## 第 001 期：2026-12-02

**把模型留在本機，把額度留給難題。**

內容：離線模型與推論／訓練區別、LoRA／QLoRA、WebGPU、WebNN、Diffusers 詞義辨識，以及 API 與訂閱額度分開思考的節流策略。

- 閱讀網站：https://bollinmore-hermes.github.io/ai-field-notes/
- `article.md`：文章原文，來源標記對應 `sources.json`。
- `sources.json`：17 個一手來源與其支持範圍。
- `build.py`：Python 標準函式庫靜態產生器。
- `index.html`、`style.css`：GitHub Pages 直接提供的網站。
- `test_site.py`：來源、錨點、內容限制、算術與資產檢查。

## 重建與檢查

需要 Python 3，無額外套件、無付費 API 或模型下載。

```sh
python3 build.py
python3 test_site.py
```

Pages 設定：從 `main` 分支根目錄發布。`.nojekyll` 停用 Jekyll 處理。

## 隱私與研究邊界

網站不含 JavaScript、外部字型、分析追蹤或推論請求；託管商仍可接收一般網站請求資訊。沒有任何模型訓練、硬體效能測試或付費推論結果。文中的費用為明確標示的假設案例，不是現行模型報價；瀏覽器支援與動態文件可能改變。

研究快取與部署驗證資料不發布；原始來源權利歸各權利人所有。

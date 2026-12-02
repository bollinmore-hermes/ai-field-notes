# AI Field Notes｜AI 技術觀察室

## 離線 AI 與瀏覽器推論深度研究

**LoRA、WebGPU、WebNN、Diffusers 與額度優化：機制、取捨、實驗及採用判準。**

- 深度研究首頁：https://bollinmore-hermes.github.io/ai-field-notes/
- 深度專文固定入口：https://bollinmore-hermes.github.io/ai-field-notes/deep-research.html
- 保留的入門速讀：https://bollinmore-hermes.github.io/ai-field-notes/intro.html

研究日期：2026-12-02；入門版另保留其原始查閱日期。來源、文獻分歧、情境試算、實際小型驗證與未完成項目皆分開標示。

## 檔案

- `deep-research.md`、`deep-sources.json`：深度研究原文與 25 個一手來源。
- `article.md`、`sources.json`：入門速讀原文與 17 個一手來源。
- `build.py`：共用、無外部依賴的靜態產生器。
- `index.html`、`deep-research.html`：深度研究頁面，首頁與固定入口。
- `intro.html`：保留的入門速讀。
- `style.css`：手機／桌面、深淺色與列印排版。
- `experiments/`：純 Python 矩陣／成本試算與 WebGPU 計算驗證的程式、實際輸出。
- `research-evidence.zip`：原研究驗證證據包，不含來源全文快取。
- `test_site.py`：頁面、引用、路徑、附件與研究邊界檢查。

## 重建與檢查

需要 Python 3；不需要安裝套件、不呼叫 API、不下載模型，也不重跑模型實驗。

```sh
python3 build.py
python3 test_site.py
```

數值實驗可在新的獨立資料夾執行 `experiments/run_experiments_stdlib.py` 的副本。腳本拒絕覆寫已有結果，保留原研究紀錄；其輸出檔名為 `numerical-results-stdlib.json`，網站副本另存為 `experiments/numerical-results.json`。

WebGPU 腳本需於支援 API 的 HTTPS／安全來源瀏覽器環境執行，只做向量加法。此網站不載入或執行該腳本，僅提供下載與原始輸出，不能把閱讀網站的成功當成模型或 WebNN 支援證明。

Pages：從 `main` 根目錄發布；`.nojekyll` 停用 Jekyll。

## 證據邊界與隱私

- 有矩陣與 WebGPU 計算小型驗證，但沒有完整 LLM 微調、ONNX／WebLLM 模型推論、WebNN／NPU benchmark 或實體手機測試。
- 費用與分流品質案例是明確標示的情境，不是現行模型報價或準確率實測。
- 閱讀頁面無 JavaScript、分析追蹤、外部字型或推論請求；GitHub Pages 託管仍可接收一般網站請求資訊。
- 來源快取、備份、工作用驗證紀錄與憑證不發布；原始來源權利歸各權利人所有。

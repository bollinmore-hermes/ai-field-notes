# AI Field Notes｜技術早報

## Weekly research reports

- December 7–13, 2026: https://bollinmore-hermes.github.io/ai-field-notes/weekly/2026-12-07--2026-12-13/
- Weekly archive: https://bollinmore-hermes.github.io/ai-field-notes/weekly/
- Public weekly versions include published-source synthesis only; private validation artifacts and source/control caches are excluded.
- `python3 build.py` rebuilds weekly pages and the additive homepage entry. The approved PDF is a pre-rendered artifact; regenerate and verify it when the weekly Markdown changes. Include `test_weekly` in the website test suite.


## Latest: December 13 edition — prepared December 12

SSO, OAuth, OpenID Connect and JWT: From Login to a Safe API Request.

- Beginner: https://bollinmore-hermes.github.io/ai-field-notes/issues/2026-12-13/
- Advanced: https://bollinmore-hermes.github.io/ai-field-notes/issues/2026-12-13/technical.html
- Official-source local research and semantic review; conceptual examples, not a deployed authentication service.
- Published in advance when verified. Rebuild: `python3 build.py`; include `test_dec13` in the website test suite.


## Latest issue: December 12, 2026 — English beginner edition

Browser AI, Cryptography, Messaging and Firmware: What Counts as Success?

- Beginner: https://bollinmore-hermes.github.io/ai-field-notes/issues/2026-12-12/
- Advanced evidence: https://bollinmore-hermes.github.io/ai-field-notes/issues/2026-12-12/technical.html
- Research collected December 11; eight accepted handoffs, preserved gaps and conceptual examples, no new application experiments.
- Investigator: Qwen3.5 9B, four-bit MLX. Main performed semantic review and English editorial writing.
- Rebuild with `python3 build.py`; run the existing suite plus `test_dec12`.


## 最新一期：2026-12-10 新手早報

**WebGPU／WebNN、ONNX Runtime、OpenVINO GenAI；X25519、ML-KEM 與 ML-DSA。**

- 新手正文：https://bollinmore-hermes.github.io/ai-field-notes/issues/2026-12-10/
- 進階證據：https://bollinmore-hermes.github.io/ai-field-notes/issues/2026-12-10/technical.html
- 查核於 2026-12-09 夜間，20 項一手引用，另有只讀環境盤點。
- 本輪沒有執行 ONNX 模型、OpenVINO GenAI、密碼運算或新 TLS 握手；沒有把規範行為當本機結果。
- 延伸新舊 plugin／provider 路徑、生成流程分層、X25519／KEM／簽章職責、原始編碼尺寸與隱式拒絕。
- 只發布來源對照、證據分類與文章；不發布未執行的實驗草稿、私人控制紀錄、憑證或第三方全文快取。

## 2026-12-08 歷期：新手早報

**NPU、INT4 對稱量化與 WebNN：模型縮小後，究竟在哪裡算？**

- 新手正文：https://bollinmore-hermes.github.io/ai-field-notes/issues/2026-12-08/
- 進階證據：https://bollinmore-hermes.github.io/ai-field-notes/issues/2026-12-08/technical.html
- 17 項一手引用；20 項合成數值／格式測試；3 組實際 WebGPU 矩陣、96 個輸出。
- 調查與實驗日期保留為 2026-12-07。沒有宣稱 WebNN graph、實體 NPU、真實語言模型品質或效能驗收。
- 閱讀頁不執行 JavaScript；選擇性 GPU 示範在另一頁，按下按鈕才執行。同一組 fixture 的重跑不當成更多獨立案例。
- 本期只新增文章與公開安全附件，不發布私人研究委託、任務識別碼、額度紀錄或第三方來源全文。

## 2026-12-07 歷期：新手早報

**System One／Jev、X25519MLKEM768、PostHog、Mac MLX／LoRA 與 PE／Authenticode。**

- 新手正文：https://bollinmore-hermes.github.io/ai-field-notes/issues/2026-12-07/
- 進階證據：https://bollinmore-hermes.github.io/ai-field-notes/issues/2026-12-07/technical.html
- 25 項引用（24 項一手來源及一份教學稽核對象）；18 項小型探針，另有一次真實混合式 TLS 握手。
- 沒有宣稱 Jev 準確率評測、真正 MLX 微調、PostHog 部署或 Windows／UEFI 驗收；前一期缺口仍明確保留。
- `issues/2026-12-07/` 包含新手／進階 Markdown、引用清單、實測 JSON、自有探針與重現條件；不包含私人任務、額度紀錄或第三方原文快取。

## 2026-12-03 歷期：新手早報

**Lean、網站四工具與檔案數位簽章。**

從「AI 的證明可信嗎」「付費網站需要哪些工具」「數位簽章在保護什麼」開始，先講用途與情境，再介紹必要名詞。讀者不需要先懂證明助理、雲端架構或密碼學。

- 歷期入口：https://bollinmore-hermes.github.io/ai-field-notes/
- 新手早報：https://bollinmore-hermes.github.io/ai-field-notes/issues/2026-12-03/
- 進階研究（選讀）：https://bollinmore-hermes.github.io/ai-field-notes/issues/2026-12-03/technical.html

### 閱讀分層

- `issues/2026-12-03/beginner.md`：白話正文，無程式碼與技術表格。
- `issues/2026-12-03/reading-sources.json`：白話主題與官方來源的對照；網頁預設收起，按需展開。
- `issues/2026-12-03/report.md`：原技術研究完整保留，未因簡化閱讀而刪除證據或限制。
- `technical.html`：進階研究的閱讀入口，保留引用、程式、實驗與未完成項目。
- `sources.json`、`results.json` 與自有實驗程式：原始研究附件不變。

本次白話改寫沒有新增平台測試或宣告原先缺口已解決；任務狀態也不因改寫而變更。

## 2026-12-02 歷期保留

- 深度研究：https://bollinmore-hermes.github.io/ai-field-notes/deep-research.html
- 入門速讀：https://bollinmore-hermes.github.io/ai-field-notes/intro.html

內容為離線 AI、LoRA、WebGPU、WebNN、Diffusers 與額度優化，保留其原始來源、研究日期與實驗範圍。

## 重建與檢查

需要 Python 3 標準函式庫；不需安裝套件，不呼叫付費 API，也不重跑研究實驗。

```sh
python3 build.py
python3 -m unittest test_site test_issue test_current test_dec8 test_dec10 -v
```

- `build.py`：共用文字渲染與歷期文章產生器。
- `build_issue.py`：保留 12/3 新手版與進階研究。
- `build_current.py`／各期產生器（`build_dec8.py`、`build_dec10.py`）／`latest-issue.json`：目前期刊與首頁產生器；完整重建不會把首頁退回歷期。
- `style.css`：歷期共用版面。
- `reader.css`：只套用新手頁與入口的閱讀樣式。
- 測試分別檢查白話正文的結構、原研究保留、引用、附件、路徑、安全與重建一致性；不能以測試通過取代讀者是否理解的判斷。

Pages 從 `main` 根目錄發布；`.nojekyll` 停用 Jekyll。

## 證據與隱私邊界

閱讀頁無 JavaScript、外部字型、分析追蹤或推論請求。程式附件不會在閱讀頁自動執行；12/8 選擇性示範另頁、按鈕啟動。GitHub Pages 託管仍可接收一般網站請求。

小型 Lean 診斷、合成付款通知／資料庫測試及 CMS／PE 檢查，不等於四服務真整合、WinVerifyTrust 或 UEFI 平台驗證。私有研究委託、任務識別碼、來源全文快取、驗收紀錄及測試私鑰不發布。
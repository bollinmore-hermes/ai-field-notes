# 重現條件與界線

這是研究附件，不是模型套件。閱讀 index.html 不會執行程式；可直接用瀏覽器開啟。technical.html 是進階版。第三方文件只附來源 URL／版本／hash，不附全文快取。

## Python 算術與格式測試

- 自有 int4_lab.py 使用 Python 3.9+ 標準庫；NumPy 是可選 oracle。
- 重現本輪 20 tests、0 skips，需已有 NumPy。缺少時會明確 skip，不能宣稱與本輪完整條件相同。
- 在全新的空資料夾放入 int4_lab.py，再執行 `python3 int4_lab.py`。
- 程式會新增 numeric-results.json 與 gpu-fixtures.json；同名結果已存在時會拒絕覆蓋。請勿直接在包含閱讀包結果的原資料夾重跑。
- 全部資料均為合成；不下載模型、不連網、不安裝依賴、不修改設定。

## 選擇性 WebGPU 重現

線上可直接開啟同目錄 gpu-demo.html 並主動執行；下列為選擇性本機重現。

1. 在放有程式與固定資料的資料夾，以已有的 Python 啟動僅綁定本機的靜態伺服器：`python3 -m http.server 8765 --bind 127.0.0.1`。若該 port 已被占用，改用另一個可用 port，不要停止其他程式。
2. 在同一台電腦的支援瀏覽器開啟 `http://127.0.0.1:8765/gpu-demo.html`。
3. 頁面初始不呼叫 GPU；按「主動執行」才讀入本地 fixture 並開始計算。
4. 檢查 passed、testedCases=3、verifiedOutputs=96、每組 mismatches=0，以及 shader／validation／uncaptured errors。
5. 容差在程式中固定為 absolute 1e-4 + relative 1e-5 × abs(reference)。各裝置的浮點結果可能略有不同。
6. 測試後在啟動伺服器的終端按 Ctrl-C，結束這個自己啟動的伺服器。

這裡只有讀入同來源的本地 JSON 與自有 JavaScript。若 WebGPU 不可用，不要為了重現而更改全域瀏覽器旗標。本輪沒有驗證 Safari、手機、其他 GPU 或任何 NPU。

## 結果不是什麼

- GPU 程式拆解 4-bit 資料後使用 f32 乘加；不是 native INT4 ALU benchmark。
- 不含 WebNN graph、ONNX Runtime session、真實 LLM、NPU placement、品質、耗電或速度評測。
- 3 組固定 fixture 的重跑仍是同一組測試，不要累加成更多獨立案例。
- activation-counterexample.json 是人工建構的擾動反例，不是 AWQ 或其他量化器輸出。

## 資料與程式

- numeric-results.json：20 項測試與容量／數值反例。
- gpu-results-attempt1.json：原始 GPU readback，含 actual／expected。
- gpu-fixtures.json：由 Python 產生並以 NumPy 對照的固定資料。
- int4_lab.py、gpu_int4_lab.js、gpu-demo-ui.js：本輪自有程式。
- reading-sources.json：17 項引用的來源與快照 hash；mutable 文件未因 hash 而變成永久網址快照。
- source-analysis.json：版本化規範／程式差異，不是 runtime 支援矩陣。

## 本輪的跨執行器核對

相同程式與同一組 20 個案例，在既有 Python 3.9.6／NumPy 2.0.2，以及 Python 3.14.9／NumPy 2.5.4 均通過，0 failures、0 errors、0 skips；不是 40 個獨立案例。

3.9 的 JSON 輸出與原始結果逐 byte 相同。3.14 有兩個 MSE 的浮點尾數不同，最大差約 1.0842e-19，fixture 與整數封裝資料沒有改變。原始結果保留，沒有為了湊出相同 hash 修改它。首次要求整份浮點 JSON 完全相同的額外核對因此未通過；原始 20 項測試本身都通過。之後核對所有結構與整數完全一致，浮點差異另行記錄，並按既有 NumPy oracle 的 1e-12 絕對精度界線檢查。

閱讀頁由 GitHub Pages 提供。網站發布不代表真實模型或 NPU 驗收，也不會變更雲端任務。

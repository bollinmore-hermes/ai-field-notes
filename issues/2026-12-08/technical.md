# NPU、INT4 與 WebNN：機制、版本差異與實驗證據

> 2026-12-08 技術早報｜來源與實驗於 2026-12-07 夜間取得。這是正文的進階附件，不是實體 NPU 或語言模型評測。

## 1｜本輪到底回答什麼？

這次延續 WebNN 的裝置選擇與後端支援問題，新增四個層次：量化數學、位元封裝、算子與 API 轉接，以及可觀測的硬體執行。舊文章的名詞介紹不是本輪主要成果。

- **文件證據：** Intel 的 GenAI NPU 匯出限制確實包含對稱 4-bit，但適用範圍是指定工具鏈，不是全部 NPU。[R01]
- **版本證據：** 固定日期的 WebNN 候選稿、固定 commit 的編輯稿、Chromium IDL 與 ONNX Runtime 轉接程式存在具體差異。[R07][R08][R09][R10][R11]
- **數值證據：** 20 項合成算術、格式與矩陣 oracle 測試通過，0 failures、0 errors、0 skips；獨立 NumPy 對照有實際執行，不是跳過。
- **執行證據：** WebGPU 實際執行 3 組合成矩陣、讀回 96 個輸出，全數符合預設容差。
- **證據上限：** 沒有執行真實語言模型、ONNX Runtime session、WebNN graph、Intel／Qualcomm NPU 或 Core ML 模型，也沒有模型品質、速度、耗電的比較數據。

「研究完成」指上述範圍已查核並交付，不是所有平台與模型都已驗收。來源快照證明的是當時文件與程式的內容，不自動證明某個已安裝版本的行為。

## 2｜對稱量化的零點，與檔案裡的 8，不一定矛盾

先用常見仿射形式理解量化。此處是機制說明，不代表任意工具的 bit-exact 實作：[R04]

```text
q = clip(round(x / s) + z, qmin, qmax)
x_hat = s × (q - z)
```

其中 s 是正的縮放尺度，z 是零點，q 是儲存的整數。對稱量化以零作為數學中心；用 signed 整數表示時，常可令 z 為 0。非對稱量化可以平移零點，把刻度分配到資料所在區間。[R02][R04]

但「數學上以零為中心」和「檔案是否採 unsigned 儲存」是兩件事。假設 signed 值 q 對應到 unsigned 值 u=q+8，就會得到：

```text
x_hat = s × q = s × (u - 8)
```

因此，對稱的 signed 數值若轉成偏移的 UINT4 表示，真實零可能存成 8。這不能光憑「zero point 是 8」就斷言壓縮一定不是對稱。必須先確認零點所屬的表示域。

本輪查到的 ONNX Runtime WebNN MatMulNBits 實作，4-bit 預設零點分支確實使用 8；這是指定 commit 的靜態程式證據，不是已成功建立 WebNN graph。[R11]

### 為什麼有些實作偏好對稱？

先假設整個內積共用同一個尺度與零點；分組時逐組套用。只量化權重時，一個 dot product 可以展開成：

```text
sum_i a_i × [s × (q_i - z)]
  = s × sum_i (a_i × q_i) - s × z × sum_i a_i
```

在 signed、零點為零的形式中，第二項消失，能讓某些實作更簡單。但實際 kernel 可以融合、重新編碼或利用硬體處理修正；**這個代數式不是對稱量化必然更快的效能證明。**

### 教材的 [-7,7] 不等於所有 INT4 實作

ONNX 的 signed INT4 可表示 [-8,7]。本次教學量化器刻意使用 maxabs/7、碼值 [-7,7] 和 Python ties-to-even rounding，讓正負端點容易理解；封裝測試另外完整涵蓋 [-8,7] 的 16 個值。[R03]

這份程式不是 NNCF、ONNX Runtime 或任意廠商量化器的複製品。端點、縮放估計、捨入與校準方法不同時，輸出 byte 不相同是可能的，不能只因都叫 INT4 就宣稱相容。

## 3｜分組、極端值與品質：三個不同問題

### 3.1 固定合成資料的算術結果

`numeric-results.json` 保存了以下數值：

- 單邊正值資料：對稱教材量化 MSE 為 0.0035714285714285718；該合成例子的非對稱量化 MSE 約為 7.90e-33。
- 大量小值加一個極端值的資料：group64 的 MSE 約 0.00065625；group16 約 0.00014426020408163267。

這些反例說明：可用刻度是否浪費、極端值是否拉大尺度，以及分組方式，都能影響數值誤差。**它們不證明非對稱或較小分組在所有模型中比較好。** 後端限制與額外的縮放資料也要一起考慮。[R02]

### 3.2 權重 MSE 並不是輸出品質的充分條件

`activation-counterexample.json` 是一個刻意建構的權重擾動反例，不是實際量化器的輸出：

```text
原權重 w = [0.04, 1.0]
輸入 a   = [100.0, 1.0]
原輸出   = dot(a,w) = 5.0

近似 A = [0.0, 1.0]
權重 MSE = 0.0008；輸出 1.0；輸出絕對誤差 4.0

近似 B = [0.04, 0.9]
權重 MSE 約 0.005；輸出 4.9；輸出絕對誤差約 0.1
```

A 的平均權重誤差較小，卻改壞了輸入放大 100 倍的位置。這證明「只看權重 MSE」不足以保證某個輸入上的輸出誤差較低。

AWQ 論文以 activation distribution 找重要通道，並調整尺度來保護重要權重；這是相關方法的研究動機之一。本輪只核對論文陳述，沒有執行 AWQ、TinyChat 或任何論文效能數據。[R17]

### 3.3 真實模型還缺什麼？

至少需要代表實際用途的校準與獨立評估資料、壓縮前後的任務結果，以及可重現的模型／工具版本。即使平均損失接近，也應檢查關鍵任務是否出現退化。本輪沒有取得這一層證據，不以小矩陣誤差代替它。

## 4｜封裝格式：同樣的數字，可能完全不同的 byte

ONNX 的通用 INT4 tensor 與特定算子的 block layout 不能混為一談。ONNX 文件規範兩個 4-bit 值在 byte 內的配置；MatMulNBits 另有區塊與尺度形狀契約。[R03][R06]

本輪自有程式用 low-nibble-first，對 logical values [-1,+1] 做兩種表示：

```text
two's-complement：-1 -> F，+1 -> 1，byte = 0x1F
偏移 unsigned： -1 -> 7，+1 -> 9，byte = 0x97
```

兩者都可以正確表示相同 logical values，但不能交換 decoder。拿偏移 decoder 解讀 0x1F，得到 [7,-7]，不是 [-1,+1]。

20 項測試包含全 16 個 signed 碼、兩種格式 round trip、奇數長度、錯誤 decoder、無效輸入，以及矩陣排列對照。這只驗證自有程式的明確契約，不代表已通過任意 runtime 的模型載入。

### 為什麼不是四倍？

教學容量模型使用 1,024 個權重、group32 和 FP32 scale：

```text
FP16 原權重：1,024 × 2 bytes = 2,048 bytes
4-bit packed 權重：512 bytes
32 個 FP32 scale：128 bytes
合計：640 bytes
2,048 / 640 = 3.2
```

此計算未包含 zero-point tensor、運算圖、對齊、activation、KV cache 與 runtime buffers，不是整體模型記憶體估計。

另外按 MatMulNBits 的區塊形狀契約試算 K=3、N=2、block_size=16：packed weights 16 bytes，加 FP32 scales 8 bytes，共 24 bytes，原本 FP16 weights 只有 12 bytes。這是小矩陣 padding 反例，不是大型模型壓縮效果的推論。[R06]

## 5｜工具鏈限制要連同範圍一起讀

### Intel OpenVINO GenAI 的 NPU 匯出

本輪讀到的 2026 文件要求對稱壓縮、4-bit weight format、group size 為 -1 或 128，以及 ratio 1.0；NF4 與硬體世代的支援限制也要一起看。文件對較小模型與較大模型的分組選擇另有建議，不能省略條件。[R01]

下面只是列出相關選項，**不是本輪執行過的轉換命令，也不是跨平台可用的完整指令**：

```text
--weight-format int4 --sym --group-size 128 --ratio 1.0
```

group size -1 在這套工具語境指通道級分組；128 是每組大小。`ratio` 是工具的權重壓縮參數，不表示 activation、KV cache 與模型全部狀態也都變成 4-bit。[R01][R02]

### ONNX 與 ONNX Runtime 不是同一層

ONNX 定義 tensor 型別與算子；ONNX Runtime 再透過 execution provider 把運算分配給後端。某個 ONNX opset 支援型別，不代表每個 provider、裝置或已安裝版本都能執行。[R03][R04][R05]

同樣地，圖中有低位元權重，不代表物理運算單元直接執行 INT4 dot product。執行路徑可能先解量化，再使用浮點運算。本輪的實際 WebGPU 程式就是一個具體可查的例子。

### QNN 與 Core ML：不要把「允許裝置」當成「全圖放置」

ORT QNN 文件包含形狀限制、特定算子／型別支援、CPU fallback 控制，以及預設把 graph I/O 量化／解量化節點放在 CPU 的選項。這說明必須逐條讀設定；不能只因某處出現 CPU，就斷言整個模型沒用 NPU，也不能因 session 成功就斷言全圖都在 NPU。[R14]

這不是對 Qualcomm 晶片全部 INT4 能力的判斷，本輪只分析該 ORT provider 文件。

Apple 的 `cpuAndNeuralEngine` 明確允許 CPU 和 Neural Engine，但排除 GPU；`all` 則允許所有可用運算單元。這些選項不能代替實際模型的運算放置紀錄。本輪沒有載入 Core ML 模型或驗證 Neural Engine placement。[R15][R16]

## 6｜WebNN：規範、原始碼與已安裝瀏覽器分開看

### 固定版本，不用「最新」掩蓋差異

本輪比較：

- WebNN Candidate Recommendation Draft，2026-11-20。這不是最終 W3C Recommendation。[R07]
- 編輯稿 commit `12dc7d9582ec30069b3b0e7fa0364dddec61277c`。[R08]
- Chromium commit `beeab1e42b37cfd049662f971f1f973ae2321d9d`。[R09][R10]
- ONNX Runtime commit `05962210373bf46cd07cf0d58c9867316e7768f5`。[R11][R12]

前兩份 WebNN 快照的 MLOperandDataType 列出 float32、float16、int32、uint32、int64、uint64、int8、uint8、bfloat16、float8e4m3，沒有 int4／uint4。Chromium 這份 IDL 快照則包含 int4／uint4，列舉與前兩份不同。[R07][R08][R09]

可支持的結論是「這些版本的規範與實作快照不相同」。不能據此聲稱所有 WebNN 實作都拒絕 INT4，也不能聲稱現有瀏覽器一定開放 Chromium 快照裡的所有功能。

### 裝置選項甚至連預設要求都不同

規範快照使用 accelerated 偏好，涵蓋 CPU 以外的加速可能性，不是 NPU 專用保證。Chromium 的上述 options IDL 則仍列 deviceType 與 cpu／gpu／npu，預設值為 cpu。[R08][R10]

ORT 的教學和轉接程式也使用相應的裝置選項。這些是版本相容性問題，不能只憑某個選項被接受就判定實際裝置；也不能把規範與實作的差異，直接描述成未測試 runtime 的 bug。[R12][R13]

### 低位元算子可能被拆成多個運算

本輪固定 commit 的 MatMulNBits WebNN builder 有 UINT4 常數路徑、預設 4-bit 零點 8，並可看到解量化、reshape、slice、transpose 和 matmul 的建圖步驟。[R11]

這證明轉接實作中有相關處理；它不證明本機建立過該圖、裝置支援全部節點，或最後使用原生 INT4 ALU。是否融合與如何執行，還需要後端與 profiling 證據。

## 7｜實驗：20 項數值測試與 96 個實際 GPU 輸出

### 環境與能力探針

可用瀏覽器的探針在安全來源下觀察到 WebNN 未暴露、WebGPU 可用。取得的 adapter 資訊是 vendor `apple`、architecture `metal-3`。這是這次環境的觀察，不是所有 macOS 或 Chrome 版本的能力表，也不是 Apple Neural Engine 測試。

沒有更改 browser flags、安裝 NPU SDK、下載模型或修改全域安全設定。

### Python 算術與 oracle

`int4_lab.py` 的 20 項 unittest 實際執行，0 failures、0 errors、0 skips。除了 packing、量化與容量反例，NumPy 獨立矩陣對照驗證了產生給 GPU 的預期結果。

教學程式使用 Python 3.9+ 的標準庫；NumPy 是可選的獨立矩陣 oracle。若要重現本輪「20 項、0 skips」的完整條件，則需已有 NumPy，否則相關測試會明確跳過。程式會拒絕覆蓋既有結果，應複製到新的測試資料夾執行；詳見 `reproduce.md`。本輪沒有為此安裝新依賴。

### WebGPU 實際 compute／readback

程式由外部明確載入合成 fixture 後才執行。GPU shader 從 u32 buffer 拆出每個 4-bit signed 值，再乘上 FP32 scale，使用 f32 乘法與累加。

- 三組 shape 都是 M=4、K=32、N=8，每組 32 個輸出。
- group size 依序為 16、16、32。
- 最大絕對誤差依序是 0、9.685754776000977e-7、1.0039657354354858e-6。
- 每個輸出的判定門檻為 `abs_error <= 1e-4 + 1e-5 × abs(reference)`，執行前就寫入程式，不是看到結果才調整。
- 96 個輸出沒有不符合容差的項目；shader compilation messages 為空、validation error 為 null、uncaptured errors 為空。
- GPU buffer 的 packed weights 各 128 bytes，scale 分別 64、64、32 bytes；此處只比較權重與 scale，沒有當成總 GPU 記憶體。

`gpu-results-attempt1.json` 保存每個 actual／expected 值與誤差摘要。這些成功條件只覆蓋自有的合成矩陣與封裝格式。

### 不能把這份結果叫什麼？

- 不是 native INT4 ALU 吞吐量測試：shader 明確使用 f32 算術。
- 不是 WebNN 驗收：沒有呼叫 WebNN。
- 不是 NPU 驗收：WebGPU adapter 不能當成 NPU 證據。
- 不是 ONNX Runtime benchmark：沒有建立 ORT session。
- 不是語言模型品質、速度或功耗測試：沒有執行模型，也沒有收集相應指標。

## 8｜真正採用前的驗收與停止條件

這是下一階段的驗收設計，**不是已完成項目**：

1. 固定模型、壓縮參數、資料集、硬體／驅動與 runtime 版本，先確認模型與 SDK 的授權和用途。
2. 用小型但具有代表性的真實工作負載，確認輸出與壓縮前基準；不要只測是否能建立 session。
3. 明確設定允許的後端與 fallback 政策，保存每段運算的實際放置及不支援原因。CPU 執行主控或前後處理，與核心網路退回 CPU 是不同事情。
4. 分別量測編譯／首次執行、首字延遲、穩定生成、峰值記憶體與功耗；保存輸入長度、生成長度及測試條件。
5. 若品質門檻不過、硬體放置不可觀測、驅動或型別不相容，就先停在該關卡。不要只因程式仍能產生答案就報告 NPU 測試成功。

本輪沒有進行這些真實模型步驟，未提出購買硬體、安裝 SDK 或修改裝置設定的建議。現在最有價值的結論，是知道該向哪一層索取證據，而不是把「4-bit 檔案」「接受 NPU 參數」與「NPU 已在算」視為同一件事。

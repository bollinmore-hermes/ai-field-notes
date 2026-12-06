# 小型研究探針的重現條件

使用 Python 3.9 以上版本的標準函式庫；不載入 MLX，不下載模型，不呼叫 Jev API，不是真正模型微調或完整 CMS／PE 驗簽。程式不會因閱讀網頁而執行。

請在一個新的獨立測試資料夾中放入 probe_research.py，再建立 sources 子資料夾。唯一另需取得的檔案，是下列固定 Apple 上游版本的 utils.py；完整第三方來源快取沒有隨網站散布。

```sh
mkdir -p sources
curl --fail --location --output sources/M03.txt 'https://raw.githubusercontent.com/ml-explore/mlx-lm/3c5fda5c25b7a0822fbd5db7d4b9223a6f9a18ca/mlx_lm/tuner/utils.py'
python3 -c "import hashlib;from pathlib import Path;assert hashlib.sha256(Path('sources/M03.txt').read_bytes()).hexdigest()=='e1260940a0e974ed573ae59f348254b46628be8633347e10818f28b76d7809da'"
python3 probe_research.py
```

程式另會嘗試使用既有的 /opt/homebrew/opt/openssl@3/bin/openssl，對 www.cloudflare.com:443 做一次有 18 秒逾時的 TLS 握手；若此執行檔不存在，就記錄未執行，不安裝套件或替換工具。執行前應先確認允許此公開網路連線。

單元測試與真實握手結果分開。TLS 失敗不會被改寫成成功；即使單元測試通過，也不代表握手成功。首次執行將建立 probe-results.json；若已存在，請保留舊回執，改用新的測試資料夾，勿覆蓋原結果。

官方函式只在假層物件中驗證參數傳遞。合成 DER 檢查器不處理真實憑證鏈、撤銷、時間戳、PE image hash 或作業系統信任政策。公式與分析事件反例不是產品 API 準確率或 SDK 部署測試。

"use strict";
// This local demo starts computation only after an explicit click.
const startButton = document.getElementById("run");
const statusLabel = document.getElementById("status");
const resultPanel = document.getElementById("result");
globalThis.__gpuDemoResult = null;
startButton.addEventListener("click", async () => {
  startButton.disabled = true;
  statusLabel.textContent = "正在執行合成矩陣；沒有載入語言模型。";
  try {
    const response = await fetch("gpu-fixtures.json", {cache:"no-store"});
    if (!response.ok) throw new Error("Cannot read local synthetic fixtures");
    const fixtures = await response.json();
    if (!Array.isArray(fixtures) || fixtures.length !== 3) throw new Error("Unexpected fixture count");
    const result = await runPackedInt4Probe(fixtures);
    globalThis.__gpuDemoResult = result;
    statusLabel.textContent = result.passed ? "完成：3 組／96 個輸出符合容差。這不是 NPU 或模型評測。" : "未通過或此環境不可用；請查看結果，不要把不可用當成通過。";
    resultPanel.textContent = JSON.stringify(result, null, 2);
  } catch (error) {
    globalThis.__gpuDemoResult = {passed:false,error:String(error)};
    statusLabel.textContent = "無法完成測試；不變更瀏覽器設定或嘗試其他裝置。";
    resultPanel.textContent = JSON.stringify(globalThis.__gpuDemoResult, null, 2);
  } finally {
    startButton.disabled = false;
  }
});

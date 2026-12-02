# Lean、Vercel／Supabase／PostHog／Stripe 工具鏈、PE／Authenticode 簽章：技術研究早報

> 2026 年 12 月 3 日｜機制、信任邊界、失敗反例與實驗限制

研究於 2026-12-02 夜間蒐集，12-03 00:15–00:30 深入分析與實驗，01:30 起整理交付；這是分段執行，不代表空檔也一直推理。文件版本以擷取當時為準：Lean reference 的 latest 自述 4.37.0-rc1；實際 Lean Web 小例子使用 4.36.0。文中的【來源事實】、【實測】、【設計】與【研究判斷】各有不同證據強度。

## 早報摘要與證據強度

- **Lean**：重點不是讓 AI 取代數學判斷，而是把候選證明壓縮到可審核的正式敘述、依賴與 proof term。已取得官方 Lean Web 穩定版 v4.36.0 的真正編譯診斷：正常定理無公理、`sorry` 依賴 `sorryAx`、錯誤命題被 `decide` 拒絕。不能把這個小例子當作 AI 解題成功率、mathlib 大專案或獨立 kernel 驗收。
- **SaaS 工具鏈**：可取的組合是 Vercel 執行可信伺服端、Supabase 保存身份／租戶與權益投影、Stripe 提供計費事件／物件、PostHog 做可丟失的觀測；四者不共享同一種「權威」。可靠性來自授權檢查、durable inbox、交易／業務冪等與 reconciliation，不是裝齊四個 SDK。SQLite/HMAC 合成實驗已驗證特定機制，沒有部署四服務。
- **PE／Authenticode**：必須分開 image digest、封裝內容的 messageDigest、signed attributes 的簽章輸入與憑證鏈信任。generic CMS 的 `A0`→`31` 簽名輸入差異已以真正 RSA 驗簽驗證；PE32／PE32+ 合成連續 section fixture 已驗證排除範圍與變異。**不代表 Windows、UEFI 或所有合法／惡意 PE 的相容性**。官方文件對 overlay 有實質措辭分歧；這一點不能被合成模型「證明解決」。

本報前兩題達到概念與架構研究的交付範圍，不代表實作已上線；第三題保留關鍵平台與特殊布局缺口，屬仍待完成的研究。網站驗收不替代研究驗收。

## 1. Lean：數學語言、證明與 AI 的驗證邊界

### 1.1 機制：程式、型別與證明不是三套互不相關的語法

【來源事實 L01、L04】Lean 同時是函數式程式語言與以 dependent type theory 為基礎的互動證明助理。一般程式定義計算；命題可表示成型別，證明是具有該型別的 term。dependent types 允許型別依賴值，例如長度為 n 的向量；它讓規格進入型別，而不是每個函數都自動安全。

使用者輸入的 notation、隱式參數、typeclass 與 tactic，先由 parser／elaborator 解析、補足與產生核心項。tactic 是產生 proof term 的工具，不是獨立的真理裁判。正常流程下 kernel 檢查該項是否具有正式敘述所指定的型別。AI 產生文字或 tactic，只是在搜尋候選項；是否「看起來合理」與是否被 kernel 接受是兩個問題。

【研究判斷】把 AI 放在候選生成／引理搜尋層，把正式題目與允許公理由人維護，通常比要求模型自述「我已驗證」更可稽核。但形式化、依賴選擇與工具鏈仍有成本；本次沒有衡量模型效率或節省費用。

查核依據：[L01] [L04]

### 1.2 什麼叫「通過」：由敘述、人為公理到 hostile proof 的分級

【來源事實 L02】官方 ValidatingProofs 明確分開「這個正式命題有證明」與「它就是想證明的命題」。最簡單反例是將安全條件寫成 `n ≤ n`，或者加上不可能成立的前提再證明蘊涵：證明正確，但沒有達成原需求。notation／typeclass／匯入定義改變也可能讓表面相同的題目代表不同命題。

建議審核層次：

1. **題目層**：人工對照量詞、定義、邊界條件與規格。固定可信 challenge，不能讓 AI 同時任意改題目和交答案。
2. **一般建置層**：觀察錯誤與警告；不能只看到編譯 exit 0 就視為沒有 `sorry`。`#print axioms 定理名` 檢查傳遞依賴，不只 grep 當前檔案。
3. **依賴層**：允許公理必須明列。標準的 `propext`（命題外延）、`Classical.choice`（選擇）與 `Quot.sound`（商型別相關）不是「沒有任何假設」，也不等同於 arbitrary `axiom False`。【L03】
4. **惡意輸入層**：官方將未審核 AI proof 視作可能惡意輸入。metaprogram／tactic 執行時能執行任意動作，不能只在含秘密的主機上匯入陌生套件再期待 kernel 保護檔案系統。【L02】
5. **高保證層**：依 L02 的適用前提使用 `lake comparator --paranoid`，隔離建置並與可信 challenge 比較正式定理及傳遞定義，限制允許公理、由多 kernel 檢查。這仍信任 challenge、隔離邊界、邏輯與檢查 plumbing；本機未執行 comparator 或任何獨立 checker，不能宣稱取得其保證。

L01 的「tactic bug 不破壞 kernel 正常 soundness」是一般 proof-term 流程；L02 提醒低階繞過、惡意執行與 .olean 處理的攻擊面。兩者不是互相推翻：前者說明設計分工，後者說明現實驗證與執行環境的額外前提。只引用前者會低估 threat model。

查核依據：[L02] [L03]

### 1.3 sorry、自訂 axiom 與 native evaluation

【來源事實 L03】`sorry` 是暫時填洞，會引入 `sorryAx`；它可用來構造任何型別，包括 False。自訂 axiom 也不是 kernel 替你證明的結果；kernel 是在已宣告的假設下檢查後續推論。

【版本核對 L01–L03】已快取的 `latest` reference 自述版本為 **4.37.0-rc1**，不是穩定版標籤。L02 明說 `Lean.trustCompiler` machinery 在 **4.35.0** 移除；L03 描述當前 `native_decide` 每次引入與該次計算對應的專用 axiom，可藉 `#print axioms`、`#check` 稽核。不能沿用舊文直接把所有 native 結果說成依賴同一個 `Lean.trustCompiler` 或 `Lean.ofReduceBool`。

`decide +native`／`native_decide` 將計算交給編譯後程式，信任範圍擴大到 compiler 與相關 `@[implemented_by]` 實作。運算快不代表 proof term 已完整還原成僅靠 kernel reduction 的證明。對照之下 `decide +kernel` 以 kernel reduction 求值，但不保證同樣效能或每種 Decidable 實例都能有效化簡。【L02】採用準則：若規範要求只接受特定標準公理，就不能把 native 專用 axiom 混入後仍標示「純 kernel 保證」。

查核依據：[L01] [L02] [L03]

### 1.4 真正的小型驗證：三種結果必須分開

【遠端實測：results.json】官方 `live.lean-lang.org` 的 `mathlib-stable` 選項自述 v4.36.0 with mathlib, cslib。輸入保存在 `lean-exact-tested.lean`；結果為：

```lean
theorem add_zero_demo (n : Nat) : n + 0 = n := by
  rfl
#print axioms add_zero_demo
-- 實際診斷：'add_zero_demo' does not depend on any axioms

theorem unchecked_demo : False := by
  sorry
#print axioms unchecked_demo
-- 實際警告：declaration uses `sorry`
-- 實際診斷：'unchecked_demo' depends on axioms: [sorryAx]

example : (1 : Nat) = 2 := by
  decide
-- 實際錯誤：Tactic `decide` proved that the proposition 1 = 2 is false
```

此檔最後一個宣告故意失敗，因此**整檔不是成功建置範例**；第一個正常定理與第二個 unchecked 定理的診斷分別可見。初次用自動輸入產生錯誤縮排，之後改以 URL 載入原始碼並重載取得正確內容；首次讀取訊息顯示 Loading，不作為成功證據，後續完整診斷才是收據。尚未測 Lean AI 自動證明／獨立 checker。

查核依據：[L04]

### 1.5 Nat、Int 與 BIOS／UEFI 程式規格的落差

【機制／研究判斷】Nat 是非負整數的數學模型、Int 包含負整數；不能把它們的算術定理直接套到固定寬度整數、指標、記憶體別名、對齊、MMIO 或 C undefined behavior。UInt8 的模數運算模型也不等於任意 C 編譯器與 UEFI runtime 的完整語義。要證明實際 BIOS 函數，需逐項建立數值寬度、溢位策略、輸入 buffer 邊界、資料布局與外部呼叫假設，再對照編譯與部署的實作。

**反例**：Nat 的「加一嚴格遞增」即使有證明，也不表示 8-bit counter 在最大值仍遞增；把外部 buffer 宣告成長度足夠的向量，也不會替讀檔 parser 證明輸入真的足夠。應將解析器檢查與資料表示不變量一起列入證明範圍。

查核依據：[L01] [L02]

### 1.6 版本與落地路線

【來源事實 L07–L09】Elan 選擇／管理 toolchain；Lake 管理專案、套件相依與建置。`lean-toolchain` 指定 Lean 版本，`lakefile.lean`／`.toml` 定義套件，`lake-manifest.json` 記錄 resolved dependencies。不要任意把現有 mathlib 專案升到最新版 Lean 再把相容性錯誤當證明錯誤；固定 toolchain、mathlib revision 與 manifest，CI 使用相同版本。Elan 的本機 override 還可能優先於專案 toolchain，排查時須檢查實際被選中的版本。【L08】

【採用建議】先做官方入門的命題／等式／歸納練習，再以 mathlib 已有引理處理一個明確小規格；接著加入無 sorry／公理 allowlist 的 CI，最後才導入隔離 AI proof 搜尋。若只是資料清理、需求常改或一次性低風險程式，測試、型別與 fuzzing 通常更快得到回報；若規格難以寫清楚，不要用形式證明掩蓋需求未定。

**缺口**：未做大型 mathlib 專案重建、獨立 kernel、AI 模型比較、實際 C／UEFI refinement。以上缺口不影響入門與信任邊界篇章，但必須隨篇保留。

## 2. Vercel／Supabase／PostHog／Stripe：權限與可靠計費工作流

查核依據：[L05] [L06] [L07] [L08] [L09]

### 2.1 先決定誰有權對哪個事實作主

| 層 | 建議責任 | 不可替代的邊界 |
|---|---|---|
| Browser | 顯示 UI、提交意圖、攜帶使用者 token | 前端 org_id、金額、success redirect 均非可信授權 |
| Vercel server runtime | 驗證身份、選租戶、建立 Checkout、驗證 webhook、受控 API | 部署成功不等於 RLS 正確；記憶體不是 durable inbox |
| Supabase Auth／Postgres | 身份驗證、membership、RLS、權益投影、交易與事件狀態 | 登入只是身份，不等於任意租戶存取；service admin 路徑須自行授權 |
| Stripe | 已驗證的計費事件及最新 Customer／Invoice／Subscription／Entitlement 物件 | Checkout 返回頁與瀏覽器事件不決定付款；active 不是所有帳款已清 |
| PostHog | 使用行為、漏斗、錯誤與延遲觀測 | 可能被擋／重送／漏送，不是金流帳本與存取控制資料庫 |

此表為架構判斷，邊界依 S01–S12 的服務機制推導，並非四服務整合實測。

查核依據：[S01] [S03] [S05] [S07] [S09]

### 2.2 身份、金鑰與 cache 三條容易混淆的線

【來源事實 S11】publishable key 可放瀏覽器，它識別應用／專案，不證明 caller 的使用者身份；RLS 與使用者 access token 決定資料權限。新的 publishable／secret key 不是 JWT；不可一律當成 Bearer JWT。新 secret key 與 legacy JWT `service_role` 要區分；不能只教讀者認字串前綴，還須核對實際 SDK 與 header。

【來源事實 S03】管理用 secret key 透過 service_role 具 bypassrls。文件同時提醒：若請求攜帶 signed-in user access token，會依該使用者 RLS 執行，即使 client 起初用 secret 初始化。故「所有 service-key client 請求必定 bypass」太粗糙。設計上應讓 server-admin client 與 user-session client 分開，避免 token/cookie 在共享 singleton 混入。

【來源事實 S02】Next.js `NEXT_PUBLIC_` 變數在建置時進 client bundle；將 secret 加此前綴就是外洩。更改部署環境變數不會回溯改變現有 build，preview／production 應隔離資料庫、Stripe mode／endpoint secret、PostHog project，還要留意建置快取的環境變數鍵。

【來源事實 S04】不要用未重新驗證的 `getSession()` 回傳 user 當授權憑據；`getClaims()` 驗證 token，`getUser()` 在需要即時使用者紀錄時向 Auth server 查詢。JWT 的 membership claims 可能陳舊，使用者可改的 `user_metadata` 不能作管理員授權資料。【S03】帶 `Set-Cookie` 的 SSR 回應若被共用 CDN／ISR cache，可能讓其他人取得錯誤 session；個人／租戶資料不共用公開 cache，cache key 要包含可信租戶邊界或直接不快取。【S04】

查核依據：[S02] [S03] [S04] [S11]

### 2.3 可落地的最小多租戶模型（設計，未跑 Postgres）

```text
users(id -> auth.users)
organizations(id)
memberships(org_id, user_id, role, PRIMARY KEY(org_id,user_id))
projects(id, org_id, ...)
subscriptions(org_id, stripe_account, livemode, stripe_subscription_id UNIQUE,
              state, paid_through, entitlement_until, reconciled_at, local_version)
webhook_events(stripe_account, livemode, event_id, payload, status,
               attempts, lease_until, last_error,
               UNIQUE(stripe_account,livemode,event_id))
billing_effects(business_operation_id UNIQUE, org_id, effect, period)
```

【設計】`users` 不是第二套密碼儲存；`memberships` 是 server 管理的授權關係。Browser 不能自行插入自己為 admin、不能更新 subscriptions 或 webhook_events。使用者從 server 建立 Checkout 時，server 先確認其組織角色，server 保存 customer/subscription 與 org 的對應，不依 webhook 中任意 user-controlled metadata 自動挑組織。

一個避免 membership policy 遞迴的基本方向：membership SELECT 只看自己的 user_id；project policy 再查該 membership，不讓 membership policy 反過來查 projects 或自身。以下為**未執行的 SQL 設計片段**，不是可直接複製部署的完整 migration：

```sql
-- 前提：RLS 已啟用、必要 schema/table grants 已逐表設定。
create policy membership_read_self on public.memberships
for select to authenticated using (user_id = (select auth.uid()));

create policy projects_read_member on public.projects
for select to authenticated using (
  exists (select 1 from public.memberships m
          where m.org_id = projects.org_id
            and m.user_id = (select auth.uid()))
);

create policy projects_update_admin on public.projects
for update to authenticated
using (exists (select 1 from public.memberships m
               where m.org_id = projects.org_id
                 and m.user_id = (select auth.uid()) and m.role = 'admin'))
with check (exists (select 1 from public.memberships m
                    where m.org_id = projects.org_id
                      and m.user_id = (select auth.uid()) and m.role = 'admin'));
```

`USING` 管舊 row 可否接觸，`WITH CHECK` 管新 row 能否留下，不能只寫前者。若不得更換 row 的 org_id，還需 immutable-org trigger／受控寫入介面；同時是兩組織 admin 並不自動有權移轉資料。membership 寫入使用受控 server／RPC 並做角色檢查；若使用 `SECURITY DEFINER`，需固定安全 search_path、限制 EXECUTE grants、審核 owner/bypass、禁止接受任意 user_id 當身份。此基本模型刻意不開放 admin 直接任意查所有會員；完整會員管理需另設受控介面。

**反例**：RLS 啟用卻 policy 寫 `auth.uid() is null OR ...`，會讓無身份請求通過。【S03】只在 UI 隱藏他組 org_id、不啟 RLS，也不能防直接呼叫 REST。測試必須用真 JWT、anon／member／admin、跨組織 CRUD，而不是 SQL owner 直接 SELECT。

查核依據：[S03]

### 2.4 可靠計費：durable acceptance 與業務完成分開

【設計依 S05–S08】建議端到端順序：

1. Browser 發送購買意圖；server 驗身份及 org 角色，從可信 catalog 決定 price，將 customer 對應到 org。
2. Server 建立 Checkout／其他寫入 API：對同一商業動作使用固定 `Idempotency-Key`，不要每次 retry 都新造 key。
3. Browser 回到 success URL，只顯示「正在核對」；由 server 提供已同步的付款／權益狀態。偽造 redirect 或漏掉頁面載入都不改變結果。
4. Webhook 使用 endpoint 專屬 signing secret 與**原始 bytes** 驗簽，檢查 SDK timestamp tolerance；驗簽前不要 parse→重新 JSON 序列化。Test/live、CLI secret、不同 endpoint secret 不可混用。【S05、S06】
5. 驗證後以 `(account,livemode,event_id)` 唯一鍵 durable 寫入 pending inbox。**只有 commit 成功才回 2xx**；已收過的同一事件可安全回 2xx。儲存失敗回非 2xx，不能先標 done 然後吞錯。
6. Worker claim pending／expired lease，按 subscription 分區序列處理並重試。對 entitlement snapshot 取 Stripe 當前物件，再以本地 transaction 寫入 projection＋業務效果＋processed。對 paid invoice 的一次性給額，使用 `invoice_id:grant:period` 等業務操作唯一鍵；不能只靠 event ID。
7. Worker 已 durable 接受但尚未完成時 webhook 仍可回 2xx；這不是「失敗卻回成功」，因為 pending 狀態有可復原責任。若只把事件放 RAM 然後回 2xx，程序死掉就遺失。
8. 定期 reconciliation 比對 Stripe 與本地；監控 inbox backlog、最大 age、失敗原因、補償／死信。User facing entitlement 到期應有明確 grace／fail-closed 或 fail-open 商業政策，不以 PostHog event 補帳。

**兩種冪等不同**：S08 的 Stripe API v1 key 在 endpoint 開始執行後保存回應（包括 500），有保留期限／參數一致性限制；API v2 語義另述。這不替 webhook 接收端去重，也不自動保證你的外部寄信／發額只一次。Inbox 去重擋同一 Event 的重送；不同 Event 仍可能代表同一商業效果。反過來把 `(subscription_id,event_type)` 永久去重，會丟掉日後真正的 subscription.updated。必須用業務效果的識別鍵，而非用物件型別過度去重。【S05、S08】

**亂序不是比 timestamp 大小就好**：S05 明說不保證事件順序，snapshot event 的 created 秒數可能相同，不可當順序或去重依據。使用「取最新物件＋序列 worker＋reconcile」可降低 stale snapshot 回寫，但仍有 upstream 在讀取後又變更的競爭；本地 row version CAS 不等於 Stripe 有提供單調全域版本。這是 eventually consistent 的設計，不能宣稱線性一致或 exactly-once delivery。

**active 不等於全額已付**：S07 說 invoice finalization failure 時 subscription 仍可能 active；trial、past_due、unpaid、cancel_at_period_end、退款／爭議都需要產品政策。可採 Stripe Entitlements 的 provisioning 訊號或自訂 paid_through＋grace 投影，但必須說清楚誰決定當前可用功能，不能用一個 `active=true` 代表所有情況。

查核依據：[S05] [S06] [S07] [S08]

### 2.5 本機合成實驗的結果與不能外推的範圍

【實測 probe_phase2.py／results.json】自建 HMAC 原始 payload 驗證成功；重新序列化的相同 JSON 意義、過期 timestamp 均被此模型拒絕。SQLite inbox 同事件重送只一筆；在 subscription update 後、mark done 前注入例外，交易 rollback 得 subscription=none、inbox=pending、effect_rows=0。重試及另一個舊事件後，最終 inbox=2、effect_rows=1、credits=100、subscription=active。

這只驗證自有模型的「raw bytes 敏感性、transaction rollback、事件／業務鍵去重」；不是 Stripe SDK 簽章相容性測試，不是 Postgres RLS，不是四服務部署。SQLite 用記憶體資料庫，未證明斷電 durability；canonical state 是合成輸入，沒有並行 Stripe API race 實測。不能把序列實驗說成多區 exactly-once 系統。

查核依據：自有合成實驗，參見文末程式與結果附件。

### 2.6 觀測、隱私、可靠性與成本

【來源事實 S09–S10】PostHog autocapture／session replay 與應用事件要分開設計。建議預設不錄 billing／身份與客戶文件頁，mask text／inputs、清理 URL query、剝除 email／token／invoice 細節，以伺服端匿名化 ID 串接漏斗。`before_send` 是最後一道 SDK 過濾，不等於所有來源與 replay 都經同一 hook。Consent 與 cookieless 是不同問題，不能把「沒 cookie」直接等同法律上無須同意；本報不提供司法管轄區法律結論。若失去 consent，授權與金流仍須獨立運作。

【設計依 S01、S12】Function 有生命週期與 timeout；暖實例記憶體不可靠，背景工作需要持久佇列／worker，非 request-return 後繼續跑的希望。Function region 靠近 Postgres 降低每次 round-trip；跨區資料庫與外部 API 次數可能比 JS 執行快慢更重要。連線池模式要對照 transaction／session 使用方式；本次未部署驗證 pooler 或負載，不列具體吞吐量。

【成本判斷】依 CPU／memory／request／egress、DB compute／storage／backup、PostHog event／replay retention、Stripe payment／billing 與稅務退款等構成觀測單位成本；另算異常重試與人工修帳。未逐一查核現行報價，不列價格、不承諾免費或省多少。低量 MVP 可先保留 Auth＋DB＋付款，暫不加 replay；高一致性／長工作流程可選常駐 worker／獨立 queue，而不是硬塞在 serverless request。

**採用／停止條件**：未通過跨租戶測試、重送／斷點恢復、亂序 reconciliation、secret 掃描與 preview 隔離前，不開正式收費。若隊列 age 長到影響已付客戶、或偵測到 entitlement 與付款差異，就停止自動擴權並人工／自動 reconcile。此研究給的是架構與驗收清單，不是正式收款認證。

## 3. PE image digest、SignedData、OID 與 signedAttrs：位元組與信任層級

查核依據：[S01] [S09] [S10] [S12]

### 3.1 四個檢查層，不是一個「SignedData digest」

```text
PE 磁碟 bytes --[PE hash 規則]--> image digest
   比對 SpcIndirectDataContent.messageDigest : DigestInfo
SpcIndirectDataContent --[profile 指定內容範圍]--> content hash
   比對 authenticated/signed attribute 的 messageDigest
DER SET OF authenticated/signed attributes --[SignerInfo 演算法]--> signature
   以 signer public key 驗數學簽章
certificate chain + EKU/usage + validity + revocation + timestamp + platform policy
   才決定是否信任／允許執行
```

【來源事實 P02、P04、P05、P09】`SignedData.digestAlgorithms` 是演算法集合，不是 digest bytes；`SignerInfo.digestAlgorithm` 指這位 signer 的 digest 演算法；`SpcIndirectDataContent.messageDigest.digest` 是 PE image digest；signed attribute messageDigest 是封裝內容 digest；憑證內的 signatureAlgorithm 是 issuer 簽憑證用的演算法。不能只問「SignedData hash 等於 SHA256(file) 嗎」而未指欄位。

CMS 允許多 signer；2008 Authenticode P02 的單 signer／單 digest profile 不可外推成所有 CMS 一般限制，也不能當成所有現代 Windows nested signatures 的完整規範。

查核依據：[P02] [P04] [P05] [P09]

### 3.2 PE 磁碟布局與 hash 範圍

【來源事實 P01、P02】由 DOS `e_lfanew` 找 PE signature，再加 COFF header 到 Optional Header。必須先看 Magic、SizeOfOptionalHeader 與 NumberOfRvaAndSizes，不能只看 CPU 名稱猜 PE32／PE32+。

相對 **Optional Header 起點 O**：

| 欄位 | PE32 | PE32+ |
|---|---:|---:|
| CheckSum | O+64，4 bytes | O+64，4 bytes |
| DataDirectory 起點 | O+96 | O+112 |
| Security/Certificate Table entry（index 4） | O+128，8 bytes | O+144，8 bytes |
| 上項 Size 欄位 | O+132，4 bytes | O+148，4 bytes |

P02 的 132／148 是該 entry 的**第二個 ULONG／size**，不應誤指整筆 entry 開頭；P01 的 128／144 與此並不矛盾。所有 offset 都要先說相對誰。Security Directory 的第一個 DWORD 是 **file offset，不是 RVA**，因為憑證表不隨 image 映射入記憶體。【P01】

P02 簡化程序：hash headers 但跳過 CheckSum 與 Security Directory entry；sections 按 PointerToRawData 遞增排序，使用 SizeOfRawData 而非 VirtualSize；最後按其 remaining-data 程序處理額外資料，排除 Attribute Certificate Table。因此 image digest 不是整檔 SHA-256。

WIN_CERTIFICATE 前 8 bytes 為 little-endian `DWORD dwLength; WORD wRevision; WORD wCertificateType`，再跟 payload。dwLength 包含 header；步進用 round-up 到 8-byte multiple，不能只依 dwLength 直接跳到下一筆。需驗證 dwLength>=8、entry 不越界、總長度、對齊、pointer+length 不溢位、不與 header/section 重疊。遇不支援的布局要拒絕／交成熟實作，不把截斷資料默默 hash 成另一個結果。【P01；拒絕策略為研究判斷】

查核依據：[P01] [P02]

### 3.3 重要來源分歧：overlay 不可一句話帶過

- P01 的 PE image hash 說明段落寫最後 section 後的資訊不納入。
- P02（**2008-03-21、v1.0**）具體步驟 14 卻要求 hash remaining data，長度為 `file_size - certificate_table_size - SUM_OF_BYTES_HASHED`；它也明說程序簡化、適用 almost all，不保證所有檔案。
- 本階段讀取的 osslsigncode `pe.c`（P10，抓取時 master 的檔案 hash 已留收據）`pe_digest_calc_bio` 是按磁碟連續範圍跳過 checksum／directory，再 hash 到 sigpos／fileend，普通尾端憑證布局會包含其前面的 overlay。它不是 P02 對所有 section 排序的逐字實作，不能拿它來宣稱所有畸形／非連續布局都一致。

【研究判斷】對連續 sections＋尾端 certificate 的常見形狀，P02 的具體範圍與 P10 實作支持「不能任意改動 certificate 前 overlay 而期待 digest 不變」。本次合成 fixture 也只驗證這個模型。**沒有 Windows ImageGetDigestStream／WinVerifyTrust 的實測，故來源間的廣義描述分歧與特殊布局仍未定案。** 正式 parser 不應把 P01 一句 overlay 排除文字當 universal algorithm，也不應把 P02 的 SUM 當最後 raw end；section 有洞／重疊時這些不是同一值。

這是第三題的重要 evidence gap；若交付要求是實作可接受任意 PE 的驗證器，不能標完成。若只交付概念與受限模型，需醒目保留限制。

查核依據：[P01] [P02] [P10]

### 3.4 CMS 與歷史 PKCS#7 的內容 digest：差在包裝，不只換名字

【來源事實 P04 §5.2.1、§5.4；P09 §9.3；P02】

```asn1
-- CMS
EncapsulatedContentInfo ::= SEQUENCE {
  eContentType OBJECT IDENTIFIER,
  eContent [0] EXPLICIT OCTET STRING OPTIONAL
}
-- historical PKCS#7
ContentInfo ::= SEQUENCE {
  contentType OBJECT IDENTIFIER,
  content [0] EXPLICIT ANY DEFINED BY contentType OPTIONAL
}
```

CMS digest 對象是 eContent OCTET STRING 的 **value octets**，不含 OCTET STRING 自身 tag／length。假如裡面放的是 DER SEQUENCE，那個 SEQUENCE 的 tag、length、value 都是 OCTET STRING 的 value，因而都納入 hash。

歷史 PKCS#7 若直接以 SEQUENCE 作 content，RFC2315 §9.3 取的是該內容值的 contents octets，不含 SEQUENCE 自身的 tag／length。RFC5652 §5.2.1 用 receipt SEQUENCE 明示此差異，也明列 Authenticode 的 OID 與相容性策略。P02 把 SpcIndirectDataContent SEQUENCE 直接置於 ANY content。因此對這個歷史 encoding，content digest 的規範推導是 **SpcIndirectDataContent 外層 SEQUENCE 的 value octets**；不能直接照 generic CMS OCTET STRING 內整段 DER 計算。

【限制】此結論是 ASN.1 定義＋兩份 RFC 的規範對照，**未以真正 Authenticode 樣本跨 Windows 實測**；不能把任何自稱 CMS／Authenticode 的檔案硬套同一 slice。先辨認實際 tag 與 profile，拒絕不支援 encoding；本機 generic CMS probe 只用 id-data，不測此歷史分支。

查核依據：[P02] [P04] [P09]

### 3.5 signedAttrs 的精確 DER 規則

【來源事實 P04 §5.3–5.6、§11.1–11.2；P09 §9.3】wire 中是 `[0] IMPLICIT SignedAttributes`，通常 tag **A0**；簽名輸入要用 **DER SET OF** 的完整 encoding，tag **31**，包含 length 與所有 Attribute DER bytes，不是把 A0 原封不動送驗簽，也不是只 hash attribute value。

對已驗證為 canonical DER 的輸入，tag 替換可展示此差別；一般 parser 還須檢查 DER definite/minimal length、SET OF 以成員完整 DER lexicographic 排序、attrValues 的 SET 編碼。不能對任意 BER bytes 隨手換第一 byte 就認定 canonical。CMS 其餘部分可 BER，不代表 signedAttrs 可隨意 BER。

非 id-data 的 CMS 必須有 signedAttrs；有 attrs 時至少有 content-type 與 message-digest，值要與 eContentType／實際 content digest 一致。這兩種 attribute 各只允許一個 instance，attrValues 各一個值；不能實作 first-wins／last-wins 對重複欄位產生歧義。這**不表示每種未知 attribute OID 一概不可重複**，應依各 attribute 規範處理。Countersignature 有例外：不能照搬一般 content-type 規則。

P02 原文稱 contentType attribute 「contains a messageDigest OID」存在可疑錯置；P04 的規範明確要求 content-type 的值是被簽內容類型，P02 自己的 ContentInfo 類型則是 SPC_INDIRECT_DATA。後續文章應指出此舊文件限制，不照抄該句為正確 byte rule。

查核依據：[P02] [P04] [P09]

### 3.6 OID 必須對位置解讀

| OID | 位置／角色 |
|---|---|
| 1.2.840.113549.1.7.2 | 外層 contentType：signedData |
| 1.3.6.1.4.1.311.2.1.4 | Authenticode ContentInfo：SPC_INDIRECT_DATA |
| 1.3.6.1.4.1.311.2.1.15 | SpcIndirectDataContent.data.type：SPC_PE_IMAGE_DATA |
| 2.16.840.1.101.3.4.2.1 | SHA-256 digest algorithm |
| 1.2.840.113549.1.9.3 | content-type attribute 的種類 OID（其值另有 OID） |
| 1.2.840.113549.1.9.4 | message-digest attribute 的種類 OID（其值為 OCTET STRING） |
| 1.2.840.113549.1.1.1 | rsaEncryption；可出現在 RSA 公鑰／本次 SignerInfo algorithm，不能憑名字說這裡在加密 PE |
| 1.2.840.113549.1.1.11 | sha256WithRSAEncryption，常見於以 SHA-256/RSA 簽憑證等 AlgorithmIdentifier，不等於 digest OID |
| 1.2.840.113549.1.1.10 | RSASSA-PSS；須解析相關參數，不能當 PKCS#1 v1.5 相同處理 |

【P02、P04、P07、P09；SHA256 與 rsaEncoding 實例亦見 results.json】本次生成的 CMS `digestAlgorithm` DER 是 `300b0609608648016503040201`；`signatureAlgorithm` DER 是 `300d06092a864886f70d0101010500`。前者 SHA256 parameters absent，後者 rsaEncryption parameters NULL。這是實際 tool output，不代表所有 algorithm parameters 均可任意 absent／NULL 互換。PSS 的 hash、MGF hash、salt length 與 trailer 另有規則，本次未做跨演算法驗證。RSA v1.5 不是直接「拿私鑰加密 digest」那麼簡單，還有 EMSA encoding／DigestInfo 與 padding。【P07】

查核依據：[P02] [P07]

### 3.7 可重現實測與反例

【本機實測 probe_phase2.py；結果 results.json】使用 **/usr/bin/openssl = LibreSSL 3.3.6**，不是 P08 文件的 OpenSSL 3.0 runtime。實際 command returncodes、stdout、stderr 已留；未憑另一版本手冊推測安裝行為。

**CMS id-data**：產生本機自簽 RSA fixture；messageDigest 與 embedded content SHA256 一致。對 DER SET（31）驗簽成功，對 context tag（A0）驗簽失敗；改內容 byte 後 cms verify 失敗。`cms -verify -noverify` 可過，但預設 chain verification 因自簽不信任而失敗，直接示範「數學完整性成立，不等於 trusted publisher」。`-noverify` 不等於跳過內容簽章；本次變異內容仍被拒絕。沒有撤銷、時間戳、EKU、Windows 或 firmware 測試。

**PE32／PE32+ 合成模型**：sections 的 header 次序刻意與 raw offset 相反，模型排序後取 raw ranges。checksum 或 certificate payload 改動，image digest 不變但整檔 hash 變；section 或 certificate 前 overlay 改動，image digest 改。兩格式分別保存 offset／實際 ranges／hash。`dwLength=7` 與重疊 section 被受限 parser 拒絕。fixture 內 certificate payload 為 `NOT-PKCS`，不是可被任何 Authenticode verifier 接受的 signature。

首次 PE probe 失敗原因是自有 fixture 把 17-byte 字串塞入 16-byte slice，Python bytearray 因而增長，EOF 檢查正確拒絕。已保留 `首次失敗的私有回執`，修成 16 bytes 後重跑三類 probe 全過。這是測試程式修正，不是平台容忍畸形輸入的證據。沒有隱藏初次失敗。

查核依據：[P08]

### 3.8 採用準則、替代方案與未解處

- 目的若是檔案傳輸完整性，整檔 hash 有其價值，但不是 Authenticode image digest；要驗發布者則用成熟平台驗證 API／工具，不能只比 hash。
- 自寫 parser 適合教育、分層診斷與 fuzzing，正式驗證器需完整 bounds／多憑證／nested／timestamp／撤銷／信任政策與惡意樣本測試，最好差異測試多實作。
- **WinVerifyTrust、Secure Boot 放行與 CMS verification 是不同判定**。P06 UEFI 官方頁 403 未讀，不引用其章節當已核對證據；目前無 firmware trust database／dbx／平台策略測試，不能作相容性結論。
- 尚未解決特殊 PE layout 的 Windows 實際 digest 行為；未測歷史 Authenticode 真樣本、PSS、timestamp、revocation。這些不是 generic CMS／合成 PE 成功可替代的驗收。

查核依據：[P03] [P05]


## 三題如何接成一個工程工作流

【研究判斷】共同問題是「誰能提出候選，誰能作最後判定」。Lean 的 AI／tactic 提供候選而 kernel 在指定公理下檢查；SaaS 的 browser 提交意圖而可信伺服端、RLS 與計費投影決定權限；PE 的 hash、數學簽章與平台信任各有不同判定範圍。這是工程類比，不是三種機制互相提供安全保證。

- 對 BIOS／UEFI 工具，先把 PE parser 的 bounds／欄位規格寫清楚，用測試與 fuzzing 找反例，再選小且穩定的不變量形式化；不能拿 Nat 定理代替 C parser 與平台 API 驗證。
- 若做簽章分析 SaaS，租戶隔離與原始檔保密先於行為追蹤；不把 PE／憑證全文傳 PostHog，不讓付費 redirect 決定解析權限。應用層簽章判讀與平台允許執行分別標示。
- 正式採用的順序：固定規格與版本 → 負向樣本與故障注入 → 對照成熟實作／真平台 → 才擴大自動化。只要規格變動、隔離失效或平台行為未解，就停止把局部通過提升為完整保證。

## 實驗重現與尚未完成的研究

附件程式只使用 Python 標準函式庫與已安裝的 `/usr/bin/openssl`；在自行建立的隔離資料夾執行 `python3 probe_phase2.py`。它會於該資料夾產生本機測試私鑰、合成憑證與測試輸出，不會連線服務或部署程式。不要將新產生的 private-fixtures 目錄上傳。原測試 runtime 是 LibreSSL 3.3.6，其他版本可能有不同 CLI／encoding；相同機制結果不要求隨機 RSA 產物逐 byte 相同。

Lean 附件含故意失敗命題；正常定理、sorry 警告及錯誤命題診斷已保留在 results.json。它不是一份全檔 build 成功的程式。native／UInt8 第二次遠端嘗試未取得有效結果，沒有列為實測。

研究驗收：Lean 的概念、工具鏈與信任邊界，以及四服務的架構／失敗處理篇章已具備可決策內容；未宣稱交付生產實作。PE／Authenticode 的特殊布局 Windows digest、歷史簽章真樣本與 UEFI 平台交叉驗證仍未完成。UEFI 官方來源原請求 403，未讀，不能用來源標籤冒充證據。這些缺口明確保留，不以 CMS 或合成 PE 的成功取代。

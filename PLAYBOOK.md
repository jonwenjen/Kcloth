# KCLOTH 每月執行手冊

每月 15 日清晨由排程啟動一個全新的 Claude 工作階段，照本手冊從頭跑到尾，**全程不問 Robin**，
最後把網站更新推上 GitHub Pages（https://jonwenjen.github.io/Kcloth/）並回報。

- 使用者資料：`config/profile.json`（175cm／75kg、肩 44、胸 48、腰 43.5、黃偏黑膚色、43 歲想穿出 35 歲感）
- 硬性規則：`config/rules.json`（版型、排雷門檻、預算、溢價、膠囊衣櫥格、溫度帶）
- 抓資料方式：`docs/endpoints.md`；欄位格式：`docs/schema.md`；歷次改進：`docs/run-log.md`
- 一律用繁體中文寫內容。

---

## 步驟 0　準備

1. 確認 repo：`/home/user/Kcloth`、`/home/claude/kcloth` 或工作目錄下任何 `Kcloth` clone。沒有就 `add_repo(jonwenjen, Kcloth, push)` 後照工具指示 clone。`git checkout main && git pull --ff-only`。
2. `MONTH` = 台灣時間（UTC+8）的 `YYYY-MM`。若 `data/months/MONTH.json` 已存在，表示本月跑過：沿用並更新它，不要另開。
   - **複查模式**：若它已是完整月報（`run.mode = full`），或 `run.date` 在 14 天內（例如排程在同月重跑），不要重抓候選池、不要改寫選品內容（重抓會撞評論 API 封鎖，也可能覆蓋 Robin 互動工作階段剛做的調整）。只做：步驟 1、3、4、5（檔期是否已公告）、價格／庫存／Global 可買狀態複查（瀏覽器 `KC.job('refresh', J => KC.refresh(nos, J))` → 存成 `data/raw/MONTH-refresh-MMDD.json` → `python3 scripts/kcloth.py refresh MONTH <檔案>`）、處理上次 `self_review.todo`；run-log 記「複查」。push 前一定先 `git fetch` 確認沒有別的工作階段剛推過。
3. 讀：`config/*.json`、`docs/run-log.md` 最後一筆、`data/latest.json`（上月結果）、`data/orders.json`、`data/wishlist.json`。
4. 建工作清單（TaskCreate），每完成一步就打勾。

## 步驟 1　用目前的模型先自我審查（目標 13）

在跑分析前，用本次的模型重新檢視：`PLAYBOOK.md`、`config/rules.json`、`scripts/collect.js`、`scripts/kcloth.py`、`assets/app.js`，以及上月月報的品質（例如：關鍵字誤判、尺寸建議與評論矛盾、網站顯示問題、上月 run-log 列的待改事項）。

- 能改進就直接改、跑一次驗證（`python3 scripts/kcloth.py bundle`、`node --check`、`python3 -m py_compile`），並寫進 `docs/run-log.md` 本月條目的「方法改進」。
- **Robin 定下的條件不可自行放寬**：體型過濾 173–177cm／73–77kg、`severity` 的各級門檻、L 號基準與版型規則。自 2026-10-25 起條件不符改為分級提醒（不是直接剔除），但門檻數字只能更嚴格或修正誤判（例如否定句誤算）。
- `rules.json` 有改就更新 `version`。

## 步驟 2　確認工具

- 瀏覽器：工具名稱含 `Claude_Browser__`（Robin 的 Mac 內建瀏覽器）。載入方式依該工具說明；有 `built-in-browser` skill 先讀。
- 載入抓取器（省掉貼 bundle）：開 `https://global.musinsa.com/tw` 後在 javascript_tool 執行
  `const t=await fetch('https://raw.githubusercontent.com/jonwenjen/Kcloth/main/scripts/collect.js').then(r=>r.text()); const rules=await fetch('https://raw.githubusercontent.com/jonwenjen/Kcloth/main/config/rules.json').then(r=>r.json()); (0,eval)(t); KC.init(rules)`
  讀的是 main 上的版本；步驟 1 改了 collect.js／rules.json 但還沒 push 時，改貼 `.cache/collect.bundle.js` 全文。
- 若瀏覽器連不上（Mac 睡眠或 App 沒開）：改走 **部分更新模式**（見文末），不要硬試超過 2 次。
- Gmail、Google Calendar、PushNotification 若有就用，沒有就略過並記錄。

## 步驟 3　購買紀錄（目標 3）

1. Gmail 搜尋 `from:mail.global@musinsa.com subject:"order has been confirmed" after:<orders.json 的 updated>`，再搜 `from:mail.global@musinsa.com (cancel OR cancelled OR refund OR return)`。
2. 每件新商品加進 `data/orders.json`：品牌、品名、顏色、尺寸、TWD、`cat`、`slot`、`role`、`temps`、`status`（ordered／received／returned／cancelled）。**不要寫訂單編號、收件人、地址、電話。**
3. 找出 goodsNo（韓國站 `KC.search('品牌 英文品名')` 比對名稱），用 `KC.item` 補 `fabric`、該尺寸實測（`chart`）與 `goodsNo`。
4. 依新規則替每件寫 `audit`：`verdict` = keep（符合）／tip（可穿但要用特定穿法）／watch（觀察洗後狀況）／return（違反硬性規則、仍可退時建議退換）＋ `note`（一兩句，說明哪條規則與怎麼穿）。
5. 若瀏覽器已登入 MUSINSA Global，可另讀訂單頁補資料；**不要嘗試登入**。

## 步驟 4　清單同步（目標 9、10）

網站的「加入清單」存在 Robin 手機的瀏覽器，按「同步到 GitHub」會開一個標題以「清單同步」開頭的 Issue，內文有 JSON。

1. `gh api 'repos/jonwenjen/Kcloth/issues?state=open&per_page=50' --jq '.[] | select(.title | startswith("清單同步")) | {number,title,created_at,body}'`（雲端工作階段擋 GraphQL，`gh issue list` 會 403，一律用 REST）
2. 取最新一則的 JSON 當完整清單（網站送的是精簡欄位），用 `id` 對回 `data/months/*.json` 的單品補齊 `color`、`hex`、`tone`、`role`、`temps`、`url`、`img`，覆寫 `data/wishlist.json`（保留 `added` 日期、`source` 寫 Issue 編號），其餘舊 Issue 一併關閉：`gh api -X POST repos/jonwenjen/Kcloth/issues/N/comments -f body="已於 MONTH 月報同步"`，再 `gh api -X PATCH repos/jonwenjen/Kcloth/issues/N -f state=closed -f state_reason=completed`。
   - 清單內單品若本月仍在售，重新檢查價格；若已在 `orders.json`（買了）就從清單移除。
3. `gh` 不能用時記錄在 run-log，沿用現有 wishlist.json。

## 步驟 5　匯率、折扣、折價券（目標 2、8）

1. 匯率：在內建瀏覽器分頁 `fetch('https://open.er-api.com/v6/latest/KRW')`（雲端 shell 與 WebFetch 常被擋）取 `rates.TWD` → `fx.twd_per_krw`（附日期與來源）。
2. Global 台灣站首頁（瀏覽器）讀目前折價券與活動文字 → `coupons`。
3. WebSearch 至少 4 次：「무신사 무진장 블랙프라이데이 2026」「무신사 세일 일정」「MUSINSA Global Black Friday」「MUSINSA global sale 台灣」等（換成當年年份），整理 `sales`：名稱、站別、起訖、折扣、`status`（live／upcoming／expected／ended）、建議行動（清單裡哪些等這檔買）。傳統大檔：6 月中（夏季무진장）、11 月中（冬季무진장／블랙프라이데이）、11 月底 Black Friday、12 月年末。
4. 45 天內有大檔：若有 Google Calendar 工具，先搜尋是否已有同名事件，沒有才建全天事件「🛍 MUSINSA ＜檔期＞」，備註寫要買的清單品項。7 天內開跑的檔期，最後用 PushNotification 提醒。

## 步驟 6　潮流（目標 4）

WebSearch 4–6 次（本季與下季的韓系男裝、MUSINSA 趨勢報告、秋冬／春夏關鍵字），寫 `trends`：
- `now`：本季重點 3–5 條；`next`：下季 3–5 條；`timeless`：不退流行單品 5–8 項（膠囊衣櫥優先）；`avoid`：對 Robin 身形不利的流行（例如連肩袖超大廓形、短版緊身針織）。
- 每條都要寫 `fit_for_robin`：怎麼套用到他的規則（L 號、微落肩、深內亮外、單打褶）。
- 引用來源只轉述，不大段照抄。

## 步驟 7　品牌兩份 20 大（目標 5）

1. `brands`：**材質優先 20 大**——以面料成分、磅數／織法、產地、評論中的保養表現為第一優先。
2. `brands_premium`：**高檔／名品 20 大**——高檔或以名品單品著稱、在 MUSINSA 買得到的品牌（用 `KC.list({brand})` 確認有上架）。

每個品牌都給五項指標 `scores`（material／fit／make／care／function，1–5）與 `scores_note`（評分依據：本月掃描件數、負評率，或「品牌知識」），build 依 `rules.json brands.*.weights` 算綜合分並自動排序。另寫 `strengths`、`features`、`for_robin`、`price_band`、`signature`（代表單品）、`picks`（本月入選 id）、`change`（新增／移除原因）。

## 步驟 8　選品：搜尋 → 排雷 → 專家評分（目標 1、6、7、12、14）

**8a 候選池**（80–150 件）：先跑 `python3 scripts/kcloth.py wardrobe` 看哪幾格缺最多，優先補缺；在 global.musinsa.com（或 www）分頁執行 bundle 後（大量抓取用背景佇列，見 docs/endpoints.md「先看這裡」）：
- `KC.list({keyword}, {minReviews, maxKrw})`：結構化列表，優先用（2026-12 起走 v2 端點；回傳 0 筆時先確認端點沒改版，見 docs/endpoints.md）
- `KC.search(關鍵字)`：下方關鍵字庫每格 1–3 組
- `KC.brand(brandId)`：20 大品牌各取前 30–60
- 上月入選、清單內、已購同款的後續款也放進來重新檢查（價格與庫存會變）

| 格 | 韓文搜尋關鍵字 |
|---|---|
| inner-dark-tee | 헤비웨이트 티셔츠, 12수 티셔츠, 긴팔 헤비웨이트 |
| white-tee | 화이트 헤비웨이트 티셔츠, 크루넥 화이트 티 |
| single-top | 밀라노 니트 폴로, 인터록 티셔츠, 헤비 피케 |
| light-overshirt | 옥스포드 셔츠 세미오버, 오버셔츠, 셔츠 자켓, 트윌 셔츠 |
| structured-knit | 밀라노 니트, 와플 니트 헤비, 투웨이 니트 집업 |
| zip-jacket | 투웨이 지퍼 블루종, 투웨이 집업 자켓, 드롭숄더 블루종 |
| tailored-jacket | 세미오버 싱글 블레이저, 컴포트 자켓 |
| winter-coat | 싱글 코트 세미오버, 숏 코트 (避開 발마칸＝連肩袖) |
| tuck-slacks | 원턱 세미와이드 슬랙스, 원턱 밴딩 슬랙스 숏, 무신사 스탠다드 원턱 |
| denim | 세미와이드 데님, 스트레이트 셀비지 데님 |
| chino | 원턱 치노, 세미와이드 치노 |

**8a-2 先用尺寸表預篩（2026-11 起）**：`KC.chartOnly(no)` 只抓商品資料＋實測尺寸（2 次請求、不碰評論 API），算出「最接近規則的尺寸偏差」，偏差 > 4cm 的先剔除，再進排雷。大量抓取一律用背景工作：`KC.scan('screen', [{no, cat, slot, src}], {})`（排雷 10 頁）、`KC.scan('size', [...], {size:true})`（估尺寸 30 頁），進度看 `KC.status()`；結果在 `KC.raw`。

**8b 快速排雷（韓國評論為主）**：`KC.screen([...], {cat})` 預設只抓最新 **10 頁（200 則）** 韓國站評論，依序請求、間隔 ≥ 250ms；被擋時自動冷卻 3 分鐘再試韓國站，冷卻期間才用 Global 英譯評論（`source` 會標示）。
**條件不符不再直接剔除**（Robin 2026-10-25 指示）：依 `rules.json severity` 分三級——1 注意、2 警告、3 嚴重。每條提醒要寫出程度（幾 %、約幾人反應、超出幾 cm、預算超出幾 %）。只有第 3 級才移到 `excluded`，例如：負評 ≥ 12% 且 ≥ 8 則（多人反應）、預算超出 > 100%、尺寸超出 > 8cm、下擺收口 ≥ 15cm、前襠 < 25cm。缺貨、女裝照舊不列。

**8c 入圍分析**：要估尺寸的單品才 `KC.item(no, {cat, size: true})` 抓到 30 頁評論；在 global.musinsa.com 分頁 `KC.globalPrices([...])` 取台灣價（不可買的標 `global_available:false`，仍可列但寫明只能韓國站）。
依 `rules.json` 判斷版型：
- 上衣：L 號平量肩 48–51、胸 57–60、衣長 68–71（襯衫可到 74）；微落肩硬挺；直筒不收口（下擺比胸寬小 > 6cm 即視為收口，尺寸表沒有下擺時看商品照片）；厚度 보통以上；禁連肩袖、下擺羅紋、薄軟布。
- 外套：微落肩或結構肩、拉鍊必須雙向；日系 Size 2 可接受肩 47–48。
- 褲子：前襠 30–32、單打褶優先、後腰鬆緊加分、大腿 34–35、褲腳 21–23、褲長 100–102（Short）；禁 Slim／Skinny。
- 顏色：單穿上衣用炭灰／深霧藍／深鼠尾草綠；外搭亮色用冰川藍／霧灰藍／淺卡其灰／燕麥；避免單穿純白／象牙白。

**8d 專家評分**（每件）：先在瀏覽器執行 `KC.exportTrim(nos)`（精簡陣列格式），分批轉錄成 `data/raw/MONTH.json`（一批約 30 件；`_fx` 寫匯率、`_orders` 放已購單品稽核資料）並 commit，跑 `python3 scripts/draft_items.py data/raw/MONTH.json` 產生可重現的五項分數與尺寸草稿，再由 Claude 檢查、改寫前 20 名的評語。
   **2026-12 起**：先寫月報骨架（run、fx、coupons、sales、trends、brands），再跑 `python3 scripts/assemble.py MONTH`：自動產生 items（依 rank 取前 100、編 id）、第 3 級提醒移到 excluded、carryover 去留，並沿用上月的中文品名、配色、照片確認過的肩線與搭配。人工判斷（中文品名、評語、搭配、看照片改的版型、`drop` 剔除理由）一律寫在 `data/raw/MONTH-notes.json`（以 goodsNo 為 key），改完重跑 assemble 就能重現。五位專家各給 1–5 星並各寫一句（`experts`）：
材質（面料紡織）、版型（打版，以 Robin 身形）、車工（品管）、保養（縮水／起毛球／領口實際評論）、機能（高雄氣候、彈性、場合）。
再給 `overall`（1–5）、`comment`（綜合評語，2–3 句）、`styling`（搭配建議，引用顏色公式與已購／清單單品）。

**8e 尺寸建議**（每件，分開列）：
- A 尺寸表：Robin 的目標數值 vs 各尺寸 → `chart_pick` 與 `chart_why`
- B 評論：同身形 n 則、各尺寸人數、偏大／偏小關鍵字數 → `reviews_body`（`tendency` 偏大／正常／偏小）
- 最終 `pick` ＋ `why`（兩者衝突時說明取捨）。上衣以 L 為基準，不要因腰圍推 XL；draft_items.py 會在選非 L 時自動把「L 超出幾 cm」寫進 `fit.note`。

**8f 價格**：`price.twd`（Global）、`price.krw`（韓國站）。預算上限：上衣／褲 NT$3,000、外套 NT$5,000；超出時寫 `budget_reason`，build 依超出程度給提醒（≤ 50% 注意、50–100% 警告、> 100% 剔除）。溢價 ≥ 20% 注意、≥ 50% 警告。

**8g 最終名單**：**以評分為主，件數不限但不超過 100 件**。build 會算 `rank = overall − 提醒扣分`（注意 −0.1、警告 −0.3）並排序；網站可依綜合或任一項指標排序。`is_new` 標示本月新入選；上月入選若仍適合可保留（重新抓價格與評論）。

## 步驟 9　衣櫥分析與穿搭（目標 10、11）

1. 再跑 `python3 scripts/kcloth.py wardrobe`（含新清單）。
2. `wardrobe.summary`：已購＋清單的整體評估（2–4 句）；`gaps`：每個缺口寫 `slot`、`need`、`suggest`（本月單品 id）；`owned_review`：已購單品怎麼搭、哪些不建議再買同類。
3. `outfits`：下一季會遇到的每個溫度帶（`rules.json temp_bands`）至少 2 套，優先用已購（`order` ref）＋清單＋本月單品；每套寫 `how`（穿法，含白邊、倒 V、開襟等）與 `why`。
4. `carryover`：上月推薦單品的去留（保留／換尺寸／剔除）與理由。

## 步驟 10　寫月報並建置

1. 寫 `data/months/MONTH.json`（格式見 `docs/schema.md`）。
2. `python3 scripts/kcloth.py build MONTH`：**ERROR 必須為 0**（違規單品改放 `excluded`、補缺欄位）；WARN 要在 `fit.note`／`comment` 交代。
3. `python3 scripts/kcloth.py check` 通過。

## 步驟 11　推送與檢查網站

1. `docs/run-log.md` 新增本月條目：模式（完整／部分）、方法改進、資料筆數、未解決問題。
2. `git add -A && git commit -m "Monthly run MONTH"`（訊息照 repo 慣例），`git push origin main`；只有網路錯誤才重試，最多 4 次（2/4/8/16 秒）。
3. 等 GitHub Pages 更新（每 20 秒、最多 15 次比對 `data/latest.json` 的 `month`），用內建瀏覽器開網站、手機尺寸檢查無 console error、主要區塊有內容。

## 步驟 12　回報

用繁體中文簡短回報（也是 PushNotification 內容的來源）：
- 折扣提醒（日期、該等哪幾件）
- 本月最推 3–5 件（品名、尺寸、價格、一句理由）
- 衣櫥缺口、已購單品的退換建議
- 方法改進、部分更新或失敗之處

---

## 部分更新模式（瀏覽器連不上時）

照做：步驟 1、3（Gmail）、4、5（匯率與 WebSearch 檔期）、6、7。
選品沿用上月 `items`（不要捏造新數據），`run.mode = "partial"`，`run.notes` 寫明原因；仍然 build、push、回報，並在回報開頭說明「Mac 未連線，選品沿用上月」。

## 不可做

- 不登入任何網站、不輸入密碼、不下單、不加入購物車、不送出表單。
- 不寫入訂單編號、地址、電話等個資。
- 不放寬 Robin 的硬性條件；不捏造評論數字（都要來自 `KC.*` 的實際輸出）。
- 不大段複製評論或文章原文；評論只取數字與簡短轉述。

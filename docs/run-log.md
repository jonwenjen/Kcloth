# 執行紀錄

每月執行在最上方新增一筆：日期、模型、模式（完整／部分）、方法改進、資料筆數、待改事項。

## 2026-12-15　2026-12 月報（claude-opus-5-5，完整模式）

- 模式：完整（內建瀏覽器可用，排程 05:00 觸發）。
- 資料：MUSINSA 列表 API 改版，v1 永遠回 0 筆 → 改用 v2 後重跑。候選池 2,948 件 → 名稱／評分／預算過濾 1,938 → 1,062 件只抓尺寸表預篩 → 上月入選 96 件＋新候選 170 件抓韓國站最新 10 頁評論排雷 → 新入圍 42 件抓 30 頁估尺寸 → 133 件轉錄 → 入選 100 件（新 30 件、每格至少 3 件）。約 3,900 次韓國站評論請求依序送出，**沒有被封鎖**。原始資料 `data/raw/2026-12.json`，人工判斷 `data/raw/2026-12-notes.json`。
- 購買紀錄：Gmail 11/14 之後沒有 MUSINSA 訂單、出貨、退款信。上月 3 件「建議退」因退貨期應已過，改為 tip（只當內層穿）。清單同步 Issue：0 則。
- 檔期：Global 台灣站 26FW SEASON OFF 年末特賣 12/07 10:00–12/17 10:00（活動頁 startAt／endAt），最高 80%＋滿 NT$3,000 折 12%、品牌日 30% 券。韓國站冬季무진장 12/2 已結束（交易額 4,132 億韓元）；下一檔推估 1 月 Season Off。匯率 0.024943（open.er-api.com，12/14）。
- 方法改進：
  1. `KC.list` 改用 v2 端點（nextPageUrl＋hmacId 分頁、本地依大分類過濾、reviewScore 換算），API 回 FAIL 直接報錯；`docs/endpoints.md` 已更新。
  2. 新增 `scripts/assemble.py`：raw＋notes → items／excluded／carryover，月報可重現；rules 新增 `selection.min_per_slot = 3`。
  3. draft_items.py：評論 < 100 則時車工、保養最多 4 分；尺寸與同身形一致選 M 時自動寫 fit.note；連肩袖補「레글런」拼法。
  4. collect.js：`KC.exportSlim`（轉錄量約減半）、`KC.slimChart`（「블랙_M」「LARGE」「BLACK - M」等尺寸標籤）、raglan 拼法。
  5. 高檔 20 大：4 個查不到上架的品牌換成 orSlow、John Smedley、KIJUN、BATONER。
- 未解決：瀏覽器資料仍需轉錄；瀏覽器內初排把褲長算進偏差（下月拿掉）；SUARE 溢價已回到 0–8%，上月待辦解除。

## 2026-11-30　2026-11 月中複查（claude-opus-5-5，複查＋價格更新模式）

- 模式：排程在 11/30 觸發，本月月報 11/15 已完整執行（距今 15 天，剛超過 PLAYBOOK 的 14 天複查門檻）。判斷：同月份重抓 2,000 件候選池與評論沒有新資訊、又會覆蓋人工改寫的評語，因此**沿用 11/15 選品與評分**，只重抓價格／庫存／上架狀態並更新檔期。PLAYBOOK 複查門檻改為「同一個 MONTH 已有完整月報即複查」。
- 資料：KC.refresh 抓 110 件（入選 100＋已購 12，扣重複），每件 2 次請求、18 秒完成、0 錯誤。72 件價格變動 ≥3% 或上架狀態改變；3 件缺貨移到剔除（SUARE 針織組、MUSINSA STANDARD 奶油白長袖 T、Lightweight 西裝外套）；DRAW FIT 高領針織 T（2026-11-70）改為台灣不販售。匯率 0.024697（open.er-api.com，11/30）。原始資料：`data/raw/2026-11-refresh-1130.json`。
- 檔期：Global 台灣站 FW26 Monster Sale 活動頁 endAt **2026-12-02 23:00**；韓國站무진장冬季黑五延長到 12/3 00:00 KST（同為台灣 12/2 23:00）。Calendar 兩則既有提醒改成實際日期並更新品項（未新增）。年末檔期官方未公告，列 expected。
- 購買紀錄：Gmail 11/14 之後沒有 MUSINSA 訂單、出貨或退款信；清單 Issue 0 則。
- 方法改進：
  1. `KC.refresh`＋`kcloth.py refresh`：價格／庫存複查標準化，缺貨自動移到 excluded 並清除衣櫥缺口引用；月報寫入 `run.refresh` 與 `refresh.changes`，網站顯示複查日期。
  2. 修正誤判：尺寸表沒有肩寬不再當成連肩袖（`shoulder_type: unknown`＝注意級提醒，看照片後改正）。看照片：LMOOD Brook 開襟衫是微落肩（警告解除）；KNITTED Shaggy Dog、MUSINSA STANDARD 輕透風衣確認連肩袖（維持警告）。
  3. Global 溢價 ≥ 50% 的 5 件 SUARE／LEMAIN SECOND 在評語補上韓國站換算價與購買建議。
- 未解決：瀏覽器資料仍需經由 javascript_tool 回傳轉錄；SUARE Global 溢價異常（韓國站黑五折扣較深）待 12 月確認。

## 2026-11-15　2026-11 月報（claude-opus-5-5，完整模式）

- 模式：完整（內建瀏覽器可用，排程 05:00 觸發）。
- 資料：候選池 2,010 件 → 名稱／評分過濾 1,803 → 450 件只抓尺寸表預篩 → 230 件（含上月 78 件）抓韓國站最新 10 頁評論排雷 → 35 件抓 30 頁估尺寸 → 入選 100 件、剔除 2 件（Supima 薄軟，Robin 指定地雷）。約 2,900 次評論請求依序送出，**沒有被封鎖**。原始資料：`data/raw/2026-11.json`。
- 購買紀錄：Gmail 無新訂單；PRODESHIRT 白牛津 11/03 退款（cancelled）；其餘 11 件 11/02–11/05 出貨（shipped）。出貨通知顯示 INSILENCE Supima 2 入改為黑＋白 L、ECORR 美麗諾改為深藍，已更新 orders.json 與 audit。
- 清單同步：GitHub 沒有「清單同步」Issue，wishlist.json 維持空白。
- 檔期：韓國站冬季무진장 媒體報導 11/15–11/25（官方頁尚未切換）；Global Monster Sale 推估 11/18 起。Calendar 已有上月建立的兩則提醒，韓國站那則改到 11/15–11/25 並寫入要等的品項（未重複建立）。匯率 0.024636（open.er-api.com，11/14）。
- 方法改進：
  1. draft_items.py 材質分只看表布（겉감），修正「配色布 모 50%」被當成羊毛 50% → MUSINSA STANDARD 聚酯西裝外套材質分由 4.5 修正為 3.0；成分百分比改「成分在前」優先（修正 버진 울 80% 캐시미어 20% 被算成喀什米爾 80%）；人造皮不再當真皮。
  2. 尺寸「L 基準」：非 L 時若 L 幾乎同樣符合就改回 L，否則自動寫出 L 超出幾 cm；同身形多數明確選擇時尊重評論。WARN 由上月 61 則降到 15 則（剩下的都是有說明的警告級提醒）。
  3. collect.js 加 `KC.chartOnly`、`KC.job／KC.scan／KC.status`、`KC.exportTrim`（上月臨時程式碼正式入庫）。
  4. 修正上月 comment 模板重複三次；前 25 件人工改寫評語與搭配。
  5. orders.json 新增 shipped 狀態與 note_status；kcloth.py check 驗證 status／verdict；網站狀態顯示中文。
- 未解決：瀏覽器資料仍需人工轉錄；高檔 20 大本月沒重新掃描；無肩寬欄位的外套被當連肩袖可能誤判。

## 2026-10-25（15:00 後）　排程複查（claude-opus-5-5，複查模式）

- 排程在同日第三度觸發；上午的月報與 Robin 指示的重跑都已完成 → 只複查，不改選品。
- 複查：Gmail 無新訂單／取消信（仍是 10/24 兩筆）；清單 Issue 0 則；冬季무진장 2026 尚未公告，Calendar 兩則預估提醒已存在（未重建）；上一版 17 件價格不變，DIMITRI BLACK 哈靈頓夾克確認 Global 台灣站「不販售」（重跑版已標僅韓國站）。
- 方法改進：PLAYBOOK 加「複查模式」與 push 前 fetch；清單 Issue 改用 REST `gh api`（`gh issue list` 走 GraphQL 會 403）；抓取器可從 GitHub raw 直接載入；`KC.globalPrice` 偵測 not-in-country；`kcloth.py` 在沒有 Global 價時清掉殘留的溢價數字。
- 注意：本次一度與重跑工作階段同時修改月報，已放棄本次的資料改動、只保留方法改進，以 Robin 重跑版為準。

## 2026-10-25　2026-10 月報重跑（Robin 新指示，claude-opus-5-5）

- Robin 指示：品牌以材質為優先選 20 大，另選高檔／名品 20 大；除了綜合分也列五項指標；評論以韓國站為主（先抓最近 10 頁排雷，估尺寸才多抓）；條件不必全符合、以評分為主、件數不限（≤ 100），**不再直接剔除，除非太嚴重，提醒要寫程度**。
- 規則 2026-10-25.4：新增 `severity`（1 注意／2 警告／3 嚴重）與 `selection`（rank = overall − 提醒扣分）、`brands` 權重；`review_screen.pages`（排雷 10 頁、估尺寸 30 頁、間隔 250ms、被擋冷卻 3 分鐘）。
- kcloth.py：提醒由 build 依 severity 統一計算並寫進 `alerts`（每條含程度），第 3 級才擋；兩份品牌清單依權重算綜合分並排序；沒上 Global 的單品用韓國站換算價判斷預算。
- 新增 `scripts/draft_items.py`：瀏覽器原始資料 → 單品草稿（尺寸挑選、五項分數、依數據的專家評語），評分可重現。
- 網站：卡片正面顯示五項指標與分級提醒；可依任一指標排序、隱藏有警告的單品；品牌分「材質優先／高檔名品」兩個分頁並顯示五項指標與綜合分。
- 資料：候選池 376 件 → 先用尺寸表過濾（不耗評論 API）→ 151 件抓韓國站最新 10 頁評論排雷 → 27 件抓 30 頁估尺寸；約 2,500 次請求依序送出，**全程沒有被封鎖**（上一輪是 5 併發才被擋）。入選 78 件、嚴重剔除 7 件。
- 修正：上一輪說已加入的「貼身否定片語」實際沒寫進 rules.json（字串替換沒比對到），本次補上並改用 JSON 寫入。
- 瀏覽器面板在背景時 setTimeout 會被節流到 1 秒以上，collect.js 的 sleep 改用 MessageChannel。
- 待改：高檔品牌多數沒有尺寸表；除了沿用的 17 件，其餘 comment／styling 是依數據的模板，下月挑前 20 名人工改寫。

## 2026-10-25　2026-10 月報（claude-opus-5-5，完整模式）

- 模式：完整（內建瀏覽器可用）。資料：候選池約 450 件（KC.list 11 格 × 1–5 組關鍵字＋15 個品牌頁），排雷掃描 80 件，入選 17 件，剔除列 17 筆；已購 12 件全部補 goodsNo／成分／實測尺寸。
- 方法改進（rules 2026-10-25.3）：
  1. 排雷關鍵字「先刪否定片語再比對」（보풀 없어요、뱃살 커버…），修正把正評算成負評的誤判。
  2. 客觀收口判定 `fit.hem_cinch`：上衣下擺比胸寬小 > 6cm 視同羅紋收口（kcloth.py build 會擋）。
  3. 韓國站評論 API 抓約 400 次後被暫時封鎖（Failed to fetch／서비스 연결이 지연）→ 自動改用 Global 評論 API（英譯，含身高體重），英文關鍵字見 `review_screen.fallback_en`；1864004 校正：韓文 0.8%、英文 0.7%。
  4. `KC.list` 結構化搜尋（api.musinsa.com plp）；所有 API 都能從 global.musinsa.com 分頁跨域呼叫。
  5. getJSON 自動重試；javascript_tool 45 秒上限 → 用 `window.QUEUE` 背景佇列＋多 worker；隱藏分頁不 sleep。
  6. 實測尺寸全 0 時解析商品公告「치수」表。
  7. 網站單品卡片顯示評論來源。
- 檔期：已在 Google Calendar 建 11/14（韓國站무진장，預估）、11/18（Global Monster Sale，預估）全天提醒。
- Gmail：只有 10/24 兩筆訂單確認信，無取消／出貨信。清單 Issue：無。
- 未解決：Global 評論只含同一 goodsNo（不合併他色）；針織類多數沒有下擺數字，本月靠商品照片判斷 5 件；DRAW FIT 華夫格亨利領、COOR 品牌 id 未查到。

## 2026-10-25　架構重建（claude-opus-5-5）

- 依 Robin 的新條件全面重做：規則改成機器可讀的 `config/rules.json`，每月流程寫成 `PLAYBOOK.md`，
  `scripts/kcloth.py` 驗證硬性條件（負評 5%、貼身 10%、預算＋50%、溢價 20%、版型禁令），網站改為讀 `data/latest.json`。
- 實測資料來源（見 `docs/endpoints.md`）：韓國站商品／實測尺寸／評論 API、Global 台灣站價格，都需在 Robin 的 Mac 內建瀏覽器內抓；
  評論 API 每頁上限 20 則，30 頁約 2 秒。
- 修正：薄透關鍵字「비침」會把「비침이 없어서（不透）」算進去 → 加入否定詞排除（`thin.negations`）。
- 購買紀錄改由 Gmail 訂單信匯入；內建瀏覽器目前未登入 MUSINSA Global。
- 匯入 2026-10-24 兩筆訂單共 12 件，依新規則初判：4 件建議退換（Supima 薄針織 ×2、Supima 2 入 T 恤 M 號、美麗諾細針織象牙白），
  3 件需到貨確認（Balmacaan 是否連肩袖、錐形褲褲腳、32 腰丹寧）。
- 待辦：首次每月執行補齊已購單品的 goodsNo、成分與實測尺寸並重新核對 audit。

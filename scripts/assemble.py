#!/usr/bin/env python3
"""原始資料 → 月報 items／excluded／carryover（2026-12 新增，取代每月臨時寫的合併程式）。

  python3 scripts/assemble.py 2026-12

讀：
  data/raw/MONTH.json          瀏覽器 KC.exportTrim() 轉錄的原始資料（draft_items.py 格式）
  data/raw/MONTH-notes.json    （可選）Claude 人工判斷：{goodsNo: {name, comment, styling, color, hex, tone, slot,
                                fit:{...}, budget_reason, drop:"剔除理由"}}；看商品照片確認的肩線、下擺也寫在這裡
  data/months/上月.json         上月入選：沿用中文品名、配色、照片確認過的肩線／下擺、搭配建議
寫：
  data/months/MONTH.json 的 items、excluded、carryover（其他區塊原樣保留，月報要先有 trends、sales 等內容）

規則：
  - 分數與尺寸全部來自 draft_items.py（可重現），提醒由 kcloth.py 依 rules.json severity 計算
  - 第 3 級（嚴重）提醒自動移到 excluded 並寫出理由；依 rank 排序取前 max_items 件
  - comment 沒有人工評語時用數據模板產生（不沿用上月評語，避免價格與數字過期）
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import draft_items  # noqa: E402
import kcloth  # noqa: E402


BRAND_EN = {"musinsastandard": "MUSINSA STANDARD", "drawfit": "DRAW FIT", "suare": "SUARE", "asp": "ASP", "insilence": "INSILENCE",
            "247series": "247 SERIES", "unionblue": "UNION BLUE", "bronson": "BRONSON", "espionage": "ESPIONAGE", "lmood": "LMOOD",
            "uniformbridge": "UNIFORM BRIDGE", "outstanding": "OUTSTANDING", "eastco": "EASTCO", "nonblank": "NONBLANK", "knitted": "KNITTED",
            "frizmworks": "FRIZMWORKS", "dimitriblack": "DIMITRI BLACK", "prodeshirt": "PRODESHIRT", "kiimuir": "KIIMUIR", "salty": "SALTY",
            "ourdays": "OURDAYS", "lemainsecond": "LEMAIN SECOND", "untappedstudio": "UNTAPPED STUDIO", "tleyoung": "TLEYOUNG (TY)", "sortie": "SORTIE", "eastgate": "EASTCO", "ourdayz": "OURDAYZ", "untapped": "UNTAPPED STUDIO"}


def prev_month(m):
    y, mo = map(int, m.split("-"))
    y, mo = (y - 1, 12) if mo == 1 else (y, mo - 1)
    return f"{y}-{mo:02d}"


def template_comment(it, slot_label):
    s = it["size"]
    sc = it["screen"]
    p = it["price"]
    price = f"Global NT${p['twd']:,}" if p.get("twd") else (f"只在韓國站（約 NT${p['krw_twd']:,}）" if p.get("krw_twd") else "")
    body = s["reviews_body"]
    body_txt = f"同身形 {body['n']} 則評論" + (f"、最多人選 {next(iter(body['dist']))}" if body.get("dist") else "") if body["n"] else "同身形評論不足"
    care = "1–3 星縮水／起毛球／領口負評 0%" if not sc["neg_pct"] else f"縮水／起毛球／領口負評 {sc['neg_pct']}%"
    return f"{slot_label}候選：建議 {s['pick']} 號（{s['why']}）。{body_txt}；{care}。{price}。"


def main(m):
    R = kcloth.rules()
    raw_p = ROOT / "data" / "raw" / f"{m}.json"
    raw = json.load(open(raw_p, encoding="utf-8"))
    fx = raw.get("_fx", 0.0246)
    notes_p = ROOT / "data" / "raw" / f"{m}-notes.json"
    notes = json.load(open(notes_p, encoding="utf-8")) if notes_p.exists() else {}
    pm = ROOT / "data" / "months" / f"{prev_month(m)}.json"
    prev = json.load(open(pm, encoding="utf-8")) if pm.exists() else {"items": []}
    prev_by = {it["goodsNo"]: it for it in prev.get("items", [])}
    month_p = ROOT / "data" / "months" / f"{m}.json"
    month = json.load(open(month_p, encoding="utf-8"))
    month.setdefault("fx", {"twd_per_krw": fx})
    slot_label = {s["id"]: s["label"].split("（")[0] for s in R["capsule_slots"]}

    # 品牌顯示名：上月單品與兩份品牌清單的英文名（draft 給的是韓文 brandName）
    brand_en = {it.get("brand_id"): it["brand"] for it in prev.get("items", []) if it.get("brand_id")}
    for b in month.get("brands", []) + month.get("brands_premium", []):
        brand_en.setdefault(b.get("id"), b["name"])
    brand_en.update(BRAND_EN)
    drafts = draft_items.draft({k: draft_items.expand(v) for k, v in raw.items() if not k.startswith("_")}, fx)
    keep, excluded = [], []
    for it in drafts:
        no = it["goodsNo"]
        it["name_ko"] = it["name"]
        bid = it.get("brand_id")
        it["brand"] = brand_en.get(bid) or (bid or it["brand"]).upper()
        if " - " in str(it["size"]["pick"]):   # 「M - 스탠다드 타이 Black」這類組合選項名 → 只留尺寸
            it["size"]["pick"] = draft_items.norm_size_label(it["size"]["pick"])
        it.pop("_src", None)
        pv = prev_by.get(no)
        nt = notes.get(str(no), {})
        if pv:
            it["is_new"] = False
            it["name"] = pv.get("name") or it["name"]
            for k in ("color", "hex", "tone"):
                if pv.get(k) and pv.get(k) != "見商品頁":
                    it[k] = pv[k]
            for k in ("shoulder_type", "hem", "two_way_zip", "zip"):   # 上月看照片確認過的版型
                if (pv.get("fit") or {}).get(k) not in (None, "unknown"):
                    it["fit"][k] = pv["fit"][k]
            if it["fit"].get("shoulder_type") != "unknown":
                it["fit"]["note"] = "；".join(x for x in it["fit"]["note"].split("；") if "肩線待看商品照片" not in x)
            if pv.get("styling"):
                it["styling"] = pv["styling"]
            if pv.get("budget_reason"):
                it["budget_reason"] = pv["budget_reason"]
        for k, v in nt.items():
            if k == "fit":
                it["fit"].update(v)
            elif k != "drop":
                it[k] = v
        if it.get("slot") not in slot_label:
            it["slot"] = draft_items.slot_of({"name": it["name_ko"], "cat": it["cat"]}, it["tone"])
        it["role"] = draft_items.role_of(it["slot"], it["cat"])
        if not it.get("comment"):
            it["comment"] = template_comment({**it, "price": dict(it["price"], krw_twd=round((it["price"].get("krw") or 0) * fx))}, slot_label[it["slot"]])
        if not it.get("styling"):
            it["styling"] = {"inner": "炭灰／深藍內搭，外罩亮色襯衫或 Overshirt 不扣釦，形成兩條垂直線。",
                             "single": "單穿時內搭白 T 只露領口 1–1.5cm 白邊，下身單打褶深色褲。",
                             "outer": "裡面深色 T，外套敞開或雙向拉鍊下方拉開 6–8cm 做倒 V。",
                             "bottom": "褲頭拉到肚臍正下方，上身深色內搭＋亮色外搭，褲長 100–102cm 不堆褶。"}[it["role"]]
        kcloth.derive_item(it, month, R)
        severe = [a["text"] for a in it["alerts"] if a["level"] >= 3]
        if nt.get("drop"):
            severe.append(nt["drop"])
        ex = {"goodsNo": no, "brand": it["brand"], "name": it["name"], "cat": it["cat"], "url": it["urls"]["kr"], "reasons": severe}
        (excluded if severe else keep).append(it if not severe else ex)

    keep.sort(key=lambda it: (-(it.get("rank") or 0), -(it["scores"].get("mean") or 0)))
    cap = R.get("selection", {}).get("max_items", 100)
    over = keep[cap:]
    keep = keep[:cap]
    # 2026-12：純排名會讓整格消失（本月 100 件只剩 3 條褲子，但單打褶褲還缺 2 條）。
    # 每個膠囊格至少保留 min_per_slot 件（從排名外補進來，替換掉件數最多那格的最後一名），格內仍依 rank。
    MIN = R.get("selection", {}).get("min_per_slot", 3)
    from collections import Counter
    for slot in slot_label:
        while sum(it["slot"] == slot for it in keep) < MIN:
            add = next((it for it in over if it["slot"] == slot), None)
            if not add:
                break
            cnt = Counter(it["slot"] for it in keep)
            victim = next(it for it in reversed(keep) if cnt[it["slot"]] > MIN)
            keep.remove(victim); over.remove(add); keep.append(add); over.insert(0, victim)
    keep.sort(key=lambda it: (-(it.get("rank") or 0), -(it["scores"].get("mean") or 0)))
    for i, it in enumerate(keep, 1):
        it["id"] = f"{m}-{i:02d}"
    kept_nos = {it["goodsNo"] for it in keep}
    ex_by = {e["goodsNo"]: e for e in excluded}
    carry = []
    for pv in prev.get("items", []):
        no = pv["goodsNo"]
        if no in kept_nos:
            new = next(it for it in keep if it["goodsNo"] == no)
            carry.append({"ref": pv["id"], "name": pv["name"], "decision": "保留",
                          "note": f"本月重新抓價格與評論後仍入選（{new['id']}，綜合 {new['scores']['overall']}，建議 {new['size']['pick']} 號）"})
        elif no in ex_by:
            carry.append({"ref": pv["id"], "name": pv["name"], "decision": "剔除", "note": "；".join(ex_by[no]["reasons"])})
        elif any(it["goodsNo"] == no for it in over):
            carry.append({"ref": pv["id"], "name": pv["name"], "decision": "剔除", "note": f"仍符合規則，但排名掉出前 {cap} 件"})
        else:
            why = raw.get("_screened_out", {}).get(str(no)) or "本月沒有重新抓到（缺貨、下架或尺寸表預篩不合）"
            carry.append({"ref": pv["id"], "name": pv["name"], "decision": "剔除", "note": why})
    month["items"] = keep
    month["excluded"] = excluded + [e for e in month.get("excluded", []) if e.get("manual")]
    month["carryover"] = carry
    kcloth.dump(month_p, month)
    print(f"items {len(keep)}（新 {sum(it['is_new'] for it in keep)}）、excluded {len(excluded)}、排名外 {len(over)}、carryover {len(carry)}")


if __name__ == "__main__":
    main(sys.argv[1])

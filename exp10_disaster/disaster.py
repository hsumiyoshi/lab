#!/usr/bin/env python3
"""全球災害リーグ（実験10・S5）: GDACSに翌日いくつ新規イベントが載るかを当てる。

**なぜGDACSか**: NASA FIRMSはAPIキー登録が要る（保留）。GDACSのRSSは鍵なしで全球の
災害イベント（山火事WF・地震EQ・熱帯低気圧TC・洪水FL・干ばつDR）をアラート級つきで配信する。

**なぜこの予測対象か**: RSSは**巻き取り式**（古いイベントは落ちる）ので、
毎日取り込んで自分で履歴を作らない限り**後から遡れない**——#20の類型③「立ち会いが要る」
に該当する、こちらが継続することで初めて生まれる資産。

- 予測対象: 翌日(UTC)に新規登録される**山火事(WF)イベント数**（全球・最頻カテゴリ）
  数えるのは GDACS に**登録された日**（gdacs:dateadded）。2026-12-31 までは燃え始めた日（fromdate）で数えていて、
  登録は燃え始めの2日〜2週間後なので、採点の時に約18分の1しか載っていなかった（2027-01-01 に数え直した・Haruki 決定）
- 提出: 毎日 07:00 JST（＝前日UTCの締めの後）→ picks/ に凍結
- 採点: 翌々日に、収集した履歴で確定
- 脳死ベンチ: `persistence`（今日と同じ）／`ma7`（直近7日平均の四捨五入）
- 判定日: n>=30日
- 礼儀: 1日1回の取得・User-Agent明示
"""

import json
import re
import urllib.request
import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent.parent / "collector"))
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pathlib as _pl, sys
sys.path.insert(0, str(_pl.Path(__file__).resolve().parent.parent / "collector"))  # 共通ランタイム

UTC = timezone.utc
JST = timezone(timedelta(hours=9))
HERE = Path(__file__).resolve().parent
RSS = "https://www.gdacs.org/xml/rss.xml"
UA = "Mozilla/5.0 (personal research ledger; https://github.com/hsumiyoshi/lab)"
TARGET_TYPE = "WF"


def fetch_events(rounds: int = 4, pause: int = 120) -> list:
    """RSSを読む。GDACSは数分つながらない事がある（12/18・12/21 に約3分の試し直しで
    尽きた）ので、120秒あけて最大4周（約20分）試し直す。"""
    import time
    from runtime import fetch as _rt, CollectError
    for r in range(rounds):
        try:
            x = _rt(RSS, interval=2.0, retries=4, ua=UA, timeout=60)
            if "<item>" not in x:      # 中身が空の返事を「0件だった」と数えない
                raise CollectError("返事は来たが、中身が空")
            break
        except CollectError as e:
            if r == rounds - 1:
                raise
            print(f"  取れなかった（{r + 1}周目）: {e} → {pause}秒待って試し直す")
            time.sleep(pause)
    out = []
    for item in re.findall(r"<item>(.*?)</item>", x, re.S):
        def tag(t):
            m = re.search(rf"<{t}>(.*?)</{t}>", item, re.S)
            return m.group(1).strip() if m else None
        eid, etype, frm = tag("gdacs:eventid"), tag("gdacs:eventtype"), tag("gdacs:fromdate")
        if not (eid and etype and frm):
            continue
        try:
            day = datetime.strptime(frm[:25].strip(), "%a, %d %b %Y %H:%M:%S").date()
        except ValueError:
            continue
        # 生情報の保存（2026-08-24）: 巻き取り式RSSなので、抽出後の5項目だけ残すと
        # 後から「震源の深さ」「影響人口」「severity」を問い直せない。全タグを保持する。
        allfields = {k: v.strip() for k, v in re.findall(r"<([\w:]+)>([^<]*)</\1>", item)}
        out.append({"id": f"{etype}{eid}", "type": etype, "from": str(day),
                    "alert": tag("gdacs:alertlevel"), "country": tag("gdacs:country"),
                    "raw": allfields})
    return out


def collect():
    """RSSを取り込み、イベントIDで重複排除して履歴に積む（巻き取り式なので毎日必要）。"""
    f = HERE / "data" / "events.json"
    hist = json.loads(f.read_text()) if f.exists() else {}
    new = 0
    for e in fetch_events():
        if e["id"] not in hist:
            hist[e["id"]] = e
            new += 1
        elif not hist[e["id"]].get("raw") and e.get("raw"):
            # 生情報の後付け: 保存を始める前に取り込んだイベントにも、まだ配信に
            # 残っているうちに全タグを補う（RSSから落ちたら二度と取れない）
            hist[e["id"]]["raw"] = e["raw"]
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps(hist, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    STATE.write_text(json.dumps({"last_ok": datetime.now(UTC).isoformat(timespec="seconds")}) + "\n",
                     encoding="utf-8")
    print(f"取込: 新規 {new}件 / 履歴 {len(hist)}件")
    return hist


STATE = HERE / "data" / "collect_state.json"
STALE_AFTER = timedelta(days=3)


def collect_or_keep():
    """取れない日は、持っている履歴で提出だけを続ける（提出の日を抜かさない）。
    採点は、取れた回に回す（取り込めていない日の実績で採点しないため）。
    最後に取れてから3日を超えたら、落として知らせる（相手が長く止まっているため）。
    戻り値: (履歴, 取れたか)"""
    from runtime import CollectError
    try:
        return collect(), True
    except CollectError as e:
        last = None
        if STATE.exists():
            last = datetime.fromisoformat(json.loads(STATE.read_text())["last_ok"])
        if last is None or datetime.now(UTC) - last > STALE_AFTER:
            raise
        f = HERE / "data" / "events.json"
        hist = json.loads(f.read_text()) if f.exists() else {}
        print(f"::warning::GDACS が取れなかった（{e}）。最後に取れたのは {last:%Y-%m-%d %H:%M} UTC。"
              "持っている履歴で提出し、採点は次に取れた回に回す")
        return hist, False


def added_day(e) -> str | None:
    """GDACS に登録された日(UTC)。全タグの保存を始める前（2026-08-17 まで）の一部のイベントには無い。"""
    t = (e.get("raw") or {}).get("gdacs:dateadded")
    try:
        return str(datetime.strptime(t[:25].strip(), "%a, %d %b %Y %H:%M:%S").date()) if t else None
    except ValueError:
        return None


def daily_counts(hist, etype=TARGET_TYPE) -> dict:
    """登録された日(UTC)ごとの件数。0件の日も入れる。今日(UTC)は途中なので入れない。
    どの種類の災害も1件も登録されなかった日は、GDACS の登録が止まっていた日として外す（例: 2026-12-10）。"""
    every, c = {}, {}
    for e in hist.values():
        d = added_day(e)
        if d:
            every[d] = every.get(d, 0) + 1
            c[d] = c.get(d, 0) + (e["type"] == etype)
    today = str(datetime.now(UTC).date())
    return {d: c[d] for d in sorted(every) if d < today}


def bench(counts: dict, today: str) -> dict:
    """脳死ベンチ2種。today(UTC) より前の、確定した日だけで決まる。"""
    settled = [d for d in sorted(counts) if d < today]
    if not settled:
        return {"persistence": 0, "ma7": 0}
    last7 = [counts[d] for d in settled[-7:]]
    return {"persistence": last7[-1], "ma7": round(sum(last7) / len(last7))}


def submit(hist):
    now = datetime.now(JST)
    target = (datetime.now(UTC) + timedelta(days=1)).date()
    if (HERE / "picks" / f"{target}.json").exists():     # 予約を1日2回にした（遅れで日をまたぐと、提出が1日抜けるため・2027-01-01）
        print(f"提出 {target}: もう出した → 上書きしない")
        return
    counts = daily_counts(hist)
    picks = bench(counts, str(datetime.now(UTC).date()))
    (HERE / "picks").mkdir(exist_ok=True)
    (HERE / "picks" / f"{target}.json").write_text(json.dumps(
        {"target": str(target), "submitted_at": now.isoformat(timespec="seconds"),
         "type": TARGET_TYPE, "count_by": "dateadded", "picks": picks, "history_days": len(counts)},
        ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"提出 {target}（{TARGET_TYPE}件数）: {picks}")


def score(hist):
    counts = daily_counts(hist)
    led_f = HERE / "data" / "ledger.json"
    led = json.loads(led_f.read_text()) if led_f.exists() else {}
    today_utc = str(datetime.now(UTC).date())
    for f in sorted((HERE / "picks").glob("*.json")):
        day = f.stem
        if day >= today_utc or day in led:
            continue        # 当日UTCはまだ確定しない
        if day not in counts:
            print(f"採点しない {day}: GDACS に1件も登録されなかった日（配信元が止まっていた）")
            continue
        actual = counts[day]
        j = json.loads(f.read_text())
        p = j["picks"]
        if j.get("count_by") != "dateadded":
            # 数え方を直す前の提出。ベンチは機械で決まるので、提出した時点で確定していた日だけを使って計算し直す。
            # 凍結した picks のファイルは書き換えない
            at = datetime.fromisoformat(j["submitted_at"]).astimezone(UTC)
            p = bench(counts, str(at.date()))
        led[day] = {"actual": actual, "picks": p,
                    "err": {k: abs(v - actual) for k, v in p.items()}}
        if j.get("count_by") != "dateadded":
            led[day]["recounted"] = True
        print(f"採点 {day}: 実績 {actual}件 / 誤差 {led[day]['err']}")
    led_f.write_text(json.dumps(led, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    report(led, counts)


def report(led, counts):
    rows = list(led.values())
    lines = ["# 全球災害リーグ（GDACS・山火事イベント数）", "",
             f"予測対象: 翌日(UTC)に新規登録される山火事イベント数 / 生成: {datetime.now(JST):%Y-%m-%d %H:%M} JST", "",
             f"収集済み {len(counts)}日分（RSSは巻き取り式のため、**毎日取り込まないと後から遡れない**）", ""]
    if rows:
        names = sorted({k for r in rows for k in r["err"]})
        lines += [f"## 成績（{len(rows)}日）", "", "| 機体 | MAE(件) | 出場 |", "|---|---|---|"]
        for n in names:
            e = [r["err"][n] for r in rows if n in r["err"]]
            lines.append(f"| {n} | {sum(e)/len(e):.2f} | {len(e)} |")
        n_re = sum(1 for r in rows if r.get("recounted"))
        lines += ["", "注: まだ脳死ベンチ2種のみ。気象データと結合した機体は履歴が貯まってから投入する。判定日 n≥30。",
                  f"注: 件数は GDACS に登録された日で数える。うち{n_re}日は、燃え始めた日で数えていた分を 2027-01 に数え直した"
                  "（元の成績は `data/ledger_fromdate.json`。凍結した picks はそのまま）。"]
    else:
        lines += ["（初回の採点待ち）"]
    recent = sorted(counts)[-7:]
    if recent:
        lines += ["", "## 直近の実績", "", "| 日(UTC) | 件数 |", "|---|---|"] + \
                 [f"| {d} | {counts[d]} |" for d in recent]
    (HERE / "reports" / "disaster_forward.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:8]))


if __name__ == "__main__":
    h, ok = collect_or_keep()
    submit(h)
    if ok:
        score(h)
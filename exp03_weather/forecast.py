#!/usr/bin/env python3
"""気象リーグ（実験3・issue #10）: 気象庁の予報を常設ベンチにして戦う。

**なぜこのリーグか**: 脳死ベンチ（persistence）だけでなく、**国家予算の予報**を
常設ベンチに置く唯一のリーグ。負けても情報になる——「どの条件で気象庁に負けるか」
が分かれば、電力リーグの入力（予報の信頼度）にそのまま効く。

- 予測対象: 翌日の東京（アメダス44132）の**日最高気温**
- 提出: 毎日17:10〜24:00 JST の間に1回（気象庁の17:00発表を見た後）→ picks/YYYY-MM-DD.json に**指紋だけ**を凍結
  （予約の実行は GitHub の側で6〜16時間遅れる事が有る。予約を1日5回に散らし、この時間に入った最初の回だけが出す。
  時間の外の回は採点だけをする。もう出した日は上書きしない・2027-01-01）
  （2026-12-20 Haruki 決定。自前の予想を結果の前に公開すると、気象業務法の予報業務の許可に
  当たる恐れがあるため。値は採点の時に塩と一緒に出し、誰でも指紋を照らせる。照らし方は README）
- 採点: 翌々日。絶対誤差（℃）。oracle = 誤差0
- 機体: jma（気象庁そのまま）/ openmeteo（別モデル）/ blend（平均）/ debias（自分の系統誤差を差し引く）
- 脳死ベンチ: persistence（今日の実績＝明日の予測）
- 判定日: n>=30日。撤退基準は本社 experiments.md の規約に明文化
"""

import hashlib
import json
import secrets
import urllib.request
import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent.parent / "collector"))
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pathlib as _pl, sys
sys.path.insert(0, str(_pl.Path(__file__).resolve().parent.parent / "collector"))  # 共通ランタイム

JST = timezone(timedelta(hours=9))
HERE = Path(__file__).resolve().parent
PICKS = HERE / "picks"
DATA = HERE / "data"
STATION = "44132"          # アメダス東京
AREA = "130000"            # 東京都の府県天気予報
DEBIAS_WINDOW = 30
# 結果の前の値の置き場。git には入れない（.gitignore）。ワークフローが actions/cache で
# 次の回へ渡す。公開の picks には指紋だけを書く
SEAL = HERE / ".seal" / "pending.json"
# この時刻（JST）から日付が替わるまでの間だけ、翌日分を出す。夜中に動いた回が出すと、気象庁の予報に翌日の気温が
# まだ無くて jma が棄権になり、persistence も夜中までの気温で計算していた（2026-12-31 までに58日）
OPEN_FROM = (17, 10)


def _get(url: str, tries: int = 3):
    for i in range(tries):
        try:
            from runtime import fetch as _rt
            return json.loads(_rt(url, interval=1.0, retries=3))
        except Exception:
            if i == tries - 1:
                raise


def _save_raw(name: str, obj) -> None:
    """生情報の保存（2026-08-24・Haruki方針「取れる生情報はできるだけ残す。HTMLは不要、中身が残ればいい」）。

    上書き・巻き取りで消える発表は、抽出後の1数値だけ残しても後から問い直せない。
    装飾は捨て、構造化された中身をそのまま日付つきで積む。
    """
    d = HERE / "data" / "raw"
    d.mkdir(parents=True, exist_ok=True)
    f = d / f"{name}_{datetime.now(JST):%Y-%m-%d}.json"
    f.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def jma_tomorrow_max(target) -> float | None:
    """気象庁の府県天気予報から対象日の最高気温を取る（17:00発表を想定）。"""
    j = _get(f"https://www.jma.go.jp/bosai/forecast/data/forecast/{AREA}.json")
    _save_raw("jma_forecast", j)          # 発表そのものを保存（天気・降水確率・週間も含む）
    for series in j[0]["timeSeries"]:
        a = series["areas"][0]
        if "temps" not in a:
            continue
        for t, v in zip(series["timeDefines"], a["temps"]):
            ts = datetime.fromisoformat(t)
            if ts.date() == target and ts.hour >= 9 and v != "":
                return float(v)
    return None


def openmeteo_tomorrow_max(target) -> float | None:
    url = ("https://api.open-meteo.com/v1/forecast?latitude=35.69&longitude=139.75"
           "&daily=temperature_2m_max&timezone=Asia%2FTokyo&forecast_days=3")
    try:
        j = _get(url, tries=2)
    except Exception as e:
        print(f"openmeteo取得失敗（{type(e).__name__}）→ この機体は棄権")
        return None
    d = j["daily"]
    for t, v in zip(d["time"], d["temperature_2m_max"]):
        if t == target.isoformat() and v is not None:
            return float(v)
    return None


def amedas_daily_max(day) -> float | None:
    """アメダスの3時間ファイルを1日分たどって日最高気温を出す（実況＝採点の正解）。"""
    temps = []
    for h in range(0, 24, 3):
        url = f"https://www.jma.go.jp/bosai/amedas/data/point/{STATION}/{day:%Y%m%d}_{h:02d}.json"
        try:
            j = _get(url, tries=2)
        except Exception:
            continue
        for rec in j.values():
            t = rec.get("temp")
            if t and t[1] == 0:      # 品質フラグ0=正常
                temps.append(float(t[0]))
    return max(temps) if temps else None


def load_ledger() -> dict:
    f = DATA / "ledger.json"
    return json.loads(f.read_text()) if f.exists() else {}


def save_ledger(d):
    DATA.mkdir(exist_ok=True)
    (DATA / "ledger.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def debias_offset(ledger) -> float:
    """直近30日で jma がどれだけ系統的にズレていたか（実況−予報の平均）。"""
    devs = [v["actual"] - v["picks"]["jma"]
            for v in list(ledger.values())[-DEBIAS_WINDOW:]
            if v.get("actual") is not None and v.get("picks", {}).get("jma") is not None]
    return round(sum(devs) / len(devs), 2) if devs else 0.0


def canonical(record: dict) -> str:
    """指紋を取る時の、値の並べ方（照らす人も同じ並べ方で計算する）。"""
    return json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def fingerprint(record: dict, salt: str) -> str:
    return "sha256:" + hashlib.sha256((salt + canonical(record)).encode("utf-8")).hexdigest()


def load_seal() -> dict:
    return json.loads(SEAL.read_text()) if SEAL.exists() else {}


def save_seal(d: dict) -> None:
    SEAL.parent.mkdir(parents=True, exist_ok=True)
    SEAL.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def submit() -> bool:
    """翌日分の予測を凍結してコミット対象に書く（あと出し禁止）。出したら True。"""
    now = datetime.now(JST)
    target = (now + timedelta(days=1)).date()
    if (now.hour, now.minute) < OPEN_FROM:
        print(f"{now:%H:%M} JST: 出す時間（{OPEN_FROM[0]}:{OPEN_FROM[1]:02d}〜24:00）の外 → 採点だけ")
        return False
    if (PICKS / f"{target}.json").exists():
        print(f"提出 {target}: もう出した → 上書きしない")
        return False
    ledger = load_ledger()
    jma = jma_tomorrow_max(target)
    om = openmeteo_tomorrow_max(target)
    today_actual = amedas_daily_max(now.date())      # persistence用（当日の途中までの最高）
    off = debias_offset(ledger)

    picks = {}
    if jma is not None:
        picks["jma"] = jma
        picks["debias"] = round(jma + off, 1)
    if om is not None:
        picks["openmeteo"] = om
    if jma is not None and om is not None:
        picks["blend"] = round((jma + om) / 2, 1)
    if today_actual is not None:
        picks["persistence"] = today_actual          # 脳死ベンチ

    record = {"target": str(target), "submitted_at": now.isoformat(timespec="seconds"),
              "debias_offset": off, "picks": picks,
              "absent": [n for n in ("jma", "openmeteo") if n not in picks]}
    salt = secrets.token_hex(16)
    seal = load_seal()
    seal[str(target)] = {"record": record, "salt": salt}
    save_seal(seal)
    PICKS.mkdir(exist_ok=True)
    (PICKS / f"{target}.json").write_text(json.dumps(
        {"target": str(target), "submitted_at": record["submitted_at"], "sealed": True,
         "fingerprint": fingerprint(record, salt),
         "note": "値は結果の後に、塩（salt）と一緒にこのファイルへ出す。照らし方は README"},
        ensure_ascii=False, indent=1), encoding="utf-8")
    # 値はログにも出さない（公開のリポジトリの Actions のログは誰でも読める）
    print(f"提出 {target}: 機体 {len(picks)} 本の指紋を凍結（値は結果の後に出す）")
    return True


def score():
    """提出済みで未採点の日を、アメダス実況で採点する。"""
    ledger = load_ledger()
    seal = load_seal()
    today = datetime.now(JST).date()
    before = json.dumps(ledger, sort_keys=True)
    for f in sorted(PICKS.glob("*.json")):
        day = datetime.fromisoformat(f.stem).date()
        if day >= today or f.stem in ledger and ledger[f.stem].get("actual") is not None:
            continue
        actual = amedas_daily_max(day)
        if actual is None:
            print(f"{day}: 実況が取れず採点保留")
            continue
        p = json.loads(f.read_text())
        if p.get("sealed"):
            p = reveal(f, p, seal)
            if p is None:
                ledger[f.stem] = {"actual": actual, "picks": {}, "err": {}, "seal_lost": True}
                print(f"採点 {day}: 実況 {actual}℃ / 封の中身が見つからず、全機体を棄権として記録")
                continue
        ledger[f.stem] = {"actual": actual, "picks": p["picks"],
                          "err": {k: round(abs(v - actual), 2) for k, v in p["picks"].items()}}
        print(f"採点 {day}: 実況 {actual}℃ / 誤差 {ledger[f.stem]['err']}")
    save_ledger(ledger)
    keep_from = today - timedelta(days=14)
    save_seal({k: v for k, v in seal.items() if datetime.fromisoformat(k).date() >= keep_from})
    if json.dumps(ledger, sort_keys=True) != before:      # 新しい採点が無い回は、成績表の時刻だけを書き換えない
        report(ledger)


def reveal(f: Path, p: dict, seal: dict) -> dict | None:
    """結果が出た日の封を開ける。指紋が合えば、値と塩を公開の picks に書く。"""
    item = seal.get(f.stem)
    if item is None:
        return None
    record, salt = item["record"], item["salt"]
    if fingerprint(record, salt) != p["fingerprint"]:
        raise SystemExit(f"{f.stem}: 封の中身と公開の指紋が合わない（書き換えの疑い）。採点を止める")
    opened = dict(record, sealed=False, fingerprint=p["fingerprint"], salt=salt,
                  revealed_at=datetime.now(JST).isoformat(timespec="seconds"))
    f.write_text(json.dumps(opened, ensure_ascii=False, indent=1), encoding="utf-8")
    # 封の中身は、ここでは消さない。開けた picks のコミットや push が落ちても、次の回に開け直せるように、
    # 14日を過ぎた分だけを score() の終わりに捨てる
    return record


def report(ledger):
    rows = [v for v in ledger.values() if v.get("actual") is not None]
    lines = ["# 気象リーグ（気象庁が常設ベンチ）", "",
             f"予測対象: 翌日の東京の日最高気温 / 採点: 絶対誤差(℃) / 生成: {datetime.now(JST):%Y-%m-%d %H:%M} JST", ""]
    if not rows:
        lines += ["（初日の採点待ち）"]
    else:
        names = sorted({k for r in rows for k in r["err"]})
        lines += [f"## 成績（{len(rows)}日）", "", "| 機体 | MAE(℃) | 最大誤差 | 出場 |", "|---|---|---|---|"]
        stats = []
        for n in names:
            e = [r["err"][n] for r in rows if n in r["err"]]
            if e:
                stats.append((sum(e) / len(e), n, max(e), len(e)))
        for mae, n, mx, cnt in sorted(stats):
            mark = "**" if n == "jma" else ""
            lines.append(f"| {mark}{n}{mark} | {mae:.2f} | {mx:.1f} | {cnt} |")
        lines += ["", "注: `jma`＝気象庁の17:00発表そのまま（強敵ベンチ）。"
                  "`persistence`＝今日の実績を明日の予測にする脳死ベンチ。"
                  "判定日 n≥30日。",
                  "注: 2026-12-31 の分までは、予約の実行の遅れで夜中や朝に出した日が混ざる"
                  "（その日は `jma` が棄権、`persistence` は出した時刻までの気温）。2027-01 からは17:10〜24:00に出した分だけ。"]
    (HERE / "reports" / "weather_forward.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:12]))


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "score":
        score()
    else:
        submit()
        score()
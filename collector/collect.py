#!/usr/bin/env python3
"""収集の実行入口。`python3 collector/collect.py [名前...]`（省略で全ソース）。

失敗しても他のソースは続行し、**最後にまとめて非ゼロ終了**する（1本の失敗で全部止めない）。
"""
import sys
from runtime import CollectError, FetchError, days_since_last, run
from sources import SOURCES

names = sys.argv[1:] or list(SOURCES)
failed = []
for n in names:
    spec = SOURCES.get(n)
    if not spec:
        print(f"!! 未知のソース: {n}")
        failed.append(n)
        continue
    try:
        run(spec, spec["parser"])
    except FetchError as e:
        # 何日か先まで同じ中身が出ているページ（宣言の ok_missed_days）は、1回つながらなくても何も失わない。
        # 失敗にすると、ほかのソースの本物の失敗が、知らせの中に埋もれる。続けて取れない時は失敗にする
        age, ok = days_since_last(spec), spec.get("ok_missed_days", 0)
        if ok and age is not None and age <= ok:
            print(f"・{n} は今回つながらなかった。{age}日前の分が有るので続ける（{ok}日を超えたら失敗にする）: {e}")
            continue
        print(f"!! {n} 失敗: {e}")
        failed.append(n)
    except CollectError as e:
        print(f"!! {n} 失敗: {e}")
        failed.append(n)
if failed:
    sys.exit(f"失敗 {len(failed)}件: {failed}")
print("全ソース正常")

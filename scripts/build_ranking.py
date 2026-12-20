#!/usr/bin/env python3
"""豆知識ごとの閲覧数を GoatCounter から集めて data/ranking.json を作る。

    python3 scripts/build_ranking.py [--site https://azuma-tax-office.goatcounter.com] [--days 365]

ホームページは豆知識を開くたびに /tips/税目-日付 を GoatCounter に数えさせている（tips.js の countView）。
GoatCounter の「Allow adding visitor counts on your website」を有効にしておくと、
/counter/パス.json でそのパスのこれまでの閲覧数を鍵なしで読めるので、data/posts.json の投稿ごとに読む。

- 閲覧が0件の投稿は書き出さない
- 読み取りが1件もできなかったとき（GoatCounter が止まっている・設定が無効など）は、前の data/ranking.json を残して失敗にする
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def count_of(site, path):
    url = site.rstrip("/") + "/counter/" + urllib.parse.quote(path, safe="") + ".json"
    req = urllib.request.Request(url, headers={"User-Agent": "homepage-ranking/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as res:
            data = json.load(res)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return 0  # まだ一度も数えられていないパス
        raise
    # count は "1,234" のような区切り付きの文字列で返る
    return int(str(data.get("count", "0")).replace(",", "").replace("\u202f", "").replace(" ", "") or 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default="https://azuma-tax-office.goatcounter.com")
    ap.add_argument("--days", type=int, default=365, help="この日数より前の投稿は数えない")
    ap.add_argument("--posts", default=str(ROOT / "data/posts.json"))
    ap.add_argument("--out", default=str(ROOT / "data/ranking.json"))
    a = ap.parse_args()

    posts = json.loads(Path(a.posts).read_text(encoding="utf-8"))
    since = (date.today() - timedelta(days=a.days)).isoformat()
    rows, ok, failed = [], 0, 0
    for p in posts:
        if str(p.get("date", "")) < since:
            continue
        path = "/tips/{}-{}".format(p["tax"], p["date"])
        try:
            n = count_of(a.site, path)
            ok += 1
        except Exception as e:  # noqa: BLE001  1件読めなくても続ける
            failed += 1
            print(f"読めませんでした：{path}（{e}）", file=sys.stderr)
            continue
        if n > 0:
            rows.append({"tax": p["tax"], "date": p["date"], "count": n})
        time.sleep(0.2)  # GoatCounter に負担をかけないよう間をあける

    print(f"読めた {ok} 件・読めなかった {failed} 件・閲覧のあった投稿 {len(rows)} 件")
    if ok == 0 and failed > 0:
        sys.exit("GoatCounter から1件も読めなかったので、data/ranking.json は前のまま残します")
    rows.sort(key=lambda r: (-r["count"], r["date"]), reverse=False)
    out = Path(a.out)
    out.write_text("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n", encoding="utf-8")
    print(f"{out} に書き出しました")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""4つの辞書のリポジトリに保存された Facebook 投稿を集めて data/posts.json を作る。

    python3 scripts/build_posts.py 所得税のフォルダ 消費税のフォルダ 法人税のフォルダ 相続税のフォルダ [--out data/posts.json]

各フォルダはリポジトリ（の posts/ を含むもの）。

- 所得税（income-tax-dictionary）: posts/日付.json が投稿案、posts/日付.done.json が投稿済みの印。
  印のある日だけ載せる。
- 消費税・法人税・相続税: 投稿できた日に posts/日付.json（date・tax・title・message・post_id）が保存される。

本文の最初の見出しの行（【…】。ホームページでは見出しとして別に出す）と、最後にある「HPアドレス」
（このホームページのアドレス）とハッシュタグの行は、ホームページでは要らないので外す。
"""
import argparse
import json
import re
import sys
from pathlib import Path

TAXES = ["income", "consumption", "corporate", "inheritance"]
DATE_FILE = re.compile(r"^(\d{4}-\d{2}-\d{2})\.json$")
HEAD = re.compile(r"^【[^】]*】\s*")


def trim(message):
    lines = message.strip().split("\n")
    # 最初の見出しの行（【今日の消費税区分】… など）
    if lines and HEAD.match(lines[0]):
        lines.pop(0)
    # 最後のハッシュタグの行
    while lines and lines[-1].strip() and all(w.startswith("#") for w in lines[-1].split()):
        lines.pop()
    # 「HPアドレス」の行と、そのあとのアドレスの行
    out, skip = [], False
    for ln in lines:
        if "HPアドレス" in ln:
            skip = True
            continue
        if skip and (ln.strip().startswith("http") or not ln.strip()):
            if ln.strip().startswith("http"):
                skip = False
            continue
        skip = False
        out.append(ln)
    return "\n".join(out).strip()


def title_of(message):
    first = message.strip().split("\n", 1)[0]
    return HEAD.sub("", first).strip()


def read_json(p):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"読めないファイルを飛ばします：{p}（{e}）", file=sys.stderr)
        return None


def collect(tax, repo):
    posts = []
    folder = Path(repo) / "posts"
    if not folder.is_dir():
        return posts
    for p in sorted(folder.iterdir()):
        m = DATE_FILE.match(p.name)
        if not m:
            continue
        day = m.group(1)
        d = read_json(p)
        if not isinstance(d, dict) or not d.get("message"):
            continue
        if tax == "income":
            done = folder / f"{day}.done.json"
            if not done.exists():
                continue  # 投稿していない（投稿案だけの）日
            post_id = (read_json(done) or {}).get("post_id", "")
            title = d.get("term") or title_of(d["message"])
        else:
            post_id = d.get("post_id", "")
            title = d.get("title") or title_of(d["message"])
        posts.append({
            "date": d.get("date") or day,
            "tax": tax,
            "title": title,
            "body": trim(d["message"]),
            "post_id": str(post_id or ""),
        })
    return posts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("income")
    ap.add_argument("consumption")
    ap.add_argument("corporate")
    ap.add_argument("inheritance")
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "data/posts.json"))
    a = ap.parse_args()
    posts = []
    for tax in TAXES:
        got = collect(tax, getattr(a, tax))
        print(f"{tax}: {len(got)} 件")
        posts += got
    posts.sort(key=lambda x: (x["date"], TAXES.index(x["tax"])), reverse=True)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    text = "[\n" + ",\n".join(json.dumps(p, ensure_ascii=False) for p in posts) + "\n]\n"
    out.write_text(text, encoding="utf-8")
    print(f"{out} に {len(posts)} 件を書き出しました")


if __name__ == "__main__":
    main()

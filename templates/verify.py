#!/usr/bin/env python3
"""公開前の検査。1つでも落ちたら公開しない（終了コード 1）。

    python3 verify.py index.html --today 2099-01-05

確認できるのは形と確認日だけで、内容が正しいかは分からない。
data-checked は「公式ページを実際に読み直した日」。これが古い項目があると止まる。
"""
import argparse
import datetime as dt
import re
import sys
from html.parser import HTMLParser

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
WEEK = "月火水木金土日"


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.errors, self.ids, self.anchors, self.items = [], [], [], [], []
        self.open_items = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        href = a.get("href") or ""
        if href.startswith("#"):
            self.anchors.append(href[1:])
        for item in self.open_items:
            if href.startswith("http"):
                item["links"] += 1
        if tag in VOID:
            return
        self.stack.append(tag)
        if "data-checked" in a or "data-end" in a:
            item = {"line": self.getpos()[0], "checked": a.get("data-checked"),
                    "end": a.get("data-end"), "links": 0, "text": "", "depth": len(self.stack)}
            self.items.append(item)
            self.open_items.append(item)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"{self.getpos()[0]}行目: </{tag}> の対応がずれています")
            if tag not in self.stack:
                return
            while self.stack[-1] != tag:
                self.stack.pop()
        self.stack.pop()
        self.open_items = [i for i in self.open_items if i["depth"] <= len(self.stack)]

    def handle_data(self, data):
        for item in self.open_items:
            item["text"] += data


def date(value):
    try:
        return dt.date.fromisoformat(value or "")
    except ValueError:
        return None


def check(html, today, max_age=7):
    """問題の一覧を返す。空なら合格。"""
    p = Page()
    p.feed(html)
    bad = list(p.errors)
    bad += [f"<{t}> が閉じられていません" for t in p.stack]
    bad += [f"id が重複しています: {i}" for i in sorted({i for i in p.ids if p.ids.count(i) > 1})]
    bad += [f"リンク先がありません: #{a}" for a in sorted(set(p.anchors) - set(p.ids))]
    for need in ("madoguchi", "kigen", "mikakunin", "kiroku"):
        if need not in p.ids:
            bad.append(f"必要な欄がありません: #{need}")
    if "非公式" not in html:
        bad.append("「非公式」の表示がありません")

    m = re.search(r'class="asof">(.*?)</span>', html, re.S)
    stamp = re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else ""
    want = f"{today.year}年{today.month}月{today.day}日（{WEEK[today.weekday()]}）"
    if want not in stamp:
        bad.append(f"確認日の表示が今日ではありません: {stamp or 'なし'}（正しくは {want}）")
    if len(stamp) > 100:
        bad.append("確認日の表示が100字を超えています")

    if not p.items:
        bad.append("data-checked の付いた項目が1つもありません")
    ends = []
    for i in p.items:
        where = f"{i['line']}行目「{' '.join(i['text'].split())[:24]}」"
        checked = date(i["checked"])
        if not checked:
            bad.append(f"{where}: data-checked がないか、日付の形が違います")
        elif checked > today:
            bad.append(f"{where}: data-checked が未来の日付です")
        elif (today - checked).days > max_age:
            bad.append(f"{where}: 公式ページを {(today - checked).days} 日読み直していません")
        if not i["links"]:
            bad.append(f"{where}: 出典のリンクがありません")
        if i["end"] is not None:
            end = date(i["end"])
            if not end:
                bad.append(f"{where}: data-end の日付の形が違います")
                continue
            ends.append(end)
            shown = re.search(r"(\d+)/(\d+)（(.)）", i["text"])
            if shown and (int(shown[1]), int(shown[2]), shown[3]) != (end.month, end.day, WEEK[end.weekday()]):
                bad.append(f"{where}: 表示の日付か曜日が data-end（{end}）と合いません")
    if ends != sorted(ends):
        bad.append("期限の一覧が早い順に並んでいません")
    return bad


def main():
    ap = argparse.ArgumentParser(description="公開前の検査")
    ap.add_argument("file")
    ap.add_argument("--today", required=True, type=dt.date.fromisoformat, help="日本時間の今日（YYYY-MM-DD）")
    ap.add_argument("--max-age", type=int, default=7, help="読み直しの間隔の上限（日）")
    args = ap.parse_args()
    with open(args.file, encoding="utf-8") as f:
        bad = check(f.read(), args.today, args.max_age)
    for b in bad:
        print("NG", b)
    print("不合格: 公開しないでください" if bad else "合格: 形と確認日に問題はありません（内容の正しさは別に確認してください）")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

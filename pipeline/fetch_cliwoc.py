# -*- coding: utf-8 -*-
"""
fetch_cliwoc.py — 下载 CLIWOC 2.1 航海日志数据集(约 167MB, Git LFS)

数据源:Steven Ottens 重整版 CLIWOC 2.1(原始 CLIWOC, EU 项目, 28.7 万条 1750-1850 航海日志)
  页面  https://stvno.github.io/page/cliwoc/
  文件用 Git LFS 存储,需走 media.githubusercontent.com 媒体端点取真实内容(raw 给的是指针)。

输出: data/raw/CLIWOC21.tsv
仅用标准库 urllib。
"""
import os
import urllib.request

URL = ("https://media.githubusercontent.com/media/stvno/stvno.github.io/"
       "master/page/cliwoc/CLIWOC21.tsv")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "raw", "CLIWOC21.tsv")


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    print(f"[下载] {URL}")
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=300) as r, open(OUT, "wb") as f:
        total = 0
        while True:
            chunk = r.read(1 << 20)            # 1MB
            if not chunk:
                break
            f.write(chunk); total += len(chunk)
            if total % (10 << 20) < (1 << 20):
                print(f"    {total/1e6:.0f} MB…")
    print(f"  → {OUT}  ({total/1e6:.1f} MB)")


if __name__ == "__main__":
    main()

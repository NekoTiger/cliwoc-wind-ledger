# -*- coding: utf-8 -*-
"""
build.py — 清洗 CLIWOC21.tsv → 前端用的航次轨迹数据

输入: data/raw/CLIWOC21.tsv  (28.7 万条逐条日志观测)
逻辑: 按 LogbookIdent 把逐条观测聚合成"航次轨迹",每点带气象(风向/风力/气温),
      航次带元数据(船名/国籍/船型/起讫/船长/年代)。
输出: web/data.js  window.CLIWOC = { voyages:[...], meta:{...} }
      每航次 pts = [[lon,lat,year,windDir,windForce,airTemp]...]  (-999=缺失)
仅标准库。
"""
import os
import csv
import json
import math

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "data", "raw", "CLIWOC21.tsv")
MISS = -999


def fnum(v):
    if v is None:
        return None
    v = v.strip()
    if v == "" or v.lower() in ("na", "nan", "null"):
        return None
    try:
        f = float(v)
        return f if not math.isnan(f) else None
    except ValueError:
        return None


def s(v):
    v = (v or "").strip()
    return v if v and v.lower() not in ("na", "nan", "null", "unknown") else None


def main():
    if not os.path.exists(SRC):
        print("[x] 未找到 data/raw/CLIWOC21.tsv，先运行 fetch_cliwoc.py")
        raise SystemExit(1)

    print("[1/3] 流式解析 TSV + 按航次聚合")
    voyages = {}
    n = 0
    with open(SRC, "r", encoding="utf-8", errors="ignore", newline="") as f:
        rd = csv.DictReader(f, delimiter="\t")
        for row in rd:
            n += 1
            lat, lon = fnum(row.get("latitude")), fnum(row.get("longitude"))
            if lat is None or lon is None or abs(lat) > 90 or abs(lon) > 180:
                continue
            key = s(row.get("LogbookIdent")) or (s(row.get("ShipName")) or "?") + "|" + (s(row.get("VoyageFrom")) or "")
            yr = fnum(row.get("Year")) or fnum(row.get("YR"))
            mo = fnum(row.get("Month")) or fnum(row.get("MO")) or 0
            dy = fnum(row.get("Day")) or fnum(row.get("DY")) or 0
            wd = fnum(row.get("D"))           # 风向(度)
            wf = fnum(row.get("W"))           # 风速 m/s
            at = fnum(row.get("AT"))          # 气温 °C
            v = voyages.get(key)
            if v is None:
                v = voyages[key] = {
                    "ship": s(row.get("ShipName")) or "无名船",
                    "nat": s(row.get("Nationality")) or "Unknown",
                    "type": s(row.get("ShipType")),
                    "from": s(row.get("VoyageFrom")), "to": s(row.get("VoyageTo")),
                    "cap": s(row.get("Name1")), "company": s(row.get("Company")),
                    "_pts": [],
                }
            v["_pts"].append((yr or 0, mo, dy,
                              round(lon, 3), round(lat, 3), int(yr) if yr else MISS,
                              int(wd) if wd is not None else MISS,
                              round(wf, 1) if wf is not None else MISS,
                              round(at, 1) if at is not None else MISS))
    print(f"      读取 {n} 行,聚合 {len(voyages)} 个航次")

    print("[2/3] 排序 + 过滤(航次点数≥2)")
    out = []
    for key, v in voyages.items():
        pts = sorted(v["_pts"])                       # 按 年,月,日 排序
        if len(pts) < 2:
            continue
        seq = [[p[3], p[4], p[5], p[6], p[7], p[8]] for p in pts]
        yrs = [p[5] for p in pts if p[5] != MISS]
        out.append({
            "ship": v["ship"], "nat": v["nat"], "type": v["type"],
            "from": v["from"], "to": v["to"], "cap": v["cap"], "company": v["company"],
            "y0": min(yrs) if yrs else None, "y1": max(yrs) if yrs else None,
            "pts": seq,
        })
    out.sort(key=lambda x: x["y0"] or 9999)
    npts = sum(len(v["pts"]) for v in out)
    print(f"      有效航次 {len(out)}  总点数 {npts}")

    # 国籍统计
    from collections import Counter
    natc = Counter(v["nat"] for v in out)
    yrs = [v["y0"] for v in out if v["y0"]]
    meta = {
        "n_voyages": len(out), "n_points": npts,
        "year_min": min(yrs) if yrs else None, "year_max": max(yrs) if yrs else None,
        "nationalities": natc.most_common(),
        "pt_fields": ["lon", "lat", "year(-999缺)", "windDir度(-999缺)", "windForce m/s", "airTemp°C"],
        "source": "CLIWOC 2.1 (Steven Ottens / EU CLIWOC project)",
    }
    print(f"      国籍: {natc.most_common(6)}  年代 {meta['year_min']}~{meta['year_max']}")

    print("[3/3] 写出 web/data.js")
    web = os.path.join(ROOT, "web")
    os.makedirs(web, exist_ok=True)
    with open(os.path.join(web, "data.js"), "w", encoding="utf-8") as f:
        f.write("window.CLIWOC = ")
        json.dump({"voyages": out, "meta": meta}, f, ensure_ascii=False)
        f.write(";\n")
    mb = os.path.getsize(os.path.join(web, "data.js")) / 1e6
    print(f"      → web/data.js  ({mb:.1f} MB)")


if __name__ == "__main__":
    main()

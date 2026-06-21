# 风之账本 · 大航海时代航海日志可视化（CLIWOC）

> 把 18–19 世纪英、荷、西、法等国帆船船长亲笔记录的 **1130 次航行、16 万条日志观测**
> 渲染成一颗交互式 3D 地球：按国籍着色的航线，随世纪推移在大洋上铺展；点击任意航线，
> 读它的船名、船长、起讫与沿途风力气温。
>
> 课程方向：高维 / 时空数据可视化（3D 地理 + 时间维 + 多变量气象 + 交互探索）。

## 数据来源
[CLIWOC 2.1](https://stvno.github.io/page/cliwoc/)（EU CLIWOC 项目，Steven Ottens 重整版），
原始为 18–19 世纪英/荷/西/法帆船的真实航海日志。经清洗得到：
- **1,130 个航次**、**162,194 条日志观测点**，年代 **1662–1854**
- 每点含：经纬度、年月日、**风向 D / 风力 W(m/s) / 气温 AT(°C)**
- 每航次含：船名、国籍、船型、船东、船长、航线起讫(VoyageFrom/To)

## 目录结构
```
风之账本/
├─ pipeline/
│  ├─ fetch_cliwoc.py   从 GitHub LFS 媒体端点下载 CLIWOC21.tsv(约100MB)
│  └─ build.py          清洗 + 按 LogbookIdent 聚合成航次 → web/data.js
├─ web/
│  ├─ index.html        Three.js 3D 地球 + 航线(按国籍色) + 时间轴 + 日志档案
│  ├─ data.js           清洗后内嵌数据(window.CLIWOC)
│  ├─ lib/              离线 three.js r128 + OrbitControls + UnrealBloom
│  └─ textures/         地球昼/夜贴图
└─ data/raw/            原始 TSV(不入库, 可重新下载)
```

## 运行
```powershell
cd pipeline
python fetch_cliwoc.py   # 下载原始数据
python build.py          # 清洗生成 web/data.js
# 双击打开 web/index.html
```

## 交互（v1）
- 拖拽旋转 / 滚轮缩放 / 自转(可暂停)。
- 时间轴 1662–1854：只显示起航年份 ≤ 当前值的航次；“播放历史”自动推进，看航线随世纪铺满大洋。
- 国籍图例：点击筛选英(蓝)/荷(橙)/西(红)/法(白)等。
- 点击航线 → 日志档案（船名/国籍/船型/船长/起讫 + 沿途平均气温与风力）。

## 路线图
- **v2**：动态风场粒子层（风向风力）、上帝视角↔船长第一人称航线回放。
- **v3**：跨维联动过滤（框选海域→气温/风力图表刷新）、历史事件入口（1816 无夏之年、信风带 Doldrums）、Kalman/B 样条航位推算轨迹平滑（原始 vs 修正开关）。

## 技术栈与课程方法对齐
- **主可视化 `web/index.html`**：**Leaflet 2D 暗色地图 + WebGL 着色器渲染 16 万航点**
  —— 采用**课程第 12 章「Many Points with Leaflet WebGL」**的方法（自写 GLSL 顶点/片元着色器
  + `LatLongToPixelXY` 墨卡托投影 + mapMatrix 像素矩阵），在课程片元着色器基础上改用顶点色实现**按国籍着色**。
  > 注:课程附带的 `L.CanvasOverlay` 插件与当前 leaflet.js 版本不兼容(其 WebGL 画布未被合成),
  > 故改用**等价的自管理覆盖画布**(同样的着色器与墨卡托矩阵);并优化为「墨卡托坐标缓冲只在筛选时
  > 重建,平移/缩放仅更新矩阵」,渲染 16 万点流畅。
- 多变量气象（风向/风力/气温）→ 可扩展为**平行坐标（课程第 13 章）/ 热力图（第 7 章）**联动视图。
- `web/globe-3d.html`：Three.js 3D 地球版（**额外 bonus**，非课程方法）。
- 数据下载/清洗：Python 标准库，零第三方依赖。

> 底图瓦片来自 CARTO（需联网）；航点 WebGL 层与数据均为本地。

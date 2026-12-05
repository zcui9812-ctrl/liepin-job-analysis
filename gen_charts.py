"""生成演示报告图表"""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# 中文字体
font_manager.fontManager.addfont("C:/Windows/Fonts/msyh.ttc")
plt.rcParams["font.family"] = "Microsoft YaHei"
plt.rcParams["axes.unicode_minus"] = False

with open("stats_result.json", encoding="utf-8") as f:
    stats = json.load(f)

OUT = "charts"
import os
os.makedirs(OUT, exist_ok=True)

# 配色（跟封面呼应：深蓝底亮色）
C_MAIN = "#2E6FD8"
C_ACCENT = "#FF6B35"
C_GRAY = "#8A99AD"

# ---- 图1：城市分布 Top8 ----
cities = stats["城市分布"][:8]
names = [c[0] for c in cities][::-1]
vals = [c[1] for c in cities][::-1]
fig, ax = plt.subplots(figsize=(8, 5), dpi=150)
bars = ax.barh(names, vals, color=[C_ACCENT if n == "上海" else C_MAIN for n in names])
ax.set_title("岗位数量城市分布 Top8", fontsize=15, fontweight="bold", pad=12)
ax.set_xlabel("岗位数")
for b, v in zip(bars, vals):
    ax.text(b.get_width() + 8, b.get_y() + b.get_height()/2, str(v), va="center", fontsize=10)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig(f"{OUT}/chart_city.png", bbox_inches="tight")
plt.close()

# ---- 图2：薪资分布 ----
salary = stats["薪资分布(k)"]
labels = [s[0] for s in salary]
counts = [s[1] for s in salary]
fig, ax = plt.subplots(figsize=(9, 5), dpi=150)
bars = ax.bar(labels, counts, color=C_MAIN)
# 高亮 20-30k 最大档
max_idx = counts.index(max(counts))
bars[max_idx].set_color(C_ACCENT)
ax.set_title("薪资分布（平均月薪，k）", fontsize=15, fontweight="bold", pad=12)
ax.set_ylabel("岗位数")
ax.tick_params(axis="x", rotation=45)
for b, v in zip(bars, counts):
    if v > 100:
        ax.text(b.get_x() + b.get_width()/2, b.get_height() + 10, str(v), ha="center", fontsize=9)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig(f"{OUT}/chart_salary.png", bbox_inches="tight")
plt.close()

# ---- 图3：三种岗位平均薪资对比 ----
kw_salary = stats["搜索词平均薪资(k)"]
items = sorted(kw_salary.items(), key=lambda x: x[1], reverse=True)
fig, ax = plt.subplots(figsize=(7, 4.5), dpi=150)
bars = ax.bar([i[0] for i in items], [i[1] for i in items], color=[C_ACCENT, C_MAIN, C_MAIN])
ax.set_title("三类岗位平均薪资对比（k/月）", fontsize=15, fontweight="bold", pad=12)
for b, (name, val) in zip(bars, items):
    ax.text(b.get_x() + b.get_width()/2, b.get_height() + 0.4, f"{val}k", ha="center", fontsize=12, fontweight="bold")
ax.set_ylim(0, 30)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig(f"{OUT}/chart_kw_salary.png", bbox_inches="tight")
plt.close()

# ---- 图4：学历要求 ----
edu = stats["学历要求分布"]
# 合并统招本科到本科
edu_merged = {}
for name, cnt in edu:
    key = "本科" if "本科" in name else name
    edu_merged[key] = edu_merged.get(key, 0) + cnt
edu_sorted = sorted(edu_merged.items(), key=lambda x: x[1], reverse=True)
# 小于2%的切片合并为"其他"
total = sum(c for _, c in edu_sorted)
main = [(n, c) for n, c in edu_sorted if c / total >= 0.02]
other = total - sum(c for _, c in main)
if other > 0:
    main.append(("其他", other))
edu_sorted = main

# 环形图 + 引导线标注（类别名+数量+百分比全放图外引线端点）
fig, ax = plt.subplots(figsize=(9, 5.5), dpi=150)
values = [c for _, c in edu_sorted]
labels_full = [f"{n}  {c}条（{c/total*100:.1f}%）" for n, c in edu_sorted]
colors = [C_MAIN, C_ACCENT, "#5A7184", "#3D5568", "#2A3B4D"][:len(edu_sorted)]

wedges, _ = ax.pie(
    values, colors=colors, startangle=90,
    wedgeprops={"width": 0.42, "edgecolor": "white", "linewidth": 2},
)
# 引导线标注（带防重叠：小切片标签按垂直位置分层错开）
import math
placed = []  # 已放置标签的 (y, x_dir) 记录
MIN_GAP = 0.16  # 同侧标签最小垂直间距
for i, w in enumerate(wedges):
    ang = (w.theta1 + w.theta2) / 2
    x, y = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    ha = "left" if x >= 0 else "right"
    # 目标标签位置：径向外推
    tx, ty = x * 1.25, y * 1.18
    # 顶部标签别撞标题：y 太高的往下压
    if ty > 1.12:
        ty = 1.12
    # 防重叠：同侧（x同号）标签按 y 排序，太近就往上/下推
    side = 1 if x >= 0 else -1
    for py, pside in placed:
        if pside == side and abs(ty - py) < MIN_GAP:
            ty = py + MIN_GAP * (1 if ty >= py else -1)
    placed.append((ty, side))
    ax.annotate(
        labels_full[i],
        xy=(x * 0.99, y * 0.99),
        xytext=(tx, ty),
        ha=ha, va="center", fontsize=10,
        arrowprops={"arrowstyle": "-", "color": colors[i], "lw": 1.2,
                    "connectionstyle": "angle3,angleA=0,angleB=90"},
    )
# 中心文字：总数
ax.text(0, 0.08, f"{total:,}", ha="center", va="center", fontsize=22, fontweight="bold", color="#1a1a2e")
ax.text(0, -0.12, "岗位总数", ha="center", va="center", fontsize=10, color="#8A99AD")
ax.set_title("学历要求分布", fontsize=15, fontweight="bold", pad=16)
plt.tight_layout()
plt.savefig(f"{OUT}/chart_edu.png", bbox_inches="tight", facecolor="white")
plt.close()

print("图表生成完成:", os.listdir(OUT))

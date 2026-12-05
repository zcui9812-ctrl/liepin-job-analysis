"""猎聘 2474 条岗位数据 - 清洗+统计分析"""
from openpyxl import load_workbook
from collections import Counter
import re
import json

PATH = "liepin_batch.xlsx"

wb = load_workbook(PATH, read_only=True)
ws = wb.active
rows = list(ws.iter_rows(values_only=True))
header = rows[0]
data = rows[1:]
wb.close()

print(f"原始数据: {len(data)} 条")

# ---- 1. 清洗 ----
clean = []
skipped = 0
for r in data:
    title, salary, area, exp, edu, company, industry, scale, link, kw, city = r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10], r[11]
    if not title or not salary:
        skipped += 1
        continue
    # 解析薪资 "25-50k·14薪" / "6-7k" / "1-2万" 等
    m = re.match(r"(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)([kKwW万])", str(salary))
    if not m:
        skipped += 1
        continue
    low, high, unit = float(m.group(1)), float(m.group(2)), m.group(3)
    if unit.lower() == "w" or unit == "万":
        low, high = low * 10, high * 10  # 万->k
    avg = (low + high) / 2
    clean.append({
        "title": title, "salary": salary, "low": low, "high": high, "avg": avg,
        "area": area or "", "exp": exp or "", "edu": edu or "",
        "company": company or "", "industry": industry or "", "scale": scale or "",
        "keyword": kw or "", "city": city or "",
    })

print(f"有效数据: {len(clean)} 条 (跳过 {skipped} 条无法解析薪资的)")

# ---- 2. 统计 ----
stats = {}

# 城市（取"-"前部分）
city_counter = Counter(c["area"].split("-")[0] for c in clean if c["area"])
stats["城市分布"] = city_counter.most_common(10)

# 搜索词
kw_counter = Counter(c["keyword"] for c in clean)
stats["搜索词分布"] = kw_counter.most_common()

# 各搜索词平均薪资
kw_salary = {}
for c in clean:
    kw_salary.setdefault(c["keyword"], []).append(c["avg"])
stats["搜索词平均薪资(k)"] = {k: round(sum(v)/len(v), 1) for k, v in kw_salary.items()}

# 经验要求
exp_counter = Counter(c["exp"] for c in clean if c["exp"])
stats["经验要求分布"] = exp_counter.most_common()

# 学历要求
edu_counter = Counter(c["edu"] for c in clean if c["edu"])
stats["学历要求分布"] = edu_counter.most_common()

# 薪资区间分布
salary_bands = Counter()
for c in clean:
    band = int(c["avg"] // 10) * 10
    salary_bands[f"{band}-{band+10}k"] += 1
stats["薪资分布(k)"] = sorted(salary_bands.items(), key=lambda x: float(x[0].split("-")[0]))

# 行业 Top10
industry_counter = Counter(c["industry"] for c in clean if c["industry"])
stats["行业Top10"] = industry_counter.most_common(10)

# 职位名称关键词
title_counter = Counter()
keywords_pool = ["爬虫", "数据分析", "Python", "开发", "工程师", "大数据", "AI", "算法", "数据挖掘", "ETL"]
for c in clean:
    for kw in keywords_pool:
        if kw in c["title"]:
            title_counter[kw] += 1
stats["职位名称关键词"] = title_counter.most_common()

print("\n===== 统计结果 =====")
for k, v in stats.items():
    print(f"\n{k}:")
    for item, cnt in (v if isinstance(v, list) else v.items()):
        print(f"  {item}: {cnt}")

# 保存统计结果
with open("stats_result.json", "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2, default=str)
print("\n统计已存: stats_result.json")

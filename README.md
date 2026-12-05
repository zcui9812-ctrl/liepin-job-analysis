猎聘岗位数据采集与分析流水线
多关键词 × 多城市批量采集 → 数据清洗 → 统计分析 → 可视化报告
样本：2,474 条原始数据 / 2,469 条清洗有效

[Image blocked: 分析报告]

功能
批量采集：3 个关键词 × 6 个城市组合跑批，自动翻页、去重、断点保存
数据清洗：薪资字段解析（25-50k → 数值化最低/最高/均值）
统计分析：城市分布、薪资分布、学历要求、行业 Top10
可视化：matplotlib 中文图表（条形/柱状/环形，自动高亮峰值）
快速开始
pip install requests openpyxl matplotlib

# 1. 把浏览器登录猎聘后的 Cookie 完整字符串存入 liepin_cookie_str.txt
# 2. 依次运行：
python liepin_batch.py     # 采集（产出 liepin_batch.xlsx）
python analyze_batch.py    # 统计（产出 stats_result.json）
python gen_charts.py       # 图表（产出 charts/ 目录）

## 采集结果示例

| 指标 | 数值 |
|------|------|
| 城市岗位 Top1 | 上海（595 条） |
| 爬虫岗平均薪资 | 26.2k/月 |
| 本科及以上学历占比 | 75% |
| 10-30k 薪资带占比 | 61% |

## 技术栈

`Requests` `Openpyxl` `Matplotlib` `JSONPath`

## 说明

- Cookie 仅存本地 `liepin_cookie_str.txt`（已在 .gitignore 中），不会提交
- 采集频率已控制（每页间隔 2 秒），请勿用于高并发场景
- 数据仅供学习研究，请遵守目标网站的服务条款

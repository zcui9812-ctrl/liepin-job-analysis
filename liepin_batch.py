"""猎聘批量采集：多关键词多城市，产出合并 Excel
使用前：把浏览器登录猎聘后的完整 Cookie 字符串存到同目录 liepin_cookie_str.txt（勿提交）
"""
import requests
import json
import uuid
import time
from urllib.parse import quote
from openpyxl import Workbook

API_URL = "https://api-c.liepin.com/api/com.liepin.searchfront4c.pc-search-job"
COOKIE_PATH = "liepin_cookie_str.txt"  # 本地文件，勿提交到 Git
OUTPUT = "liepin_batch.xlsx"

# 采集计划：关键词 x 城市
CITY_CODES = {
    "北京": "020", "上海": "040", "广州": "210",
    "深圳": "050", "武汉": "600", "杭州": "080",
}
KEYWORDS = ["爬虫", "数据分析", "Python"]

with open(COOKIE_PATH, encoding="utf-8") as f:
    COOKIE_STR = f.read().strip()

def get_xsrf_token(cookie_str):
    for part in cookie_str.split(";"):
        part = part.strip()
        if part.startswith("XSRF-TOKEN="):
            return part.split("=", 1)[1]
    return ""

XSRF_TOKEN = get_xsrf_token(COOKIE_STR)

wb = Workbook()
ws = wb.active
ws.title = "猎聘职位"
ws.append(["序号", "职位名称", "薪资", "地区", "经验", "学历", "公司", "行业", "规模", "链接", "搜索词", "城市"])
seen_job_ids = set()

def make_headers(keyword, city):
    encoded_key = quote(keyword)
    return {
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json;charset=UTF-8",
        "X-Client-Type": "web",
        "X-Fscp-Fe-Version": "",
        "X-Fscp-Version": "1.1",
        "X-Fscp-Std-Info": json.dumps({"client_id": "40108"}),
        "X-Fscp-Bi-Stat": json.dumps({"location": f"https://www.liepin.com/zhaopin/?city={city}&dq={city}&currentPage=0&pageSize=40&key={encoded_key}&sfrom=search_job_pc"}, ensure_ascii=False),
        "X-Requested-With": "XMLHttpRequest",
        "X-Fscp-Trace-Id": str(uuid.uuid4()),
        "X-XSRF-TOKEN": XSRF_TOKEN,
        "Origin": "https://www.liepin.com",
        "Referer": f"https://www.liepin.com/zhaopin/?city={city}&key={encoded_key}",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/156.0.0.0 Safari/537.36 Edg/156.0.0.0",
        "Cookie": COOKIE_STR,
    }

def make_body(keyword, city, page):
    return {
        "data": {
            "mainSearchPcConditionForm": {
                "city": city, "dq": city, "currentPage": page, "pageSize": 40,
                "key": keyword, "suggestTag": "", "workYearCode": "", "compId": "",
                "compName": "", "compTag": "", "industry": "", "salaryCode": "", "jobKind": "",
                "compScale": "", "compKind": "", "compStage": "", "eduLevel": "", "otherCity": "",
                "salaryLow": "", "salaryHigh": "", "hrActiveTimeCode": "",
            },
            "passThroughForm": {"ckId": "", "skId": "", "fkId": "", "scene": "input", "sfrom": "search_job_pc"},
        }
    }

def fetch(keyword, city, page):
    resp = requests.post(API_URL, headers=make_headers(keyword, city), json=make_body(keyword, city, page), timeout=15)
    resp.raise_for_status()
    data = resp.json()
    if data.get("flag") != 1:
        return [], {}
    inner = data["data"]["data"]
    return inner.get("jobCardList", []), data["data"].get("pagination", {})

def save_jobs(jobs, keyword, city):
    added = 0
    for item in jobs:
        job = item.get("job", {})
        comp = item.get("comp", {})
        job_id = job.get("jobId", "")
        if not job_id or job_id in seen_job_ids:
            continue
        seen_job_ids.add(job_id)
        ws.append([
            len(seen_job_ids), job.get("title", ""), job.get("salary", ""), job.get("dq", ""),
            job.get("requireWorkYears", ""), job.get("requireEduLevel", ""),
            comp.get("compName", ""), comp.get("compIndustry", ""), comp.get("compScale", ""),
            job.get("link", ""), keyword, city,
        ])
        added += 1
    return added

total = 0
for keyword in KEYWORDS:
    for city_name, city_code in CITY_CODES.items():
        print(f"\n### {keyword} @ {city_name}")
        page = 0
        while True:
            try:
                jobs, pagination = fetch(keyword, city_code, page)
            except Exception as e:
                print(f"  [!] 第{page+1}页失败: {e}")
                time.sleep(5)
                break
            if not jobs:
                break
            added = save_jobs(jobs, keyword, city_name)
            total += added
            print(f"  第{page+1}页: {len(jobs)}条, 新增{added} (累计{total})")
            wb.save(OUTPUT)
            total_pages = pagination.get("totalPage", 1)
            if page >= total_pages - 1 or page >= 4:  # 每组最多5页
                break
            page += 1
            time.sleep(2)
        time.sleep(2)

wb.save(OUTPUT)
print(f"\n完成! 共 {total} 条 → {OUTPUT}")

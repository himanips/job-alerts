import json, re, datetime, requests
from urllib.parse import urljoin
from bs4 import BeautifulSoup

JOB = r"recruit|vacanc|notification|apply|ನೇಮಕಾತಿ|ಅಧಿಸೂಚನೆ"
# name, page, pattern a link's text must match
SOURCES = [
    ("IB (MHA)", "https://www.mha.gov.in/index.php/vacancies", r"intelligence bureau|\bIB\b|ACIO"),
    ("KPSC", "https://kpsc.kar.nic.in", JOB),
    ("KEA", "https://cetonline.karnataka.gov.in/kea/", JOB),
    ("Karnataka Police", "https://ksp-recruitment.in/", JOB),
]

try:
    old = {j["url"]: j for j in json.load(open("jobs.json", encoding="utf-8"))["jobs"]}
except FileNotFoundError:
    old = {}

now = datetime.datetime.now(datetime.timezone.utc).isoformat()
status = {}
for name, page, pattern in SOURCES:
    try:
        r = requests.get(page, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        found = 0
        for a in BeautifulSoup(r.content, "html.parser").find_all("a", href=True):
            title = " ".join(a.get_text(" ").split())
            url = urljoin(page, a["href"])
            if url.startswith("http") and re.search(pattern, title, re.I):
                old.setdefault(url, {"source": name, "title": title, "url": url, "first_seen": now})
                found += 1
        status[name] = f"{found} links found"
    except Exception as e:
        status[name] = f"failed: {type(e).__name__}"

cutoff = (datetime.datetime.now() - datetime.timedelta(days=90)).year

def recent(job):
    years = [int(y) for y in re.findall(r"20\d\d", job["title"])]
    return not years or max(years) >= cutoff

jobs = sorted(filter(recent, old.values()), key=lambda j: j["first_seen"], reverse=True)

with open("jobs.json", "w", encoding="utf-8") as f:
    json.dump({"updated": now, "status": status, "jobs": jobs}, f, ensure_ascii=False, indent=1)
print(status)

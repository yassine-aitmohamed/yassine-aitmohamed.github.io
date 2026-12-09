import hashlib, html, os, pathlib, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

TITLE = "Section ideals and ramification of Ore extensions"
AUTHOR = "ait mohamed"
SLOT = "section-ideals"
PDF_NAME = "section-ideals-ramification-ore.pdf"
UA = {"User-Agent": "yassine-aitmohamed.github.io (mailto:yassine.ait.mohamed@usherbrooke.ca)"}

root = pathlib.Path(sys.argv[1]).resolve()
dry = len(sys.argv) > 2 and sys.argv[2] == "dry"


def norm(s):
    return re.sub(r"\s+", " ", s).strip().lower()


def same_title(t):
    t = norm(t)
    return "section ideal" in t and "ramification" in t


def get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except Exception as e:
            print(f"request failed ({e}), attempt {k + 1}/{tries}")
            time.sleep(10 * (k + 1))
    return None


def from_api():
    q = urllib.parse.quote(f'ti:"{TITLE}"')
    data = get(f"https://export.arxiv.org/api/query?search_query={q}&max_results=20")
    if not data:
        return None
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for e in ET.fromstring(data).findall("a:entry", ns):
        title = e.findtext("a:title", "", ns)
        authors = " ".join(norm(a.findtext("a:name", "", ns)) for a in e.findall("a:author", ns))
        if same_title(title) and AUTHOR in authors.replace("-", " "):
            return e.findtext("a:id", "", ns).rsplit("/abs/", 1)[-1]
    return None


def from_search():
    q = urllib.parse.urlencode({"query": TITLE, "searchtype": "title"})
    data = get(f"https://arxiv.org/search/?{q}")
    if not data:
        return None
    page = data.decode("utf-8", "replace")
    for block in page.split('<li class="arxiv-result">')[1:]:
        m = re.search(r'arxiv\.org/abs/([0-9]{4}\.[0-9]{4,5}(?:v[0-9]+)?)', block)
        t = re.search(r'<p class="title is-5 mathjax">(.*?)</p>', block, re.S)
        if m and t and same_title(re.sub(r"<[^>]+>", "", html.unescape(t.group(1)))) \
                and AUTHOR in norm(html.unescape(block)).replace("-", " "):
            return m.group(1)
    return None


def output(**kv):
    path = os.environ.get("GITHUB_OUTPUT")
    for k, v in kv.items():
        print(f"{k}={v}")
        if path:
            with open(path, "a") as f:
                f.write(f"{k}={v}\n")


page = root / "research.html"
text = page.read_text(encoding="utf-8")
block = re.compile(rf"      <!-- release:{SLOT} -->\n(.*?)      <!-- /release:{SLOT} -->\n", re.S)
m = block.search(text)
if not m:
    print("entry already released")
    output(found="false")
    sys.exit(0)

aid = from_api() or from_search()
if not aid:
    print("not on arXiv yet")
    output(found="false")
    sys.exit(0)
aid = re.sub(r"v[0-9]+$", "", aid)
print(f"found arXiv:{aid}")

pdf = get(f"https://arxiv.org/pdf/{aid}")
if not pdf or not pdf.startswith(b"%PDF") or len(pdf) < 50_000:
    print("pdf not available yet")
    output(found="false")
    sys.exit(0)

if dry:
    print(f"dry run: pdf of {len(pdf)} bytes, nothing written")
    output(found="false", arxiv=aid)
    sys.exit(0)

(root / "Documents research" / PDF_NAME).write_bytes(pdf)
v = hashlib.sha256(pdf).hexdigest()[:8]
link = f' · <a href="Documents%20research/{PDF_NAME}?v={v}" target="_blank" rel="noopener">pdf</a>'
entry = m.group(1).replace('<span class="status">Submitted</span><br>',
                           f'<span class="status">Submitted</span>{link}<br>', 1)
if link not in entry:
    sys.exit("status line not found")
page.write_text(text[:m.start()] + entry + text[m.end():], encoding="utf-8")
output(found="true", arxiv=aid)

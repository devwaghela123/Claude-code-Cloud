"""Asset fetcher: Poly Haven (CC0) + BlenderKit (royalty-free). Usage:
  fetch.py ph_model <id> <res>   ph_tex <id> <res>   ph_hdri <id> <res>   bk <assetBaseId>
"""
import sys, os, json, uuid, urllib.request, urllib.parse
OUT = os.environ["ASSETS"]
def get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "avitor-film/1.0", **(headers or {})})
    with urllib.request.urlopen(req, timeout=120) as r: return r.read()
def save(url, path, headers=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path):
        open(path, "wb").write(get(url, headers))
    return path
kind, aid = sys.argv[1], sys.argv[2]
res = sys.argv[3] if len(sys.argv) > 3 else "2k"
if kind.startswith("ph_"):
    files = json.loads(get(f"https://api.polyhaven.com/files/{aid}"))
    if kind == "ph_hdri":
        print(save(files["hdri"][res]["hdr"]["url"], f"{OUT}/hdri/{aid}_{res}.hdr"))
    else:
        sub = "models" if kind == "ph_model" else "tex"
        b = files["blend"][res]["blend"]; base = f"{OUT}/{sub}/{aid}"
        print(save(b["url"], f"{base}/{aid}_{res}.blend"))
        for rel, f in b.get("include", {}).items(): save(f["url"], f"{base}/{rel}")
elif kind == "bk":
    key = os.environ["BLENDERKIT_API_KEY"]; H = {"Authorization": f"Bearer {key}"}
    q, prefix = aid, res  # bk <query> <base-id-prefix>
    rs = json.loads(get(f"https://www.blenderkit.com/api/v1/search/?query={urllib.parse.quote(q)}+is_free:true&page_size=40", H))["results"]
    r = next(x for x in rs if x["assetBaseId"].startswith(prefix))
    f = next(x for x in r["files"] if x["fileType"] == "blend")
    dl = json.loads(get(f["downloadUrl"] + f"?scene_uuid={uuid.uuid4()}", H))
    name = "".join(c if c.isalnum() else "_" for c in r["name"])[:40]
    print(save(dl["filePath"], f"{OUT}/bk/{name}_{prefix}.blend"), "|", r["name"], "|", r["license"])

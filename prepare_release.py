import os, sys, shutil, sqlite3, tempfile, subprocess, json
from pathlib import Path

src = Path(__file__).resolve().parent
out = Path(sys.argv[1]).resolve()
out.mkdir(exist_ok=False, parents=True)
shutil.copytree(src/'client',out/'client')
shutil.copyfile(src/'requirements-api.txt',out/'requirements.txt')
db = out/'catalog.db'
code = (src/'service.py').read_text(encoding='utf8')
code = code.replace('return sqlite3.connect(DB, timeout=10)', 'return sqlite3.connect((ROOT / "catalog.db").as_uri() + "?immutable=1&mode=ro", uri=True)')
# Store trained coefficients in indexed SQL tables. Never store individual submissions.
model = json.loads((src/"web/model.json").read_text(encoding="utf8"))
conn = sqlite3.connect(db)
with conn:
    conn.execute("CREATE TABLE model (id INTEGER PRIMARY KEY, bias REAL NOT NULL)")
    conn.execute("INSERT INTO model VALUES(0,?)",(model['bias'],))
    conn.execute("CREATE TABLE terms (token TEXT PRIMARY KEY, idf REAL, coefficient REAL)")
    conn.executemany("INSERT INTO terms VALUES(?,?,?)", ((word,*pair) for word,pair in model["terms"].items()))
bias, = conn.execute("SELECT bias FROM model WHERE id=0").fetchone()
size, coefficients = conn.execute("SELECT count(*),count(coefficient) FROM terms WHERE idf IS NOT NULL").fetchone()
if bias != model["bias"] or not size or size != coefficients or size != len(model["terms"]):
    raise ValueError("Incomplete model")
(out/"manifest.json").write_text(json.dumps({"bias": bias, "vocabulary": size, "coefficients": coefficients}), encoding="utf8")
conn.close()
code = code[:code.index("with closing(connect()) as db, db:")] + """
@app.get("/api/health")
def health():
    with closing(connect()) as db:
        rows = db.execute("SELECT count(*) FROM model").fetchone()[0]
        if not rows or not db.execute("SELECT 1 FROM terms LIMIT 1").fetchone():
            raise HTTPException(503, "Model unavailable")
    return {"status":"ok", "database":"connected"}


""" + code[code.index("class Request"):]
code = code.replace("    record()", "")
path = out/"client/index.html"
path.write_text(path.read_text(encoding="utf8").replace("SQLite stores daily totals for up to 31 days. It does not store individual requests or responses.","The server reads an indexed model database. It saves no inputs or predictions."),encoding="utf8")
code=code.replace("    value = score(data.message)", """
    from collections import Counter
    counts = Counter(re.findall("[a-z]{2,}",data.message.lower()))
    with closing(connect()) as db:
        bias = db.execute("SELECT bias FROM model WHERE id=0").fetchone()[0]
        features = []
        for token, frequency in counts.items():
            hit = db.execute("SELECT idf,coefficient FROM terms WHERE token=?", (token,)).fetchone()
            if hit:
                features.append((frequency*hit[0],hit[1]))
    norm = math.sqrt(sum(x*x for x,_ in features))
    value = 1/(1+math.exp(-bias-sum(x*w for x,w in features)/norm)) if norm else None
""")
(out/"main.py").write_text(code, encoding="utf8")
(out/".python-version").write_text("3.12")
(out/"vercel.json").write_text(json.dumps({"framework":"fastapi","functions":{"main.py":{"includeFiles":"{catalog.db,client/**}"}}}))

from pathlib import Path

p = Path("docs/index.html")
h = p.read_text(encoding="utf-8")

if 'id="learn"' in h:
    print("Learn section already present - nothing to do")
    raise SystemExit(0)

css = """
  .learn-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin-top:14px}
  .learn-card{background:rgba(255,255,255,.03);border:1px solid var(--border);border-radius:12px;padding:14px}
  .learn-card h3{margin:0 0 6px;font-size:1rem}
  .learn-card p{margin:0 0 10px;font-size:12px;color:var(--muted)}
  .btn-sm{padding:6px 12px;font-size:12px;border-radius:8px}
"""
h = h.replace("</style>", css + "</style>", 1)

js = """
function tryLearn(key) {
  document.getElementById("query-select").value = key;
  onSelectChange();
  runSelected();
}

"""
h = h.replace("function onSelectChange() {", js + "function onSelectChange() {", 1)

learn = """
  <div class="card" id="learn">
    <h2 style="margin-top:0">Five questions the graph answers - try them yourself</h2>
    <div class="learn-grid">
      <div class="learn-card">
        <h3>1. Coverage</h3>
        <p>OWASP LLM risks with controls and evidence</p>
        <button class="btn btn-primary btn-sm" onclick="tryLearn('coverage')">Try it</button>
      </div>
      <div class="learn-card">
        <h3>2. Gaps</h3>
        <p>OWASP LLM risks with no controls</p>
        <button class="btn btn-primary btn-sm" onclick="tryLearn('gaps')">Try it</button>
      </div>
      <div class="learn-card">
        <h3>3. Finding F1 trace</h3>
        <p>finding - risk - controls - obligations</p>
        <button class="btn btn-primary btn-sm" onclick="tryLearn('finding')">Try it</button>
      </div>
      <div class="learn-card">
        <h3>4. Board summary</h3>
        <p>Totals for risks, controls, evidence, obligations</p>
        <button class="btn btn-primary btn-sm" onclick="tryLearn('board')">Try it</button>
      </div>
      <div class="learn-card">
        <h3>5. Evidence-backed controls</h3>
        <p>Which controls have proof behind them</p>
        <button class="btn btn-primary btn-sm" onclick="tryLearn('evidence')">Try it</button>
      </div>
    </div>
  </div>
"""
h = h.replace('<div id="output"></div>', '<div id="output"></div>' + learn, 1)

p.write_text(h, encoding="utf-8")
print("SUCCESS: Learn section added to docs/index.html")
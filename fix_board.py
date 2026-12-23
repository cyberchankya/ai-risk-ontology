from pathlib import Path
import re

html_path = Path("docs/index.html")
html = html_path.read_text(encoding="utf-8")

if "runBoardFixed" in html:
    print("Already fixed - runBoardFixed present")
else:
    m = re.search(r'async function run\(kind\)\s*\{', html)
    if not m:
        print("ERROR: async function run(kind) not found")
        raise SystemExit(1)

    inject = "\n  if (kind === 'board') { return runBoardFixed(); }"
    html = html[:m.end()] + inject + html[m.end():]

    m2 = re.search(r'function renderBoard\(rows\)\s*\{', html)
    if not m2:
        print("ERROR: renderBoard function not found")
        raise SystemExit(1)

    run_board_fixed = '''async function runBoardFixed() {
  const status = document.getElementById("status");
  const out = document.getElementById("output");
  status.textContent = "Running board queries (4 independent counts)...";
  out.innerHTML = "";
  try {
    const s = await loadStore();
    engine = engine || new Comunica.QueryEngine();

    async function countOf(iri) {
      const q = "PREFIX aro: <https://cyberchankya.github.io/ai-risk-ontology#> SELECT (COUNT(DISTINCT ?x) AS ?n) WHERE { ?x a " + iri + " }";
      const bs = await engine.queryBindings(q, { sources: [s] });
      const rows = [];
      await new Promise((res, rej) => { bs.on("data", b => rows.push(b)); bs.on("end", res); bs.on("error", rej); });
      if (!rows.length) return 0;
      const t = rows[0].get("n");
      return t ? parseInt(t.value) || 0 : 0;
    }

    const totalRisks = await countOf("aro:Risk");
    const totalControls = await countOf("aro:Control");
    const totalEvidence = await countOf("aro:Evidence");
    const totalObligations = await countOf("aro:Obligation");

    out.innerHTML = '<div class="card"><h3 style="margin:0 0 4px">Board summary</h3>' +
      '<p class="muted">Generated from the graph, not hand-written.</p>' +
      '<div class="board">' +
        '<div class="stat"><b>' + totalRisks + '</b><span>Risks modelled</span></div>' +
        '<div class="stat"><b>' + totalControls + '</b><span>Controls</span></div>' +
        '<div class="stat"><b>' + totalEvidence + '</b><span>Evidence records</span></div>' +
        '<div class="stat"><b>' + totalObligations + '</b><span>Obligations mapped</span></div>' +
      '</div>' +
      '<p class="muted">See <a href="https://github.com/cyberchankya/ai-risk-ontology">the repo</a> for the named gaps and the SPARQL queries behind this.</p>' +
      '</div>';
    status.textContent = "Done - 4 queries executed.";
  } catch (e) {
    out.innerHTML = '<div class="error">' + e.message + "</div>";
    status.textContent = "";
  }
}

'''
    html = html[:m2.start()] + run_board_fixed + html[m2.start():]
    html_path.write_text(html, encoding="utf-8")
    print("SUCCESS: runBoardFixed injected into docs/index.html")

sparql_path = Path("queries/board_report.sparql")
if sparql_path.exists():
    old = sparql_path.read_text(encoding="utf-8")
    if "UNION" in old:
        new = """# NOTE: The original UNION+COUNT query returns 0 in Comunica.
# For the live playground, the JS runs 4 separate queries - see runBoardFixed in docs/index.html.

PREFIX aro: <https://cyberchankya.github.io/ai-risk-ontology#>

SELECT ?totalRisks ?totalControls ?totalEvidence ?totalObligations
WHERE {
  { SELECT (COUNT(DISTINCT ?r) AS ?totalRisks) WHERE { ?r a aro:Risk } }
  { SELECT (COUNT(DISTINCT ?c) AS ?totalControls) WHERE { ?c a aro:Control } }
  { SELECT (COUNT(DISTINCT ?e) AS ?totalEvidence) WHERE { ?e a aro:Evidence } }
  { SELECT (COUNT(DISTINCT ?o) AS ?totalObligations) WHERE { ?o a aro:Obligation } }
}
"""
        sparql_path.write_text(new, encoding="utf-8")
        print("SUCCESS: queries/board_report.sparql updated")
    else:
        print("board_report.sparql: no UNION found, skipping")

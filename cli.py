import argparse
from pathlib import Path
from rdflib import Graph

ROOT = Path(__file__).parent

def load_graph():
    g = Graph()
    for p in sorted((ROOT / "ontology").rglob("*.ttl")):
        g.parse(p, format="turtle")
    return g

def run_query(name):
    g = load_graph()
    q = (ROOT / "queries" / name).read_text()
    return g, list(g.query(q))

def short(uri):
    return str(uri).rstrip("/").split("/")[-1].split("#")[-1]

def cmd_coverage(_):
    g, rows = run_query("coverage_by_framework.sparql")
    print(f"Triples loaded: {len(g)}")
    print()
    print("| Risk | Label | Controls | Evidence |")
    print("|---|---|---|---|")
    covered = 0
    for risk, label, controls, ev in rows:
        controls = int(controls); ev = int(ev)
        print(f"| {short(risk)} | {label} | {controls} | {ev} |")
        if controls > 0:
            covered += 1
    print()
    print(f"Covered: {covered}/{len(rows)}")

def cmd_gaps(_):
    g, rows = run_query("gap_analysis.sparql")
    print(f"Triples loaded: {len(g)}")
    print()
    print(f"GAPs ({len(rows)}):")
    for risk, label, controls, ev in rows:
        print(f"  - {short(risk)}: {label}")

def cmd_finding(args):
    g, rows = run_query("finding_to_controls.sparql")
    print(f"Triples loaded: {len(g)}")
    print()
    matched = False
    for finding, risk, riskLabel, control, controlLabel, obligation, obligationLabel in rows:
        if args.id.lower() not in short(finding).lower():
            continue
        matched = True
        print(f"Finding:      {short(finding)}")
        print(f"  Risk:       {short(risk)} ({riskLabel})")
        if control:
            print(f"  Control:    {short(control)} ({controlLabel})")
        if obligation:
            print(f"  Obligation: {short(obligation)} ({obligationLabel})")
        print()
    if not matched:
        print("No matching finding. Try --id F1")

def cmd_board(_):
    g, rows = run_query("board_report.sparql")
    print(f"Triples loaded: {len(g)}")
    print()
    for row in rows:
        print(f"Total Risks:       {row[0]}")
        print(f"Total Controls:    {row[1]}")
        print(f"Total Evidence:    {row[2]}")
        print(f"Total Obligations: {row[3]}")

def main():
    p = argparse.ArgumentParser(prog="aro")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("coverage").set_defaults(func=cmd_coverage)
    sub.add_parser("gaps").set_defaults(func=cmd_gaps)
    sub.add_parser("board").set_defaults(func=cmd_board)
    f = sub.add_parser("finding")
    f.add_argument("--id", required=True)
    f.set_defaults(func=cmd_finding)
    args = p.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()

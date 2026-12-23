from rdflib import Graph

def load_graph():
    g = Graph()
    for path in ["ontology/core.ttl"]:
        g.parse(path, format="turtle")
    return g

COVERAGE_QUERY = """
SELECT ?risk ?label (COUNT(DISTINCT ?control) AS ?controls)
WHERE {
  ?risk a <https://cyberchankya.github.io/ai-risk-ontology#Risk> .
  OPTIONAL { ?risk <http://www.w3.org/2000/01/rdf-schema#label> ?label }
  OPTIONAL { ?control <https://cyberchankya.github.io/ai-risk-ontology#mitigates> ?risk }
}
GROUP BY ?risk ?label
ORDER BY DESC(?controls)
"""

if __name__ == "__main__":
    g = load_graph()
    print(f"Triples: {len(g)}")
    for row in g.query(COVERAGE_QUERY):
        print(f"{row[0]} | {row[1]} | controls={row[2]}")

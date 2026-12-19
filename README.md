# Agentic Mesh Graph Database

These examples load small document graphs into Neo4j and retrieve related
document text by following up to two outgoing `REFERENCES` relationships.
Each result shows the document titles along the path and the text of the
destination document.

## Setup

Start a Neo4j instance, for example in Neo4j Desktop. From this directory,
install the Python driver into your active virtual environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install 'neo4j>=5.8,<7'
```

## Run the examples

In zsh, enter your Neo4j password at the prompt and run either or both examples.

```zsh
read -rs 'NEO4J_PASSWORD?Neo4j password: '
printf '\n'
NEO4J_PASSWORD="$NEO4J_PASSWORD" python rag_graph_neo4j.py
NEO4J_PASSWORD="$NEO4J_PASSWORD" python rag_graph_healthcare.py
unset NEO4J_PASSWORD
```

Both scripts default to `NEO4J_URI=neo4j://127.0.0.1:7687`,
`NEO4J_USERNAME=neo4j`, and `NEO4J_DATABASE=neo4j`. Set those environment
variables if your instance uses different settings. The database account
needs permission to create the uniqueness constraint and write graph data.

## Example datasets

- [Software operations](rag_graph_neo4j.py) uses three documents embedded
  in Python. Starting at **Onboarding checklist**, it retrieves **Deployment
  guide** at one hop and **Rollback runbook** at two hops.
- [Healthcare](rag_graph_healthcare.py) reads three fictional documents from
  [sample_documents](sample_documents). Each JSON file contains a stable
  `id`, a `title`, the document `text`, and a list of referenced document IDs.
  Starting at **Discharge planning**, it retrieves **Medication
  reconciliation** at one hop and **Primary care follow-up** at two hops.

## Rerunning the examples

Both scripts use the same seeding code. It creates a uniqueness constraint
on `DemoDocument.id` if needed, then merges documents and relationships in a
single transaction. Rerunning either script with the same input keeps the
same nodes and relationships. Editing a document's title or text updates
the node with that ID. Seeding is additive, so removing a document or
reference from the input leaves its existing graph data in place.

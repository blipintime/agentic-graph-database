# Agentic Mesh Graph Database

These examples load fictional data into Neo4j. The software operations and
healthcare examples follow up to two outgoing `REFERENCES` relationships and
show the document titles along each path and the destination document text.
The finance example traverses an accounts receivable graph to build an
invoice aging report.

## Setup

Start a Neo4j instance, for example in Neo4j Desktop. From this directory,
install the Python driver into your active virtual environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install 'neo4j>=5.8,<7'
```

## Run the examples

In zsh, enter your Neo4j password at the prompt and run any of the examples.

```zsh
read -rs 'NEO4J_PASSWORD?Neo4j password: '
printf '\n'
NEO4J_PASSWORD="$NEO4J_PASSWORD" python rag_graph_neo4j.py
NEO4J_PASSWORD="$NEO4J_PASSWORD" python rag_graph_healthcare.py
NEO4J_PASSWORD="$NEO4J_PASSWORD" python rag_graph_finance.py
unset NEO4J_PASSWORD
```

The scripts default to `NEO4J_URI=neo4j://127.0.0.1:7687`,
`NEO4J_USERNAME=neo4j`, and `NEO4J_DATABASE=neo4j`. Set those environment
variables if your instance uses different settings. The database account
needs permission to create the uniqueness constraint and write graph data.

## Example datasets

- [Software operations](rag_graph_neo4j.py) uses three documents embedded
  in Python. Starting at **Onboarding checklist**, it retrieves **Deployment
  guide** at one hop and **Rollback runbook** at two hops.
- [Healthcare](rag_graph_healthcare.py) reads three fictional documents from
  [sample_documents/health](sample_documents/health). Each JSON file contains a stable
  `id`, a `title`, the document `text`, and a list of referenced document IDs.
  Starting at **Discharge planning**, it retrieves **Medication
  reconciliation** at one hop and **Primary care follow-up** at two hops.

### Finance

[rag_graph_finance.py](rag_graph_finance.py) reads five fictional customer
accounts and nine invoices from [receivables.json](sample_documents/finance/receivables.json).
The report uses the fixture's **December 19, 2026** snapshot date, so the
current and overdue results are reproducible. An invoice with a remaining
balance becomes overdue after its due date.

| Customer | Invoices | Related records |
| --- | --- | --- |
| Alder Office Supply | One overdue, one current | Subsidiary of Alder Group |
| Alder Distribution | One overdue | Subsidiary of Alder Group. A $500 payment leaves $1,300 open. |
| Brookside Catering | One overdue | Promise to pay on December 28, 2026 |
| Cedar Printworks | Four current | |
| Dunlin Fixtures | One overdue | Dispute over a mismatch between billed and delivered quantities |

Customers `OWE` invoices and can be a `SUBSIDIARY_OF` a parent company.
Invoices can link to a promise-to-pay document through `HAS_PROMISE` or to
a dispute document through `HAS_DISPUTE`. A payment is linked to its
invoice through `APPLIED_TO`, which lets the report show that a partial
payment reduces the balance while the remaining amount stays overdue.

## Rerunning the examples

The document examples create a uniqueness constraint on `DemoDocument.id`,
and the finance example creates one on `FinanceRecord.id`. Each script
merges its nodes and relationships in a single transaction. Rerunning with
the same input keeps the same nodes and relationships. Editing data updates
the node with the same ID. Seeding is additive, so removing data from the
input leaves its existing graph records in place.

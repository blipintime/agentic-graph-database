"""Load fictional healthcare documents from disk and follow their references."""

import json
from pathlib import Path

from rag_graph_neo4j import run_example

SAMPLE_DIRECTORY = Path(__file__).resolve().parent / "sample_documents" / "health"


def load_sample_documents(directory):
    documents = []
    references = []
    for path in sorted(directory.glob("*.json")):
        document = json.loads(path.read_text(encoding="utf-8"))
        references.extend(
            {"source": document["id"], "target": target}
            for target in document.pop("references")
        )
        documents.append(document)
    return documents, references


def main():
    documents, references = load_sample_documents(SAMPLE_DIRECTORY)
    run_example(documents, references, start_id="healthcare-discharge")


if __name__ == "__main__":
    main()

"""Load fictional accounts receivable data and print an invoice aging report."""

import json
from pathlib import Path

from rag_graph_neo4j import connect

SAMPLE_FILE = Path(__file__).resolve().parent / "sample_documents" / "finance" / "receivables.json"

CREATE_RECORD_CONSTRAINT = """
CREATE CONSTRAINT finance_record_id IF NOT EXISTS
FOR (record:FinanceRecord) REQUIRE record.id IS UNIQUE
"""

SEED_RECEIVABLES = """
UNWIND $customers AS customer
WITH customer ORDER BY customer.id
MERGE (account:FinanceRecord:Customer {id: customer.id})
SET account.name = customer.name
FOREACH (parent IN CASE WHEN customer.parent IS NULL THEN [] ELSE [customer.parent] END |
    MERGE (company:FinanceRecord:ParentCompany {id: parent.id})
    SET company.name = parent.name
    MERGE (account)-[:SUBSIDIARY_OF]->(company)
)
WITH account, customer
UNWIND customer.invoices AS invoice
MERGE (bill:FinanceRecord:Invoice {id: invoice.id})
SET bill.due_on = date(invoice.due_on), bill.amount_cents = invoice.amount_cents
MERGE (account)-[:OWES]->(bill)
FOREACH (promise IN CASE WHEN invoice.promise IS NULL THEN [] ELSE [invoice.promise] END |
    MERGE (document:FinanceRecord:PromiseToPay {id: promise.id})
    SET document.pay_on = date(promise.pay_on), document.text = promise.text
    MERGE (bill)-[:HAS_PROMISE]->(document)
)
FOREACH (dispute IN CASE WHEN invoice.dispute IS NULL THEN [] ELSE [invoice.dispute] END |
    MERGE (document:FinanceRecord:Dispute {id: dispute.id})
    SET document.text = dispute.text
    MERGE (bill)-[:HAS_DISPUTE]->(document)
)
FOREACH (payment IN CASE WHEN invoice.payment IS NULL THEN [] ELSE [invoice.payment] END |
    MERGE (receipt:FinanceRecord:Payment {id: payment.id})
    SET receipt.posted_on = date(payment.posted_on), receipt.amount_cents = payment.amount_cents
    MERGE (receipt)-[:APPLIED_TO]->(bill)
)
"""

FIND_RECEIVABLES = """
MATCH (account:FinanceRecord:Customer)-[:OWES]->(bill:FinanceRecord:Invoice)
WHERE account.id IN $customer_ids
OPTIONAL MATCH (account)-[:SUBSIDIARY_OF]->(parent:FinanceRecord:ParentCompany)
WITH account, bill, parent, date($as_of) AS as_of
WITH account, bill, parent, as_of,
     [(bill)<-[:APPLIED_TO]-(payment:FinanceRecord:Payment)
      WHERE payment.posted_on <= as_of | payment.amount_cents] AS payments
WITH account, bill, parent, as_of,
     reduce(paid = 0, amount IN payments | paid + amount) AS paid_cents
RETURN account.name AS customer, parent.name AS parent, bill.id AS invoice,
       bill.due_on AS due_on, bill.amount_cents AS amount_cents, paid_cents,
       bill.amount_cents - paid_cents AS balance_cents,
       CASE
           WHEN paid_cents >= bill.amount_cents THEN 'paid'
           WHEN bill.due_on < as_of THEN 'overdue'
           ELSE 'current'
       END AS status,
       [(bill)-[:HAS_PROMISE]->(promise:FinanceRecord:PromiseToPay) |
        promise {.pay_on, .text}] AS promises,
       [(bill)-[:HAS_DISPUTE]->(dispute:FinanceRecord:Dispute) | dispute.text] AS disputes
ORDER BY account.id, bill.id
"""


def seed_receivables(transaction, customers):
    transaction.run(SEED_RECEIVABLES, customers=customers).consume()


def dollars(cents):
    sign = "-" if cents < 0 else ""
    whole, fraction = divmod(abs(cents), 100)
    return f"{sign}${whole:,}.{fraction:02d}"


def print_report(records, as_of):
    print(f"Accounts receivable as of {as_of} (USD)")
    for record in records:
        customer = record["customer"]
        if record["parent"]:
            customer += f" ({record['parent']})"
        print()
        print(f"{customer} | {record['invoice']} | {record['status']} | due {record['due_on']}")
        print(
            f"  Invoiced {dollars(record['amount_cents'])}, "
            f"paid {dollars(record['paid_cents'])}, "
            f"open balance {dollars(record['balance_cents'])}"
        )
        for promise in record["promises"]:
            print(f"  Promise to pay on {promise['pay_on']}: {promise['text']}")
        for dispute in record["disputes"]:
            print(f"  Dispute: {dispute}")


def main():
    sample = json.loads(SAMPLE_FILE.read_text(encoding="utf-8"))
    customers = sample["customers"]
    as_of = sample["as_of"]
    driver, database = connect()
    with driver:
        with driver.session(database=database) as session:
            session.run(CREATE_RECORD_CONSTRAINT).consume()
            session.execute_write(seed_receivables, customers)

        records, _, _ = driver.execute_query(
            FIND_RECEIVABLES,
            customer_ids=[customer["id"] for customer in customers],
            as_of=as_of,
            database_=database,
            routing_="r",
        )
        print_report(records, as_of)


if __name__ == "__main__":
    main()

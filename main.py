from cleaning_agent import CleaningAgent
from extraction_agent import ExtractionAgent
from indexing_agent import IndexingAgent
from sample_reports import reports, gold_labels


def evaluate_against_gold():
    cleaner = CleaningAgent()
    extractor = ExtractionAgent()

    print("\n=== GOLD SET EVALUATION ===\n")

    for rid, raw in reports.items():
        gold = gold_labels.get(rid, {})
        clean_result = cleaner.clean(raw)
        case = extractor.extract(rid, raw, clean_result.tokens)

        print(f"--- {rid} ---")
        print("Text:", raw)
        print("Pred:", case.entities)
        print("Gold:", gold)
        print()

def run_demo():
    cleaner = CleaningAgent()
    extractor = ExtractionAgent()
    indexer = IndexingAgent()

    print("=== Indexing Reports ===\n")

    for rid, raw in reports.items():
        print(f"--- Report {rid} ---")
        print("Raw:", raw)

        clean_result = cleaner.clean(raw)
        print("Cleaned Text:", clean_result.cleaned_text)
        print("Tokens:", clean_result.tokens)
        print("Dropped tokens:", clean_result.dropped_tokens)
        print()

        case = extractor.extract(rid, raw, clean_result.tokens)
        indexer.add_case(case)

        print("\nExtracted Summary")
        print("-" * 17)
        print(case.summary)

        print("\nEntities")
        print("-" * 8)
        print(f"Perpetrators : {', '.join(case.entities['perpetrators']) or 'None'}")
        print(f"Locations    : {', '.join(case.entities['locations']) or 'None'}")
        print(f"Violations   : {', '.join(case.entities['violations']) or 'None'}")

        print("\nTags")
        print("-" * 4)
        print(", ".join(case.tags) or "None")
        print("\n" + "=" * 40 + "\n")

    print("=== SEARCH DEMO ===")
    while True:
        q = input("Search keyword (or 'exit'): ").strip()
        if q == "exit":
            break
        results = indexer.search(q)
        if not results:
            print("No results.")
        else:
            for c in results:
                print(f"- {c.report_id}: {c.summary}")

if __name__ == "__main__":
    #run_demo()
    evaluate_against_gold()
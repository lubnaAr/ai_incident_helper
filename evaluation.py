# evaluation.py

from cleaning_agent import CleaningAgent
from extraction_agent import ExtractionAgent
from sample_reports import reports

from typing import Dict, List, Set


def _normalize_label(label: str) -> Set[str]:
    """
    Turn a label like 'left item unattended' into a set of words:
    {'left', 'item', 'unattended'}
    """
    return {
        w.strip().lower()
        for w in label.split()
        if w.strip()
    }

def _lists_overlap(pred: List[str], gold: List[str]) -> bool:
    """
    True if there is any word-level overlap between any predicted
    label and any gold label.
    """
    pred_words: Set[str] = set()
    gold_words: Set[str] = set()

    for p in pred:
        pred_words |= _normalize_label(p)
    for g in gold:
        gold_words |= _normalize_label(g)

    return bool(pred_words & gold_words)

# --------------------------------------------------
# 1. Gold labels for each report
#    (adjust if you change sample_reports.py text)
# --------------------------------------------------

GOLD_LABELS: Dict[str, Dict[str, List[str]]] = {
    "r1": {
        # Patron reports that John’s cup was left on the desk near the East entrance.
        "perpetrators": ["John"],
        "locations": ["desk", "East entrance"],
        "violations": ["Lost or misplaced item"],
    },
    "r2": {
        # Unknown person, whose name I don't know, shouted near the lobby.
        "perpetrators": ["Unknown person"],
        "locations": ["lobby"],
        "violations": ["Verbal disturbance"],
    },
    "r3": {
        # O’Connell returned the missing backpack without incident.
        "perpetrators": ["O'Connell"],
        "locations": [],  # not clearly specified
        "violations": ["Returned missing property"],
    },
    "r4": {
        # Riley’s mom called to ask about a previous report.
        "perpetrators": ["Riley's mom"],
        "locations": [],  # not clearly specified
        "violations": ["Follow-up inquiry"],
    },
    # You can add more test cases here later (r5, r6, ...)
}


# --------------------------------------------------
# 2. Helper: compare predicted vs gold lists
# --------------------------------------------------

def compare_lists(pred: List[str], gold: List[str]) -> str:
    """
    Compare predicted vs gold labels using fuzzy word overlap.

    Returns one of: 'exact', 'partial', 'miss'
    """

    # Normalize full strings (for exact match)
    pred_clean = [p.strip().lower() for p in pred if p.strip()]
    gold_clean = [g.strip().lower() for g in gold if g.strip()]

    # Both empty → treat as exact
    if not pred_clean and not gold_clean:
        return "exact"

    # Exact set match → exact
    if set(pred_clean) == set(gold_clean):
        return "exact"

    # Fuzzy word-level overlap → partial
    if _lists_overlap(pred_clean, gold_clean):
        return "partial"

    # No overlap → miss
    return "miss"


# --------------------------------------------------
# 3. Main evaluation logic
# --------------------------------------------------

def evaluate_against_gold():
    cleaner = CleaningAgent()
    extractor = ExtractionAgent()

    # stats[field] = {"exact": X, "partial": Y, "miss": Z, "total": N}
    fields = ["perpetrators", "locations", "violations"]
    stats: Dict[str, Dict[str, int]] = {
        f: {"exact": 0, "partial": 0, "miss": 0, "total": 0} for f in fields
    }

    print("=== EVALUATION AGAINST GOLD REPORTS ===\n")

    for rid, raw_text in reports.items():
        if rid not in GOLD_LABELS:
            continue  # skip if we have no gold for this id

        gold = GOLD_LABELS[rid]

        clean_result = cleaner.clean(raw_text)
        case = extractor.extract(rid, raw_text, clean_result.tokens)

        print(f"--- {rid} ---")
        print(f"Text: {raw_text}")
        print(f"Pred: {case.entities}")
        print(f"Gold: {gold}")
        print()

        for field in fields:
            stats[field]["total"] += 1

            pred_list = case.entities.get(field, [])
            gold_list = gold.get(field, [])

            result = compare_lists(pred_list, gold_list)
            stats[field][result] += 1

    print("=== SUMMARY ===")
    for field in fields:
        total = stats[field]["total"]
        exact = stats[field]["exact"]
        partial = stats[field]["partial"]
        miss = stats[field]["miss"]

        # Avoid division by zero if no tests
        if total == 0:
            print(f"{field.capitalize()}: no test cases.")
            continue

        print(
            f"{field.capitalize()}: "
            f"{exact}/{total} exact, "
            f"{partial}/{total} partial, "
            f"{miss}/{total} miss"
        )


if __name__ == "__main__":
    evaluate_against_gold()
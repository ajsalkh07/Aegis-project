
from pathlib import Path
import json

OUTPUT_DIR = Path("outputs")

# Higher score means a more reliable source.
TRUST_SCORES = {
    "official_manual": 100,
    "engineering_change_notice": 95,
    "official_reference": 85,
    "uncontrolled_scanned_copy": 55,
    "superseded_manual": 45,
    "field_note": 25,
    "low_trust": 20,
    "unknown": 10
}


def load_facts():

    input_file = OUTPUT_DIR / "extracted_facts.json"

    with open(input_file, "r", encoding="utf-8") as file:
        return json.load(file)


def get_trust_score(fact):

    trust_level = fact.get("trust_level", "unknown")

    return TRUST_SCORES.get(trust_level, 10)


def get_revision_score(fact, requested_revision):

    if not requested_revision:
        return 0, "revision_not_specified"

    from revision_resolver import is_revision_applicable

    scope = fact.get("revision_scope", "unspecified")

    result = is_revision_applicable(
        scope,
        requested_revision
    )

    if result is True:
        return 30, "applicable"

    elif result is False:
        return -100, "not_applicable"

    return -5, "applicability_unknown"


def rank_evidence(facts, requested_revision=None):

    ranked_facts = []

    for fact in facts:

        trust_score = get_trust_score(fact)

        revision_score, revision_status = get_revision_score(
            fact,
            requested_revision
        )

        total_score = trust_score + revision_score

        ranked_fact = fact.copy()

        ranked_fact["trust_score"] = trust_score
        ranked_fact["revision_score"] = revision_score
        ranked_fact["total_score"] = total_score
        ranked_fact["revision_status"] = revision_status

        ranked_facts.append(ranked_fact)

    ranked_facts.sort(
        key=lambda item: item["total_score"],
        reverse=True
    )

    return ranked_facts


def build_ranking_report():

    facts = load_facts()

    revisions = ["3.1", "3.2"]

    results = {}

    for revision in revisions:

        ranked = rank_evidence(
            facts,
            requested_revision=revision
        )

        results[revision] = ranked

        print(f"\nEvidence ranking for revision {revision}")
        print("-" * 50)

        for fact in ranked:

            print(
                f"{fact['entity']} | "
                f"{fact['value']} {fact['unit']} | "
                f"Trust: {fact['trust_score']} | "
                f"Revision: {fact['revision_status']} | "
                f"Total: {fact['total_score']}"
            )

    output_file = OUTPUT_DIR / "ranked_evidence.json"

    with open(output_file, "w", encoding="utf-8") as file:

        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nEvidence ranking completed!")
    print("Saved to:", output_file)


if __name__ == "__main__":
    build_ranking_report()

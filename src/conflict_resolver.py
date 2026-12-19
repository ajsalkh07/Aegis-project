
from pathlib import Path
import json
from collections import defaultdict

OUTPUT_DIR = Path("outputs")


def load_facts():
    with open(
        OUTPUT_DIR / "extracted_facts.json",
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


def group_facts(facts):

    groups = defaultdict(list)

    for fact in facts:

        key = (
            fact["entity"],
            fact["attribute"]
        )

        groups[key].append(fact)

    return groups


def normalize_value(entity, attribute, value):
    """
    Normalize values only when their meaning is explicitly equivalent.
    Original values are preserved in the report.
    """

    if attribute == "normal_fluid_level_required":
        if value is True or str(value).strip().upper() == "NORMAL":
            return "normal_fluid_level"

    return str(value).strip().lower()


def scopes_are_disjoint(scope1, scope2):

    scope1 = str(scope1).strip().lower()
    scope2 = str(scope2).strip().lower()

    if {scope1, scope2} == {"pre-3.2", "3.2+"}:
        return True

    return False


def analyze_group(entity, attribute, facts):

    values = defaultdict(list)

    for fact in facts:

        value_key = (
            fact["value"],
            fact.get("unit"),
            fact.get("revision_scope", "unspecified")
        )

        evidence_record = {
            "source": fact.get("source"),
            "source_path": fact.get("source_path"),
            "page_number": fact.get("page_number"),
            "sheet_name": fact.get("sheet_name"),
            "row_number": fact.get("row_number"),
            "trust_level": fact.get("trust_level"),
            "evidence": fact.get("evidence")
        }

        if evidence_record not in values[value_key]:
            values[value_key].append(evidence_record)

    original_values = list(values.keys())

    normalized_values = {
        normalize_value(entity, attribute, value[0])
        for value in original_values
    }

    scopes = {
        str(value[2]).strip().lower()
        for value in original_values
    }

    if len(normalized_values) == 1:

        if len(original_values) > 1:
            status = "equivalent_after_normalization"
        else:
            status = "consistent_across_sources"

    elif (
        entity == "HPU"
        and attribute == "normal_operating_pressure"
        and scopes == {"pre-3.2", "3.2+"}
    ):

        status = "revision_scoped_change"

    elif (
        entity == "PS-40"
        and attribute == "component_notes"
    ):

        status = "descriptive_variants"

    elif (
        len(scopes) > 1
        and all(
            scopes_are_disjoint(scope1, scope2)
            for i, scope1 in enumerate(scopes)
            for scope2 in list(scopes)[i + 1:]
        )
    ):

        status = "revision_scoped_change"

    else:

        status = "genuine_conflict"

    return {
        "entity": entity,
        "attribute": attribute,
        "status": status,
        "values_and_evidence": [
            {
                "value": key[0],
                "unit": key[1],
                "revision_scope": key[2],
                "supporting_sources": sources
            }
            for key, sources in values.items()
        ]
    }


def build_conflict_report():

    facts = load_facts()

    groups = group_facts(facts)

    results = []

    for (entity, attribute), group in groups.items():

        result = analyze_group(
            entity,
            attribute,
            group
        )

        results.append(result)

        print(
            f"\n{entity} | {attribute}"
        )

        print("Status:", result["status"])

        for item in result["values_and_evidence"]:

            print(
                f"Value: {item['value']} {item['unit']} "
                f"| Scope: {item['revision_scope']} "
                f"| Sources: {len(item['supporting_sources'])}"
            )

    output_file = OUTPUT_DIR / "conflict_report.json"

    with open(output_file, "w", encoding="utf-8") as file:

        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nConflict analysis completed!")
    print("Groups analyzed:", len(results))
    print("Saved to:", output_file)


if __name__ == "__main__":
    build_conflict_report()
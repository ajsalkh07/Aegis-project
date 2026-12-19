
from pathlib import Path
import json
import re

OUTPUT_DIR = Path("outputs")

# Revision 3.3 is planned, not released.
# The released configuration must not be extended to it.
KNOWN_PLANNED_REVISIONS = {"3.3"}


def load_facts():
    input_file = OUTPUT_DIR / "extracted_facts.json"

    with open(input_file, "r", encoding="utf-8") as file:
        return json.load(file)


def parse_revision(revision):
    """
    Convert revision strings into comparable numbers.
    Example: 3.2.1 -> (3, 2, 1)
    """

    match = re.search(r"\d+(?:\.\d+)*", str(revision))

    if not match:
        return None

    return tuple(
        int(part) for part in match.group().split(".")
    )


def is_revision_applicable(fact_scope, requested_revision):
    """
    Check whether a fact applies to a requested revision.
    """

    if not requested_revision:
        return None

    scope = str(fact_scope).lower().strip()
    requested = parse_revision(requested_revision)

    if requested is None:
        return None

    if scope == "3.2+":
        return requested >= (3, 2)

    if scope == "pre-3.2":
        return requested < (3, 2)

    if scope in ("all applicable revisions", "applicable firmware"):
        return True

    if scope == "unspecified":
        return None

    return None


def get_revision_release_status(facts, requested_revision):
    """
    Find the release status from revision history facts.
    """

    requested = parse_revision(requested_revision)

    if requested is None:
        return "unknown"

    for fact in facts:

        if fact.get("attribute") != "revision_release_status":
            continue

        fact_revision = parse_revision(fact.get("entity", ""))

        if fact_revision == requested:
            return str(fact.get("value", "unknown")).strip().lower()

    # Dataset-specific fallback, in case the status fact
    # was not extracted successfully.
    if str(requested_revision) in KNOWN_PLANNED_REVISIONS:
        return "planned"

    return "unknown"


def is_component_status_applicable(fact, requested_revision):
    """
    Apply known component activation timing.

    PS-04A becomes applicable from software revision 3.2.
    """

    entity = str(fact.get("entity", "")).upper()
    attribute = fact.get("attribute")

    requested = parse_revision(requested_revision)

    if requested is None:
        return None

    if (
        entity == "PS-04A"
        and attribute == "component_status"
    ):
        return requested >= (3, 2)

    return True


def get_provenance(fact):
    """
    Preserve the original source information for every fact.
    """

    provenance_fields = [
        "source",
        "source_path",
        "page_number",
        "slide_number",
        "sheet_name",
        "row_number",
        "evidence",
        "trust_level"
    ]

    return {
        field: fact.get(field)
        for field in provenance_fields
        if fact.get(field) is not None
    }


def deduplicate_facts(facts):
    """
    Merge duplicate facts while preserving all source provenance.
    """

    unique_facts = {}

    for fact in facts:

        key = (
            str(fact.get("entity", "")).strip().lower(),
            str(fact.get("attribute", "")).strip().lower(),
            str(fact.get("value", "")).strip().lower(),
            str(fact.get("unit", "")).strip().lower(),
            str(fact.get("revision_scope", "")).strip().lower()
        )

        provenance = get_provenance(fact)

        if key not in unique_facts:

            new_fact = fact.copy()
            new_fact["provenance"] = [provenance]

            unique_facts[key] = new_fact

        else:

            existing = unique_facts[key]

            if provenance not in existing["provenance"]:
                existing["provenance"].append(provenance)

    return list(unique_facts.values())


def resolve_facts_for_revision(facts, requested_revision):

    release_status = get_revision_release_status(
        facts,
        requested_revision
    )

    # Do not apply operational facts to an unreleased revision.
    if release_status in ("planned", "not released", "unreleased"):
        print(
            f"\nRevision {requested_revision} is planned "
            "and has no released operational configuration."
        )
        return []

    applicable_facts = []

    for fact in facts:

        # Release-status facts are metadata, not operational facts.
        if fact.get("attribute") == "revision_release_status":
            continue

        result = is_revision_applicable(
            fact.get("revision_scope", "unspecified"),
            requested_revision
        )

        if result is not True:
            continue

        component_result = is_component_status_applicable(
            fact,
            requested_revision
        )

        if component_result is not True:
            continue

        resolved_fact = fact.copy()

        resolved_fact["requested_revision"] = requested_revision
        resolved_fact["applicable"] = True

        applicable_facts.append(resolved_fact)

    return deduplicate_facts(applicable_facts)


def build_revision_database():

    facts = load_facts()

    revisions_to_test = [
        "3.0",
        "3.1",
        "3.2",
        "3.2.1",
        "3.3"
    ]

    results = {}

    for revision in revisions_to_test:

        release_status = get_revision_release_status(
            facts,
            revision
        )

        print(f"\nSoftware revision {revision}")
        print("-" * 35)
        print("Release status:", release_status)

        applicable = resolve_facts_for_revision(
            facts,
            revision
        )

        results[revision] = applicable

        for fact in applicable:

            print(
                f"{fact['entity']} | "
                f"{fact['attribute']} | "
                f"{fact['value']} {fact.get('unit', '')}"
            )

        print("Applicable unique facts:", len(applicable))

    output_file = OUTPUT_DIR / "revision_scoped_facts.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nRevision resolution completed!")
    print("Saved to:", output_file)


if __name__ == "__main__":
    build_revision_database()

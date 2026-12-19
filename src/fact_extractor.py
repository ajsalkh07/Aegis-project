
from entity_resolver import resolve_entity
from pathlib import Path
import json
import re

OUTPUT_DIR = Path("outputs")


def load_knowledge_base():
    input_file = OUTPUT_DIR / "knowledge_base.json"

    with open(input_file, "r", encoding="utf-8") as file:
        return json.load(file)


def collect_text(value):
    if isinstance(value, str):
        return value

    if isinstance(value, list):
        return "\n".join(collect_text(item) for item in value)

    if isinstance(value, dict):
        return "\n".join(
            collect_text(item) for item in value.values()
        )

    return ""


def get_records(document):
    """
    Collect normal extracted records and OCR records.
    """

    content = document.get("content", {})
    records = []

    if isinstance(content, dict):

        records.extend(content.get("records", []))
        records.extend(content.get("ocr_pages", []))

    elif isinstance(content, list):
        records.extend(content)

    return records


def create_fact(
    entity,
    attribute,
    value,
    unit,
    revision,
    document,
    evidence,
    page_number=None,
    slide_number=None,
    sheet_name=None,
    row_number=None
):

    return {
        "entity": entity,
        "attribute": attribute,
        "value": value,
        "unit": unit,
        "revision_scope": revision,
        "source": document["filename"],
        "source_path": document["source_path"],
        "page_number": page_number,
        "slide_number": slide_number,
        "sheet_name": sheet_name,
        "row_number": row_number,
        "trust_level": document["trust_level"],
        "evidence": evidence
    }


def get_evidence(text, start, end):
    """Return the complete sentence containing the matched evidence."""

    boundaries_before = [
        text.rfind(mark, 0, start)
        for mark in (".", "?", "!", "\n")
    ]
    sentence_start = max(boundaries_before) + 1

    boundaries_after = [
        position for position in (
            text.find(mark, end) for mark in (".", "?", "!", "\n")
        )
        if position != -1
    ]
    sentence_end = min(boundaries_after) + 1 if boundaries_after else len(text)

    evidence = text[sentence_start:sentence_end].strip()
    return re.sub(r"\s+", " ", evidence)


def add_fact(
    facts,
    document,
    record,
    entity,
    attribute,
    value,
    unit,
    revision,
    evidence
):

    facts.append(
        create_fact(
            entity,
            attribute,
            value,
            unit,
            revision,
            document,
            evidence,
            page_number=record.get("page_number"),
            slide_number=record.get("slide_number"),
            sheet_name=record.get("sheet_name"),
            row_number=record.get("row_number")
        )
    )


def find_nested_key(data, target_key):
    """Find a key recursively inside nested dictionaries."""

    if isinstance(data, dict):
        if target_key in data:
            return data[target_key]

        for value in data.values():
            result = find_nested_key(value, target_key)

            if result is not None:
                return result

    elif isinstance(data, list):
        for item in data:
            result = find_nested_key(item, target_key)

            if result is not None:
                return result

    return None


def extract_structured_facts(document):
    """Extract facts directly from XLSX and JSON structures."""

    facts = []

    filename = document["filename"].lower()
    content = document.get("content", {})

    # --------------------------------------------------
    # XLSX: Component Register
    # --------------------------------------------------

    if filename == "component_register.xlsx":

        sheets = find_nested_key(content, "sheets") or []

        for sheet in sheets:

            rows = sheet.get("rows", [])
            sheet_name = sheet.get("sheet_name")

            if not rows:
                continue

            headers = rows[0]

            for row_index, row in enumerate(rows[1:], start=2):

                if len(row) < len(headers):
                    continue

                data = dict(zip(headers, row))

                entity = resolve_entity(
                    str(data.get("Component ID (as printed)", ""))
                )

                if not entity:
                    continue

                record = {
                    "sheet_name": sheet_name,
                    "row_number": row_index
                }

                fields = [
                    ("Common Name", "component_name"),
                    ("Known Aliases", "known_aliases"),
                    ("Location", "component_location"),
                    ("Status", "component_status"),
                    ("Notes", "component_notes")
                ]

                for column, attribute in fields:

                    value = data.get(column)

                    if value and value != "—":

                        add_fact(
                            facts, document, record,
                            entity, attribute,
                            value, "", "all applicable revisions",
                            f"{column}: {value}"
                        )

    # --------------------------------------------------
    # XLSX: Revision History
    # --------------------------------------------------

    elif filename == "revision_history.xlsx":

        sheets = find_nested_key(content, "sheets") or []

        for sheet in sheets:

            rows = sheet.get("rows", [])
            sheet_name = sheet.get("sheet_name")

            if not rows:
                continue

            headers = rows[0]

            for row_index, row in enumerate(rows[1:], start=2):

                if len(row) < len(headers):
                    continue

                data = dict(zip(headers, row))

                revision = str(
                    data.get("Software Revision", "")
                ).strip()

                if not revision:
                    continue

                entity = f"Software Revision {revision}"

                release_date = str(
                    data.get("Release Date", "")
                )

                summary = str(
                    data.get("Summary of Changes", "")
                )

                related = str(
                    data.get("Related Documents", "")
                )

                record = {
                    "sheet_name": sheet_name,
                    "row_number": row_index
                }

                planned = "planned" in release_date.lower()

                add_fact(
                    facts, document, record,
                    entity, "revision_release_date",
                    release_date, "", revision,
                    f"Release Date: {release_date}"
                )

                add_fact(
                    facts, document, record,
                    entity, "revision_change_summary",
                    summary, "", revision,
                    f"Summary of Changes: {summary}"
                )

                add_fact(
                    facts, document, record,
                    entity, "revision_related_documents",
                    related, "", revision,
                    f"Related Documents: {related}"
                )

                add_fact(
                    facts, document, record,
                    entity, "revision_release_status",
                    "planned" if planned else "released",
                    "", revision,
                    f"Release Date: {release_date}"
                )

    # --------------------------------------------------
    # JSON: Configuration Export
    # --------------------------------------------------

    elif filename == "configuration_export.json":

        records = content.get("records", [])

        if not records:
            return facts

        data = records[0].get("data", {}).get("data", {})

        if not isinstance(data, dict):
            return facts

        metadata = data.get("export_metadata", {})

        firmware = str(
            metadata.get("firmware_version", "unspecified")
        )

        revision_scope = (
            "3.2+" if firmware.startswith("3.2")
            else "unspecified"
        )

        def add_config_fact(
            entity, attribute, value, unit="",
            revision=None, key=None
        ):

            if value is None:
                return

            path = key or attribute

            record = {}

            add_fact(
                facts, document, record,
                entity, attribute, value, unit,
                revision or revision_scope,
                f"{path} = {value}"
            )

        # Extract configuration firmware version

        add_config_fact(
            "PLC-03",
            "configuration_firmware_version",
            metadata.get("firmware_version"),
            key="export_metadata.firmware_version"
        )


        # Startup interlocks

        interlocks = data.get("startup_interlocks", {})

        startup_mapping = [
            ("valve_iv21_required_state", "IV-21",
             "startup_required_state"),
            ("estop_required_state", "HPU",
             "emergency_stop_required_state"),
            ("maintenance_panel_required_state", "HPU",
             "maintenance_panel_required_state"),
            ("fluid_level_required_band", "HPU",
             "normal_fluid_level_required")
        ]

        for key, entity, attribute in startup_mapping:

            value = interlocks.get(key)

            if value is not None:

                add_config_fact(
                    entity, attribute, value,
                    "boolean" if isinstance(value, bool) else "",
                    key=f"startup_interlocks.{key}"
                )

        # Sensor configuration

        sensors = data.get("sensors", {})

        sensor_mapping = [
            ("sensor_ps04a_threshold_bar", "PS-04A",
             "normal_operating_pressure", "bar"),
            ("sensor_ps04a_alarm_low_bar", "A17",
             "low_pressure_threshold", "bar"),
            ("sensor_ps04a_alarm_high_bar", "A18",
             "high_pressure_threshold", "bar"),
            ("sensor_ps04a_signal_type", "PS-04A",
             "signal_type", "")
        ]

        for key, entity, attribute, unit in sensor_mapping:

            value = sensors.get(key)

            if value is not None:

                add_config_fact(
                    entity, attribute, value, unit,
                    "3.2+" if entity in ("PS-04A", "A17", "A18")
                    else revision_scope,
                    f"sensors.{key}"
                )

        # PS-40 must remain separate from the HPU sensors.

        for key, attribute in [
            ("sensor_ps40_zone", "component_zone"),
            ("sensor_ps40_note", "component_notes")
        ]:

            value = sensors.get(key)

            if value is not None:

                add_config_fact(
                    "PS-40", attribute, value,
                    key=f"sensors.{key}"
                )

        # Alarm persistence and shutdown procedure

        alarms = data.get("alarms", {})

        a17 = alarms.get("A17", {})

        add_config_fact(
            "A17", "shutdown_after_persistence",
            a17.get("persistence_before_shutdown_seconds"),
            "seconds",
            key="alarms.A17.persistence_before_shutdown_seconds"
        )

        add_config_fact(
            "A17", "shutdown_procedure",
            a17.get("shutdown_procedure_ref"),
            key="alarms.A17.shutdown_procedure_ref"
        )

        # Controller reset restriction

        reset = data.get("controller_reset", {})

        add_config_fact(
            "PLC-03", "reset_prohibited_above_pressure",
            reset.get("max_pressure_bar_allowed_for_reset"),
            "bar",
            key="controller_reset.max_pressure_bar_allowed_for_reset"
        )

        # Legacy sensor configuration

        applicability = data.get("revision_applicability", {})

        legacy = applicability.get(
            "sensor_ps04_legacy_threshold_bar", {}
        )

        add_config_fact(
            "HPU", "normal_operating_pressure",
            legacy.get("value"),
            "bar",
            "pre-3.2",
            "revision_applicability.sensor_ps04_legacy_threshold_bar.value"
        )

    return facts


def extract_facts(document):

    facts = []

    records = get_records(document)

    filename = document["filename"].lower()

    if filename.endswith((".xlsx", ".json")):
        return extract_structured_facts(document)

    for record in records:

        if not isinstance(record, dict):
            record = {"text": str(record)}

        text = collect_text(record)

        if not text.strip():
            continue

        # Rule 1: HPU pressure changes between revisions.

        transition_pattern = re.compile(
            r"normal.*?(?:pressure|setpoint).*?"
            r"revised from\s*(\d{2,3})\s*bar"
            r".*?to\s*(\d{2,3})\s*bar",
            re.IGNORECASE
        )

        for match in transition_pattern.finditer(text):

            old_pressure = int(match.group(1))
            new_pressure = int(match.group(2))

            evidence = get_evidence(
                text, match.start(), match.end()
            )

            add_fact(
                facts, document, record,
                "HPU", "normal_operating_pressure",
                old_pressure, "bar", "pre-3.2", evidence
            )

            add_fact(
                facts, document, record,
                "HPU", "normal_operating_pressure",
                new_pressure, "bar", "3.2+", evidence
            )

        # Rule 2: Direct HPU normal pressure statements.

        pressure_pattern = re.compile(
            r"(?:normal|operating)\s+"
            r"(?:HPU\s+)?(?:discharge\s+)?"
            r"(?:pressure|setpoint)"
            r"\s*(?:is|of|:|=|set at)?\s*"
            r"(\d{2,3})\s*bar",
            re.IGNORECASE
        )

        for match in pressure_pattern.finditer(text):

            # Avoid duplicating facts already captured
            # from a revision transition.

            if transition_pattern.search(
                text[max(0, match.start() - 30):match.end() + 60]
            ):
                continue

            pressure = int(match.group(1))

            revision = (
                "3.2+" if pressure == 200
                else "pre-3.2" if pressure == 180
                else "unspecified"
            )

            add_fact(
                facts, document, record,
                "HPU", "normal_operating_pressure",
                pressure, "bar", revision,
                get_evidence(text, match.start(), match.end())
            )

        # Rule 3: A17 low-pressure threshold.

        alarm_pattern = re.compile(
            r"A17.{0,120}?"
            r"(?:pressure\s+)?"
            r"(?:below|less than|under)"
            r"\s*(\d{2,3})\s*bar",
            re.IGNORECASE | re.DOTALL
        )

        for match in alarm_pattern.finditer(text):

            add_fact(
                facts, document, record,
                "A17", "low_pressure_threshold",
                int(match.group(1)), "bar",
                "all applicable revisions",
                get_evidence(text, match.start(), match.end())
            )

        # Rule 4: A18 high-pressure threshold.

        high_alarm_pattern = re.compile(
            r"A18.{0,120}?"
            r"(?:pressure\s+)?"
            r"(?:above|greater than|over)"
            r"\s*(\d{2,3})\s*bar",
            re.IGNORECASE | re.DOTALL
        )

        for match in high_alarm_pattern.finditer(text):

            add_fact(
                facts, document, record,
                "A18", "high_pressure_threshold",
                int(match.group(1)), "bar",
                "unspecified",
                get_evidence(text, match.start(), match.end())
            )

        # Rule 5: PLC-03 reset pressure restriction.

        reset_pattern = re.compile(
            r"reset.{0,100}?"
            r"pressure.{0,60}?"
            r"(?:above|greater than|over)"
            r"\s*(\d{1,3})\s*bar",
            re.IGNORECASE | re.DOTALL
        )

        for match in reset_pattern.finditer(text):

            add_fact(
                facts, document, record,
                "PLC-03", "reset_prohibited_above_pressure",
                int(match.group(1)), "bar",
                "applicable firmware",
                get_evidence(text, match.start(), match.end())
            )

        # Rule 6: A17 persistence duration.
        # Capture the threshold only when the text explicitly links it to A17.

        persistence_pattern = re.compile(
            r"A17.{0,100}?persists?.{0,50}?"
            r"(?:more than|beyond|for)\s*(\d{1,3})\s*seconds?",
            re.IGNORECASE | re.DOTALL
        )

        for match in persistence_pattern.finditer(text):

            add_fact(
                facts, document, record,
                "A17", "shutdown_after_persistence",
                int(match.group(1)), "seconds",
                "unspecified",
                get_evidence(text, match.start(), match.end())
            )

        # Rule 7: HPU startup preconditions.
        # Field-survey observations are not operating requirements.

        filename = document.get("filename", "").lower()
        trust_level = document.get("trust_level", "").lower()
        is_field_note = (
            "site_survey" in filename
            or "field_note" in trust_level
        )

        startup_rules = [
            (
                r"IV-21\s+(?:must be\s+|is\s+)?(?:fully\s+)?OPEN\b",
                "iv21_open_required"
            ),
            (
                r"(?:E-stop|Emergency Stop)"
                r"\s+(?:circuit\s+)?(?:must be\s+|is\s+)?RESET\b",
                "emergency_stop_reset_required"
            ),
            (
                r"(?:access|maintenance)\s+panel\s+"
                r"(?:must be\s+)?(?:installed|closed|not removed)\b",
                "maintenance_panel_closed_required"
            ),
            (
                r"fluid level\s+(?:must be\s+|is\s+)?"
                r"(?:normal|within\s+(?:the\s+)?"
                r"(?:normal\s+)?sight glass band)\b",
                "normal_fluid_level_required"
            )
        ]

        if not is_field_note:
            for pattern, attribute in startup_rules:

                for match in re.finditer(
                    pattern, text, re.IGNORECASE
                ):

                    add_fact(
                        facts, document, record,
                        "HPU", attribute,
                        True, "boolean", "unspecified",
                        get_evidence(
                            text, match.start(), match.end()
                        )
                    )

        # Rule 8: Component location.

        location_pattern = re.compile(
            r"(HPU|IV-21|PS-04A|PS-04|PS-40|PLC-03)"
            r".{0,100}?"
            r"(?:location|located at|location:)"
            r"\s*[:\-]?\s*"
            r"([A-Za-z0-9 ,\-]+)",
            re.IGNORECASE
        )

        for match in location_pattern.finditer(text):

            entity = resolve_entity(match.group(1))

            if entity:

                add_fact(
                    facts, document, record,
                    entity, "component_location",
                    match.group(2).strip(), "",
                    "unspecified",
                    get_evidence(
                        text, match.start(), match.end()
                    )
                )

        # Rule 9: Sensor identity and HPU association.

        sensor_pattern = re.compile(
            r"(PS-04A|PS-04|PS-40)"
            r".{0,100}?"
            r"(?:HPU discharge line|discharge pressure sensor)",
            re.IGNORECASE
        )

        for match in sensor_pattern.finditer(text):

            entity = resolve_entity(match.group(1))

            if entity:

                add_fact(
                    facts, document, record,
                    entity, "associated_with",
                    "HPU discharge line", "",
                    "unspecified",
                    get_evidence(
                        text, match.start(), match.end()
                    )
                )

    return facts


def build_fact_database():

    knowledge_base = load_knowledge_base()

    all_facts = []

    for document in knowledge_base:

        facts = extract_facts(document)

        all_facts.extend(facts)

    output_file = OUTPUT_DIR / "extracted_facts.json"

    with open(output_file, "w", encoding="utf-8") as file:

        json.dump(
            all_facts,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nFact extraction completed!")
    print("Total facts extracted:", len(all_facts))

    categories = {}

    for fact in all_facts:

        attribute = fact["attribute"]

        categories[attribute] = (
            categories.get(attribute, 0) + 1
        )

    print("\nExtracted fact categories:")

    for category, count in categories.items():
        print(f"{category}: {count}")

    print("\nSaved to:", output_file)


if __name__ == "__main__":

    test_names = [
        "Hydraulic Unit",
        "P04A",
        "PS40",
        "Controller"
    ]

    print("\nTesting integrated entity resolution:")

    for name in test_names:
        print(name, "->", resolve_entity(name))

    build_fact_database()

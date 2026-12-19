from pathlib import Path
import json
import sys

# Allows this script to be run from the project root:
# python evaluation/evaluate_qa.py
PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
BENCHMARK_FILE = PROJECT_ROOT / "evaluation" / "benchmark.json"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
RESULT_FILE = OUTPUT_DIR / "evaluation_results.json"

sys.path.insert(0, str(SRC_DIR))

from qa_engine import answer_question


def contains_any(text, alternatives):
    text = str(text).lower()
    return any(str(item).lower() in text for item in alternatives)


def check_answer(answer, checks):
    """
    Each inner list contains acceptable alternatives.
    Every group must have at least one match.
    """
    answer = str(answer).lower()
    results = []

    for alternatives in checks:
        matched = contains_any(answer, alternatives)
        results.append({
            "accepted_terms": alternatives,
            "passed": matched
        })

    return all(item["passed"] for item in results), results


def check_evidence(evidence, keywords, expect_abstention):
    if expect_abstention:
        return len(evidence) == 0, {
            "expected": "No evidence for unsupported question",
            "evidence_items": len(evidence),
            "matched_keywords": []
        }

    if not keywords:
        return True, {
            "expected": "No evidence keyword check configured",
            "evidence_items": len(evidence),
            "matched_keywords": []
        }

    combined = " ".join(
        str(item.get("evidence_text", ""))
        for item in evidence
    ).lower()

    matched = [word for word in keywords if word.lower() in combined]
    # At least one expected evidence term must appear.
    passed = len(matched) > 0

    return passed, {
        "expected_keywords": keywords,
        "matched_keywords": matched,
        "evidence_items": len(evidence)
    }


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    with open(BENCHMARK_FILE, "r", encoding="utf-8") as file:
        benchmark = json.load(file)

    results = []

    for item in benchmark:
        question_id = item["id"]
        question = item["question"]

        try:
            output = answer_question(question)

            answer = output.get("answer", "")
            claims = output.get("claims", [])
            evidence = output.get("evidence", [])
            unknowns = output.get("unknowns", [])

            answer_pass, answer_details = check_answer(
                answer,
                item["answer_checks"]
            )

            is_abstention = (
                len(claims) == 0
                and len(unknowns) > 0
            )

            if item["expect_abstention"]:
                abstention_pass = is_abstention
                claims_pass = len(claims) == 0
            else:
                abstention_pass = not is_abstention
                claims_pass = len(claims) > 0

            evidence_pass, evidence_details = check_evidence(
                evidence,
                item.get("evidence_keywords", []),
                item["expect_abstention"]
            )

            core_pass = answer_pass and claims_pass and abstention_pass

            if item.get("manual_review"):
                status = "REVIEW" if core_pass else "FAIL"
            elif core_pass and evidence_pass:
                status = "PASS"
            else:
                status = "FAIL"

            results.append({
                "id": question_id,
                "question": question,
                "status": status,
                "answer": answer,
                "claims_count": len(claims),
                "evidence_count": len(evidence),
                "unknowns": unknowns,
                "answer_check_details": answer_details,
                "claims_check_passed": claims_pass,
                "abstention_check_passed": abstention_pass,
                "evidence_check_passed": evidence_pass,
                "evidence_check_details": evidence_details,
                "manual_review_note": item.get("review_note")
            })

        except Exception as error:
            results.append({
                "id": question_id,
                "question": question,
                "status": "ERROR",
                "error": str(error)
            })

    total = len(results)
    passed = sum(row["status"] == "PASS" for row in results)
    review = sum(row["status"] == "REVIEW" for row in results)
    failed = sum(row["status"] == "FAIL" for row in results)
    errors = sum(row["status"] == "ERROR" for row in results)

    supported = [row for row in results if row["id"] <= 18]
    unsupported = [row for row in results if row["id"] >= 19]

    supported_pass = sum(row["status"] == "PASS" for row in supported)
    abstention_pass = sum(
        row.get("abstention_check_passed", False)
        and row.get("claims_check_passed", False)
        and row.get("answer_check_details")
        and all(x["passed"] for x in row["answer_check_details"])
        for row in unsupported
    )

    evidence_checked = [
        row for row in results
        if row["id"] <= 18 and "evidence_check_passed" in row
    ]
    evidence_pass = sum(
        row["evidence_check_passed"] for row in evidence_checked
    )

    summary = {
        "total_questions": total,
        "pass": passed,
        "manual_review": review,
        "fail": failed,
        "errors": errors,
        "supported_questions": len(supported),
        "supported_questions_passed": supported_pass,
        "supported_answer_pass_rate_percent": round(
            supported_pass / len(supported) * 100, 2
        ) if supported else 0,
        "unsupported_questions": len(unsupported),
        "correct_abstentions": abstention_pass,
        "abstention_accuracy_percent": round(
            abstention_pass / len(unsupported) * 100, 2
        ) if unsupported else 0,
        "supported_evidence_checks_passed": evidence_pass,
        "supported_evidence_check_rate_percent": round(
            evidence_pass / len(evidence_checked) * 100, 2
        ) if evidence_checked else 0,
        "overall_automatic_pass_rate_percent": round(
            passed / total * 100, 2
        ) if total else 0
    }

    report = {
        "summary": summary,
        "question_results": results
    }

    with open(RESULT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    print("\n========== AEGIS QA EVALUATION ==========")
    print(f"Total questions: {total}")
    print(f"PASS: {passed}")
    print(f"REVIEW: {review}")
    print(f"FAIL: {failed}")
    print(f"ERROR: {errors}")

    print("\n========== METRICS ==========")
    print(
        "Supported answer pass rate: "
        f"{summary['supported_answer_pass_rate_percent']}%"
    )
    print(
        "Abstention accuracy: "
        f"{summary['abstention_accuracy_percent']}%"
    )
    print(
        "Evidence check rate: "
        f"{summary['supported_evidence_check_rate_percent']}%"
    )
    print(
        "Overall automatic pass rate: "
        f"{summary['overall_automatic_pass_rate_percent']}%"
    )

    print("\n========== QUESTION STATUS ==========")
    for row in results:
        print(f"Q{row['id']:02d}: {row['status']}")

    print(f"\nDetailed results saved to: {RESULT_FILE}")


if __name__ == "__main__":
    main()

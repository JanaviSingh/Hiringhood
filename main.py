import json

WEIGHTS = {
    "syntax": 15,
    "logic_correctness": 40,
    "efficiency": 20,
    "code_quality": 15,
    "style": 10
}

MULTI_QUESTION_PAYLOAD = [
    {
        "ai_generated_coding_question": "Q1: Write a simple Java method to multiply two numbers.",
        "User_code": "public int multiply(int a, int b) {\n    return a * b  \n}",
        "language": "java",
        "syntax_error": True,
        "runtime_error": "Compilation failed",
        "test_case_results": []
    },
    {
        "ai_generated_coding_question": "Q2: Find pairs in an array that sum to a target value.",
        "User_code": "def find_pairs(arr, target): ...",
        "language": "python",
        "syntax_error": False,
        "runtime_error": None,
        "test_case_results": [
            {"pass": True},
            {"pass": True},
            {"pass": True}
        ]
    },
    {
        "ai_generated_coding_question": "Q3: Implement quicksort on a vector of integers.",
        "User_code": "/* C++ Quicksort */",
        "language": "cpp",
        "syntax_error": False,
        "runtime_error": "Timeout Error",
        "test_case_results": [
            {"pass": True},
            {"pass": False}
        ]
    }
]


def quantitative_analysis(payload):
    results = payload.get("test_case_results", [])
    total_tests = len(results)
    passed = sum(1 for r in results if r.get("pass"))

    if payload.get("syntax_error"):
        return {"status": "Syntax Error", "pass_rate": 0.0}

    if payload.get("runtime_error"):
        rate = (passed / total_tests) * 100 if total_tests else 0.0
        return {"status": "Runtime Error", "pass_rate": rate}

    if passed < total_tests:
        return {"status": "Partial Pass", "pass_rate": (passed / total_tests) * 100}

    return {"status": "Completed", "pass_rate": 100.0}


def mock_llm_qualitative_analysis(question_id):
    if question_id == "Q1":
        return {"logic": 0, "efficiency": 0, "quality": 0}

    if question_id == "Q2":
        return {"logic": 10, "efficiency": 5, "quality": 7}

    return {"logic": 5, "efficiency": 3, "quality": 9}


def calculate_score(summary, qualitative):
    if summary["status"] == "Syntax Error":
        return 0.0

    score = WEIGHTS["syntax"]
    score += summary["pass_rate"] * (WEIGHTS["logic_correctness"] / 100)
    score += qualitative["efficiency"] * (WEIGHTS["efficiency"] / 10)
    score += qualitative["quality"] * ((WEIGHTS["code_quality"] + WEIGHTS["style"]) / 10)

    return round(score, 2)


def generate_report(payloads):
    total = 0
    reports = []

    for payload in payloads:
        qid = payload["ai_generated_coding_question"].split(":")[0]
        summary = quantitative_analysis(payload)
        qualitative = mock_llm_qualitative_analysis(qid)
        score = calculate_score(summary, qualitative)

        total += score
        reports.append({
            "question_id": qid,
            "language": payload["language"],
            "score": score,
            "status": summary["status"]
        })

    return {
        "overall_score": round(total / len(payloads), 2),
        "details": reports
    }


final_report = generate_report(MULTI_QUESTION_PAYLOAD)
print(json.dumps(final_report, indent=4))

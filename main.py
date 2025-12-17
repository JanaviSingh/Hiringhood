import json
# SCORING WEIGHTS DEFINED IN DOCUMENTATION 
# Total weight is 100% 
WEIGHTS = {
    "syntax": 15,            # Syntax/Compilation: 15% 
    "logic_correctness": 40, # Logic Correctness: 40% 
    "efficiency": 20,        # Efficiency: 20% 
    "code_quality": 15,      # Code Quality: 15% 
    "style": 10              # Style: 10% 
}

# INPUT : from Module 2 
MULTI_QUESTION_PAYLOAD = [
    
    # Question 1: Java, Beginner Level, Fails due to Syntax Error
    {
        "ai_generated_coding_question": "Q1: Write a simple Java method to multiply two numbers.",
        "User_code": "public int multiply(int a, int b) {\n    return a * b  // Missing semicolon\n}",
        "language": "java",
        "syntax_error": True,
        "runtime_error": "Compilation failed: Expected ';' before '}'",
        "test_case_results": [] # Test cases not run due to compilation failure
    },
    # Question 2: Python, Intermediate Level, Correct but Sub-Optimal (O(n^2))
    {
        "ai_generated_coding_question": "Q2: Find pairs in an array that sum to a target value.",
        "User_code": "def find_pairs(arr, target):\n    # O(n^2) implementation\n    for i in range(len(arr)):\n        for j in range(i + 1, len(arr)):\n            if arr[i] + arr[j] == target:\n                return True\n    return False",
        "language": "python",
        "syntax_error": False,
        "runtime_error": None,
        "test_case_results": [
            {"input": "[2,7,11,15], 9", "expected": "True", "actual": "True", "pass": True},
            {"input": "[1,2,3], 10", "expected": "False", "actual": "False", "pass": True},
            {"input": "[0,5], 5", "expected": "True", "actual": "True", "pass": True}
        ] # 100% Pass Rate
    },
    # Question 3: C++, Advanced Level, Correct Logic but Runtime Error on large input
    {
        "ai_generated_coding_question": "Q3: Implement quicksort on a vector of integers.",
        "User_code": "/* C++ Quicksort implementation */",
        "language": "cpp",
        "syntax_error": False,
        "runtime_error": "Timeout Error: Process ran longer than 2 seconds.",
        "test_case_results": [
            {"input": "[3,1,2]", "expected": "[1,2,3]", "actual": "[1,2,3]", "pass": True},
            {"input": "LargeArray", "expected": "SortedArray", "actual": "Timeout", "pass": False}
        ] # 50% Pass Rate
    }
]

#STEP 2: QUANTITATIVE ANALYSIS (Deterministic)
def quantitative_analysis(payload):
    """Calculates pass rate and determines status for a single question."""
    results = payload.get("test_case_results", [])
    total_tests = len(results)
    passed_cases = sum(1 for result in results if result.get("pass"))

    if payload.get("syntax_error"):
        status = "Syntax Error"
        pass_rate_percentage = 0.0
    elif payload.get("runtime_error"):
        status = "Runtime Error"
        pass_rate_percentage = (passed_cases / total_tests) * 100 if total_tests > 0 else 0.0
    elif passed_cases < total_tests:
        status = "Completed (Partial Pass)"
        pass_rate_percentage = (passed_cases / total_tests) * 100 if total_tests > 0 else 0.0
    else:
        status = "Completed"
        pass_rate_percentage = 100.0
        
    return {
        "status": status,
        "pass_rate_percentage": round(pass_rate_percentage, 2),
        "total_tests": total_tests,
        "passed_tests": passed_cases
    }

#STEP 3: QUALITATIVE ANALYSIS (LLM Mock)
def mock_llm_qualitative_analysis(payload):
    """Simulates the LLM's structured analysis for a single question."""
    
    question_id = payload["ai_generated_coding_question"].split(':')[0]
    
    # Mocking different LLM outputs based on the question result
    if question_id == "Q1":  # Java: Syntax Error 
        return {
            "code_quality_score": 0,
            "logic_score": 0,
            "efficiency_raw_score": 0,
            "efficiency_analysis": "N/A - Code did not compile.",
            "feedback": f"Critical syntax error in the {payload['language']} code (Missing semicolon). Assessment stopped immediately."
        }
    elif question_id == "Q2": # Python: O(n^2), 100% Correct
        return {
            "code_quality_score": 7, 
            "logic_score": 10,         
            "efficiency_raw_score": 5, # O(n^2) maps to 5/10
            "efficiency_analysis": "The Python solution is O(n^2) due to nested loops. This is functional but inefficient; an O(n) hash map solution is optimal.",
            "feedback": "Logic is sound, passing all cases. Focus on using data structures (like dictionaries) to improve efficiency."
        }
        
    elif question_id == "Q3": # C++: Runtime Error 
        return {
            "code_quality_score": 9,
            "logic_score": 5, 
            "efficiency_raw_score": 3,
            "efficiency_analysis": "The Quicksort implementation appears correct but led to a Timeout on the large test case. This suggests an edge case causing worst-case O(n^2) or a non-optimized pivot selection.",
            "feedback": "Review the algorithm's performance on worst-case inputs, specifically pivot selection. Code readability is high."
        }
        
        
def calculate_single_question_score(summary, ai_evaluation):
    """Calculates the weighted score for one question."""
    total_score = 0.0
    
    # 1. Syntax/Compilation (15%) 
    if summary["status"] == "Syntax Error":
        return 0.0 # Score is 0 for critical failure
    total_score += WEIGHTS["syntax"] 

    # 2. Logic Correctness (40%)  - Based on Pass Rate
    logic_score_weighted = summary["pass_rate_percentage"] * (WEIGHTS["logic_correctness"] / 100.0)
    total_score += logic_score_weighted
    
    # 3. Qualitative Scores (Efficiency, Quality, Style) - Based on LLM 0-10 raw scores
    
    # Efficiency (20%) 
    efficiency_raw_score = ai_evaluation["efficiency_raw_score"] 
    efficiency_score_weighted = efficiency_raw_score * (WEIGHTS["efficiency"] / 10.0)
    total_score += efficiency_score_weighted
    
    # Code Quality (15%) & Style (10%) 
    quality_raw_score = ai_evaluation["code_quality_score"]
    # Total Qualitative Score: 25% (15% + 10%)
    total_score += quality_raw_score * ((WEIGHTS["code_quality"] + WEIGHTS["style"]) / 10.0) 

    return round(total_score, 2)

def generate_multi_question_report(multi_payload):
    """Processes all question results and generates the final aggregated report."""
    
    detailed_reports = []
    total_score_sum = 0.0
    
    for payload in multi_payload:
        summary = quantitative_analysis(payload)
        ai_evaluation = mock_llm_qualitative_analysis(payload)
        
        # Calculate score for the single question
        question_score = calculate_single_question_score(summary, ai_evaluation)
        total_score_sum += question_score

        # Format individual report metrics
        detailed_reports.append({
            "question_id": payload["ai_generated_coding_question"].split(':')[0],
            "language": payload["language"],
            "score": question_score,
            "metrics": {
                "correctness": summary["status"],
                "efficiency": ai_evaluation["efficiency_analysis"],
                "style": f"{ai_evaluation['code_quality_score']}/10 (Quality/Style)"
            },
            "detailed_analysis": ai_evaluation["feedback"],
            "test_breakdown": payload["test_case_results"]
        })

    # Calculate Overall Score (Average of all questions attempted)
    num_questions = len(multi_payload)
    overall_score = round(total_score_sum / num_questions, 2)
    
    # Aggregate summary and generate narrative
    final_report_summary = (
        f"Candidate attempted {num_questions} questions across {len(set(p['language'] for p in multi_payload))} languages. "
        f"Overall performance was mixed, showing strong logic (Q2) but major issues with efficiency (Q1, Q3) and basic syntax (Q1). "
        f"Final aggregate score is {overall_score}/100."
    )
    
    # Outputting the final required JSON structure
    final_report = {
        "summary": final_report_summary,
        "score": overall_score,
        "metrics": {
            "correctness": f"{round(total_score_sum - sum(d['score'] for d in detailed_reports if d['score'] == 0), 2)}/{(num_questions - sum(1 for d in detailed_reports if d['score'] == 0)) * 100}",
            "efficiency": "Mixed (O(n^2) on Q2, Timeout on Q3)",
            "style": "Generally Clean"
        },
        "detailed_analysis": detailed_reports
    }
    
    return final_report

# MAIN EXECUTION 
if __name__ == "__main__":
    
    final_report = generate_multi_question_report(MULTI_QUESTION_PAYLOAD)
    
    print("Final Candidate Performance Report (Aggregated JSON Output)")
    print(json.dumps(final_report, indent=4))
    
    # Expected scores for the 3 questions:
    # Q1 (Python, O(n^2)): 15 + 40 + (5*2.0) + (7*2.5) = 82.50
    # Q2 (Java, Syntax Error): 0.00
    # Q3 (C++, Timeout): 15 + (50*0.40) + (3*2.0) + (9*2.5) = 63.50
    # Aggregate Score: (82.50 + 0.00 + 63.50) / 3 = 48.67

    print(f"Final Aggregate Score: {final_report['score']}/100")
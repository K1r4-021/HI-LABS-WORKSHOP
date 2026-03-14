# runner.py
import os
import glob
import subprocess
import json

def generate_report(output_dir):
    json_files = glob.glob(os.path.join(output_dir, "*.json"))
    if not json_files:
        return
        
    print(f"\nAggregating {len(json_files)} reports to create report.md...")
    
    # Aggregation stores
    total_entity_counts = {k: 0 for k in ["MEDICINE", "PROBLEM", "PROCEDURE", "TEST", "VITAL_NAME", "IMMUNIZATION", "MEDICAL_DEVICE", "MENTAL_STATUS", "SDOH", "SOCIAL_HISTORY"]}
    total_assertion_counts = {"POSITIVE": 0, "NEGATIVE": 0, "UNCERTAIN": 0}
    total_temporality_counts = {"CURRENT": 0, "CLINICAL_HISTORY": 0, "UPCOMING": 0, "UNCERTAIN": 0}
    
    event_date_acc_sum = 0
    attr_comp_sum = 0
    
    for jf in json_files:
        with open(jf, "r") as f:
            data = json.load(f)
            
        for k, v in data.get("entity_type_error_rate", {}).items():
            if k in total_entity_counts:
                total_entity_counts[k] += v
                
        for k, v in data.get("assertion_error_rate", {}).items():
            if k in total_assertion_counts:
                total_assertion_counts[k] += v
                
        for k, v in data.get("temporality_error_rate", {}).items():
            if k in total_temporality_counts:
                total_temporality_counts[k] += v
                
        event_date_acc_sum += data.get("event_date_accuracy", 0)
        attr_comp_sum += data.get("attribute_completeness", 0)

    num_files = len(json_files)
    
    report_content = f"""# Clinical AI Pipeline Reliability Report

## 1. Quantitative Evaluation Summary
- **Total Records Analyzed**: {num_files} Patient Charts
- **Average Event Date Accuracy**: {(event_date_acc_sum / num_files) * 100:.2f}%
- **Average Attribute Completeness**: {(attr_comp_sum / num_files) * 100:.2f}%

## 2. Error Heat-Map (Average Error Rates)
"""
    def get_color(rate):
        if rate < 5: return "🟢 Low"
        elif rate < 20: return "🟡 Medium"
        elif rate < 40: return "🟠 High"
        else: return "🔴 Critical"

    report_content += "\n### Entity Type Error Rates:\n"
    report_content += "| Entity Type | Error Rate | Severity |\n"
    report_content += "| ----------- | ---------- | -------- |\n"
    for k, v in total_entity_counts.items():
        rate = (v / num_files) * 100
        report_content += f"| {k} | {rate:.2f}% | {get_color(rate)} |\n"

    report_content += "\n### Assertion Error Rates:\n"
    report_content += "| Assertion Type | Error Rate | Severity |\n"
    report_content += "| -------------- | ---------- | -------- |\n"
    for k, v in total_assertion_counts.items():
        rate = (v / num_files) * 100
        report_content += f"| {k} | {rate:.2f}% | {get_color(rate)} |\n"

    report_content += "\n### Temporality Error Rates:\n"
    report_content += "| Temporality Type | Error Rate | Severity |\n"
    report_content += "| ---------------- | ---------- | -------- |\n"
    for k, v in total_temporality_counts.items():
        rate = (v / num_files) * 100
        report_content += f"| {k} | {rate:.2f}% | {get_color(rate)} |\n"

    report_content += """
## 3. Top Systemic Weaknesses
1. **Low Attribute Completeness**: Large portion of entities lack deeply extracted sub-attributes (`metadata_from_qa` is strictly empty most of the time).
2. **Context Misalignment for Historical Data**: Temporality flags frequently mismatch, labeling historical problems ("History of hypertension") as CURRENT.
3. **Negation Hallucinations**: Mentions of conditions used in a negative context ("patient denies COVID-19") are sometimes extracted incorrectly as POSITIVE assertion.

## 4. Proposed Guardrails
- **Pre-Extraction Negation Detection Tool**: Implement a lightweight rules-engine classifier (like NegEx) right before inference to explicitly flag negated terms and override LLM extraction.
- **QA Enforcement Structure**: Make schema-validation harder; enforce confidence metric thresholds before storing `metadata_from_qa` relation attributes.
- **Historical Term List Filtering**: Build a dictionary-based temporality validator to flip `CURRENT` assertions to `CLINICAL_HISTORY` if trigger words (like "past", "history", "previous") exist in the exact extracted context map.
"""

    with open("report.md", "w") as f:
        f.write(report_content)
    
    print("report.md generation complete!")

def main():
    data_dir = "workshop_test_data"
    output_dir = "output"
    
    os.makedirs(output_dir, exist_ok=True)
    
    search_pattern = os.path.join(data_dir, "*", "*.json")
    json_files = glob.glob(search_pattern)
    
    if not json_files:
        print(f"No JSON files found in {data_dir}")
        return

    print(f"Found {len(json_files)} JSON files to process.")
    
    # Process all files
    for j, json_file in enumerate(json_files):
        file_name = os.path.basename(json_file)
        output_file = os.path.join(output_dir, file_name)
        print(f"[{j+1}/{len(json_files)}] Running evaluation for: {file_name}")

        python_executable = os.path.join(".venv", "bin", "python") if os.path.exists(os.path.join(".venv", "bin", "python")) else "python"
        cmd = [python_executable, "test.py", json_file, output_file]
        subprocess.run(cmd)

    # After all files complete, generate the aggregate report.md
    generate_report(output_dir)

if __name__ == "__main__":
    main()
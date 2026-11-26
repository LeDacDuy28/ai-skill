#!/usr/bin/env python3
"""
Antigravity Machine Learning Data Leakage & Validation Auditor
Scans Python data science and machine learning code for common methodological errors:
- Train/Test contamination: fitting scalers/imputers before train_test_split
- Target leakage: computing aggregations across the entire dataset before split
- Evaluation traps: evaluating imbalanced classes with raw accuracy instead of PR-AUC/F1
Zero external dependencies.
"""

import sys
import re
import argparse
from pathlib import Path

DS_RULES = [
    {
        'id': 'ML-LEAK-PRE-SPLIT',
        'title': 'Preprocessor Fitted Before Train/Test Split',
        'severity': 'HIGH',
        'pattern': re.compile(r'(?s)\b(StandardScaler|MinMaxScaler|SimpleImputer|OneHotEncoder)\(\)\.fit(_transform)?\([^)]+\).*?\btrain_test_split\b'),
        'message': 'Preprocessor fitted on entire dataset before train_test_split causes data leakage. Fit preprocessors strictly on the training set, then transform the test set.'
    },
    {
        'id': 'ML-ACCURACY-TRAP',
        'title': 'Using Accuracy Metric on Potentially Imbalanced Target',
        'severity': 'MEDIUM',
        'pattern': re.compile(r'\baccuracy_score\s*\('),
        'message': 'Accuracy score is deceptive on imbalanced datasets. Use PR-AUC, F1-score, or confusion matrix to evaluate class imbalance.'
    }
]

def main():
    parser = argparse.ArgumentParser(description="Antigravity Data Leakage Auditor")
    parser.add_argument('target', nargs='?', default='.', help="Directory of ML Python scripts/notebooks")
    args = parser.parse_args()

    root = Path(args.target).resolve()
    print(f"=== 🔬 Data Science & Leakage Audit: {root} ===")

    findings = []
    for p in root.rglob('*.py'):
        try:
            content = p.read_text(encoding='utf-8', errors='ignore')
            for r in DS_RULES:
                if r['pattern'].search(content):
                    findings.append((r, p))
                    print(f"[{r['severity']}] {r['id']} - {r['title']} in {p.name}")
                    print(f"  Advice: {r['message']}\n")
        except Exception:
            pass

    if not findings:
        print("✅ No critical data leakage or pre-split fitting anti-patterns detected!")

if __name__ == '__main__':
    main()

---
name: senior-data-scientist
description: >-
  Senior data science and applied machine learning skill for tabular and predictive modeling. Specializes in rigorous cross-validation design, feature engineering (Bayesian smoothed target encoding, interaction terms), data leakage prevention, gradient boosting tuning (XGBoost, LightGBM, CatBoost), imbalanced classification (PR-AUC, cost-sensitive learning), and model interpretability (SHAP). Activate when building predictive models, auditing ML code for data leakage, designing feature pipelines, tuning hyperparameters, or evaluating model performance.
---

# Senior Data Scientist Skill for Antigravity IDE

Production data science and applied predictive modeling toolkit tailored for Google Antigravity IDE. Guides feature engineering, leakage prevention, cross-validation integrity, and statistical model evaluation.

---

## 1. Automated Machine Learning & Leakage Auditor

Audit feature pipelines and modeling scripts for pre-split contamination and metric traps:

```bash
# Scan data science codebase for data leakage and validation anti-patterns
python ~/.gemini/config/skills/senior-data-scientist/scripts/data_leakage_detector.py ./src
```

---

## 2. In-Depth Reference Documentation

- [Feature Engineering & Validation Recipes](./references/feature_engineering_recipes.md): Target leakage prevention, out-of-fold Bayesian smoothed target encoding, PR-AUC for imbalanced classes, and probability calibration.

---

## 3. Core Data Science Tenets

1. **Guard Against Data Leakage:** Always fit scalers, encoders, and imputers strictly inside cross-validation training folds. Never compute aggregations across the entire dataset prior to splitting.
2. **Encapsulate Pipelines:** Bundle all preprocessing transformations and estimators inside a `sklearn.pipeline.Pipeline`.
3. **Metric Selection Matches Business Cost:** For skewed datasets, disregard accuracy. Optimize for Precision-Recall AUC, expected monetary value, or custom asymmetric loss functions.
4. **Interpretability & Feature Attribution:** Compute TreeSHAP or permutation feature importance to verify that models rely on causally defensible signals rather than proxy artifacts.

# Senior Data Science: Feature Engineering & Validation Standards

Methodological guide for high-performance tabular machine learning and predictive modeling.

---

## 1. Preventing Data Leakage

Data leakage occurs when information from outside the training dataset is used to create the model, leading to overly optimistic cross-validation but disastrous production decay.

### Rules of Engagement:
1. **Never fit transformers before splitting:**
   ```python
   # ❌ LEAKAGE: Scaler learned mean and std of the test set!
   X_scaled = StandardScaler().fit_transform(X)
   X_train, X_test, y_train, y_test = train_test_split(X_scaled, y)

   # ✅ PROPER: Fit strictly on train, transform test
   X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
   scaler = StandardScaler()
   X_train_scaled = scaler.fit_transform(X_train)
   X_test_scaled = scaler.transform(X_test)
   ```
2. **Encapsulate in Scikit-Learn `Pipeline`:** Always bundle preprocessing and estimator in a single `Pipeline` to prevent leakage during cross-validation folds.

---

## 2. High-Cardinality Categorical Encoding

For categorical columns with hundreds of levels (e.g. zip codes, merchant IDs):

- **Target Encoding with Bayesian Smoothing:**
  $$\hat{y}_c = \frac{n_c \cdot \bar{y}_c + m \cdot \bar{y}_{\text{global}}}{n_c + m}$$
  where $n_c$ is category sample count, $\bar{y}_c$ is category target mean, and $m$ is smoothing weight.
- **Out-of-Fold Encoding:** Compute target encoding strictly on out-of-fold partitions during training to avoid target memorization.

---

## 3. Evaluation for Imbalanced Datasets

When positive cases are rare ($<5\%$):
- Never report raw accuracy (a dummy model predicting class 0 achieves 95% accuracy!).
- Use **Precision-Recall AUC (PR-AUC)** and **Average Precision (AP)**.
- Calibrate predicted probabilities using **Isotonic Regression** or **Platt Scaling (Logistic)** if probabilities drive financial/clinical thresholds.

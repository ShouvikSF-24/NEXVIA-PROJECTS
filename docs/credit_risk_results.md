# DA-04: Credit Risk Model Results and Validation

## 1. Model Overview

**Company:** FinCore Technologies Pvt. Ltd.  
**Model:** Logistic Regression  
**Dataset:** UCI Default of Credit Card Clients  
**Training records:** 24,000  
**Testing records:** 6,000  
**Features:** 23  
**Classification threshold:** 0.50

## 2. Model Performance

| Evaluation Metric | Result |
|---|---:|
| Accuracy | 76.62% |
| Precision | 47.61% |
| Recall | 57.05% |
| F1-score | 51.90% |
| ROC-AUC | 0.7658 |
| PR-AUC | 0.5351 |

## 3. Confusion Matrix

| Actual / Predicted | Non-Default | Default |
|---|---:|---:|
| Non-Default | 3,840 | 833 |
| Default | 570 | 757 |

The model correctly identified 757 default cases and 3,840 non-default cases.

## 4. Credit Risk Scorecard Results

The scorecard generated results for 6,000 testing customers.

| Risk Category | Customers | Percentage | Average Score |
|---|---:|---:|---:|
| Low | 43 | 0.72% | 693.44 |
| Medium | 2,560 | 42.67% | 650.60 |
| High | 3,397 | 56.62% | 579.99 |

## 5. Actual Default Rate by Risk Category

| Risk Category | Actual Defaults | Actual Default Rate |
|---|---:|---:|
| Low | 3 | 6.98% |
| Medium | 232 | 9.06% |
| High | 1,092 | 32.15% |

The observed default rate was highest in the High Risk category.

## 6. Validation Results

The pipeline validation completed successfully.

Verified checks:

- Required datasets and model files exist.
- Training and testing records are consistent.
- Test prediction counts match scorecard records.
- Actual target labels match the testing dataset.
- Credit scores remain between 300 and 850.
- Predicted risk estimates remain between zero and one.
- Risk categories follow the defined thresholds.

Total testing records: 6,000.

Actual defaults: 1,327.

Actual non-defaults: 4,673.

## 7. Generated Deliverables

### Model Files

- `models/credit_risk/logistic_regression_model.joblib`
- `models/credit_risk/model_features.json`

### Evaluation Outputs

- `model_metrics.json`
- `confusion_matrix.csv`
- `classification_report.txt`
- `test_predictions.csv`
- `model_coefficients.csv`
- `roc_curve.png`

### Scorecard Outputs

- `customer_credit_scorecard.csv`
- `scorecard_feature_contributions.csv`
- `risk_category_summary.csv`
- `scorecard_methodology.txt`
- `risk_category_distribution.png`

### Validation Outputs

- `customer_scorecard_validation.csv`
- `risk_category_performance.csv`
- `credit_risk_validation_summary.json`

## 8. Interpretation and Limitations

The Logistic Regression model provides a baseline level of predictive performance, with a ROC-AUC of 0.7658.

The model uses balanced class weighting to account for the unequal distribution of default and non-default records.

The classification threshold of 0.50 is separate from the scorecard risk category thresholds of 15% and 35%.

Predicted probabilities have not been calibrated. Consequently, they should be interpreted as model-generated risk estimates rather than calibrated real-world default probabilities.

The dataset is historical and is not actual FinCore Technologies customer information. The scorecard is intended for academic demonstration and analytical reporting, not standalone lending decisions.

## 9. Conclusion

The credit risk modelling component has successfully completed its baseline implementation and validation.

It provides reproducible data preparation, WoE/IV analysis, Logistic Regression evaluation, customer-level scoring and risk category reporting.

The resulting outputs are ready to support the DA-04 Credit Risk Dashboard and subsequent project presentation.
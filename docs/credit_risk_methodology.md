# DA-04: Credit Risk Modelling Methodology

## 1. Project Overview

**Project:** Financial Analytics and Risk Reporting System  
**Company:** FinCore Technologies Pvt. Ltd.  
**Financial Year:** April 2025 – March 2026  
**Currency:** INR  
**Module:** Credit Risk Analytics

This module implements a credit default prediction pipeline using historical credit card customer data. It combines data preprocessing, exploratory data analysis, Weight of Evidence transformation, Information Value analysis, Logistic Regression and a customer-level credit risk scorecard.

## 2. Dataset Description

**Dataset:** Default of Credit Card Clients  
**Source:** UCI Machine Learning Repository  
**Records:** 30,000  
**Original columns:** 25  
**Target:** default payment next month

Target distribution:

- Non-default: 23,364 (77.88%)
- Default: 6,636 (22.12%)

The dataset contains demographic information, credit limits, repayment history, bill amounts and previous payment amounts.

## 3. Data Preprocessing

The preprocessing stage performs:

- Dataset loading and structural validation.
- Missing-value checks.
- Duplicate record checks.
- Median imputation for missing numerical feature values, if present.
- Removal of the customer ID identifier.
- Stratified training and testing split.

The resulting datasets contain 24,000 training records and 6,000 testing records.

The original dataset contained no missing values or duplicate records.

## 4. Exploratory Data Analysis

The EDA stage examines:

- Default and non-default distribution.
- Age distribution by default status.
- Default rate across credit limit groups.

The observed default rate was approximately 31.79% for customers with credit limits below ₹50,000 and 11.17% for customers with credit limits above ₹500,000.

These are descriptive observations and do not establish causation.

## 5. Weight of Evidence and Information Value

Weight of Evidence (WoE) is used to transform feature categories and numerical bins into log-ratio representations of non-default and default distributions.

Information Value (IV) measures the separation between the two target classes for each feature.

Numerical variables are grouped using training-data quantile bins. Categorical variables retain their category groupings.

Smoothing is applied to avoid undefined logarithms when a bin contains zero observations in one target class.

WoE mappings and bin boundaries are calculated using training data only and subsequently applied to testing data.

Important IV findings:

| Feature | Information Value |
|---|---:|
| PAY_0 | 0.8888 |
| PAY_2 | 0.5519 |
| PAY_3 | 0.4196 |
| PAY_4 | 0.3693 |
| PAY_5 | 0.3346 |
| PAY_6 | 0.2935 |
| LIMIT_BAL | 0.1712 |

PAY_0 and PAY_2 have high IV values and are retained for the baseline model, with their predictive strength flagged for further investigation.

## 6. Logistic Regression

A Logistic Regression classifier is trained using the WoE-transformed training dataset.

Model configuration:

- Algorithm: Logistic Regression
- Solver: lbfgs
- Maximum iterations: 2,000
- Class weighting: balanced
- Random state: 42
- Classification threshold: 0.50

The model is evaluated using the held-out testing dataset.

## 7. Model Evaluation

Verified baseline results:

| Metric | Result |
|---|---:|
| Accuracy | 76.62% |
| Precision | 47.61% |
| Recall | 57.05% |
| F1-score | 51.90% |
| ROC-AUC | 0.7658 |
| PR-AUC | 0.5351 |

Confusion matrix:

| | Predicted Non-default | Predicted Default |
|---|---:|---:|
| Actual Non-default | 3,840 | 833 |
| Actual Default | 570 | 757 |

The model identifies 757 of the 1,327 actual default cases in the test dataset.

## 8. Customer Credit Risk Scorecard

The scorecard converts model log-odds into an illustrative credit risk score.

Score calculation:

Score = 600 - 50 × Log Odds of Default

The resulting score is clipped to the range of 300 to 850.

Risk categories:

- Low Risk: Predicted default risk below 15%.
- Medium Risk: Predicted default risk from 15% to below 35%.
- High Risk: Predicted default risk of 35% or higher.

Customer references are anonymized testing-record references.

## 9. Actual Risk Category Validation

The customer-level scorecard was compared against actual testing outcomes.

| Risk Category | Customers | Actual Defaults | Actual Default Rate |
|---|---:|---:|---:|
| Low | 43 | 3 | 6.98% |
| Medium | 2,560 | 232 | 9.06% |
| High | 3,397 | 1,092 | 32.15% |

The observed default rate increases across the risk categories.

The model classification threshold of 50% is separate from the scorecard's 35% High Risk threshold. Therefore, High Risk classification does not necessarily imply a predicted default label of 1.

## 10. Limitations

- The dataset is historical and does not represent FinCore Technologies' actual customers.
- The financial company and its financial records are fictional.
- The model uses a single public credit dataset.
- Predicted probabilities have not been calibrated.
- Scorecard thresholds are illustrative.
- High IV values require further investigation.
- The model has not undergone independent validation or production testing.
- The scorecard must not be used as a standalone lending approval mechanism.

## 11. Future Enhancements

Potential improvements include:

- Probability calibration.
- Classification threshold optimization.
- Additional model comparison.
- Population Stability Index monitoring.
- Model explainability and fairness analysis.
- Integration with a live financial reporting dashboard.

## 12. Conclusion

The credit risk module successfully implements an end-to-end baseline workflow covering preprocessing, EDA, WoE/IV analysis, Logistic Regression, evaluation and customer-level scorecard generation.

The pipeline has been executed and validated on 6,000 held-out testing records. It provides a functional foundation for credit risk reporting and future enhancements within the DA-04 Financial Analytics and Risk Reporting System.
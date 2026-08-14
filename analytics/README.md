# Module 2 — Analytics

This module covers the complete analytics workflow using the Titanic dataset, starting from data exploration and cleaning and continuing to classification and regression.

## Files

- `01_eda.ipynb` — Data loading, profiling, cleaning, analysis, and visualizations
- `02_modeling.ipynb` — Classification, imbalance handling, tuning, regression, and final model
- `titanic.csv` — Offline copy of the dataset used by the notebooks
- `best_model_pipeline.joblib` — Saved preprocessing and final Decision Tree pipeline

## Dataset

The Titanic dataset was loaded using Seaborn's built-in dataset loader. After loading, it was saved as `titanic.csv` so the modeling notebook can continue using the same dataset without loading it again.

## Data Cleaning

The missing values were checked column by column and handled based on the percentage of missing data.

- `age` was handled using median imputation.
- `embarked` was handled using the most frequent value.
- `deck` had a very high percentage of missing values, so it was not used as a modeling feature.
- Other unnecessary or duplicate columns were excluded from the modeling features.

For the modeling stage, preprocessing was performed after the train/test split. Numerical features were median-imputed and standardized, while categorical features were filled using the most frequent value and one-hot encoded.

## Exploratory Data Analysis

The EDA includes:

- Dataset shape and information
- Missing-value analysis
- Age and fare distributions
- IQR-based outlier analysis
- Fare mean, median, and mode
- Survival rates by sex and passenger class
- Correlation analysis
- Multivariate visualizations
- Standardization check for age and fare

The analysis showed noticeable differences in survival across sex and passenger class. Fare also showed a right-skewed distribution, with some high-value observations.

## Classification

Three classification models were trained using the same stratified train/test split:

1. Logistic Regression
2. Decision Tree
3. Random Forest

The models were evaluated using accuracy, precision, recall, F1 score, confusion matrices, and ROC-AUC.

The Decision Tree achieved the highest F1 score among the tested classifiers and was selected as the final model.

## Class Imbalance

Three approaches were compared using Logistic Regression:

- Baseline
- `class_weight="balanced"`
- SMOTE

SMOTE was applied only to the training data to avoid information leakage into the test set.

## Hyperparameter Tuning

Random Forest hyperparameters were tuned using `GridSearchCV`.

The parameters searched were:

- `n_estimators`
- `max_depth`
- `max_features`

An out-of-bag score was also reported using `oob_score=True`.

## Regression

A multivariate Linear Regression model was used to predict `fare` using passenger information.

The model was evaluated using:

- MAE
- RMSE
- R²
- Adjusted R²

A residual plot was also used to check for heteroscedasticity.

## Final Model

The Decision Tree was selected as the final classification model because it achieved the highest F1 score among the tested classifiers.

The complete pipeline, including preprocessing and the trained model, was saved using `joblib`. It was then reloaded and tested on raw passenger data to confirm that the complete pipeline works end to end.

## How to Run

Install the required packages:

```bash
pip install pandas numpy seaborn matplotlib scikit-learn imbalanced-learn joblib
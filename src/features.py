from __future__ import annotations

from typing import List, Tuple

import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler, FunctionTransformer


def infer_columns(X: pd.DataFrame) -> Tuple[List[str], List[str]]:
    '''Détecte colonnes numériques vs catégorielles.'''
    numeric_cols = [c for c in X.columns if pd.api.types.is_numeric_dtype(X[c])]
    cat_cols = [c for c in X.columns if c not in numeric_cols]
    return numeric_cols, cat_cols


def clip_outliers(X):
    '''Clip outliers using IQR method.'''
    if isinstance(X, pd.DataFrame):
        X = X.copy()
        for col in X.columns:
            Q1 = X[col].quantile(0.25)
            Q3 = X[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            X[col] = X[col].clip(lower_bound, upper_bound)
        return X
    else:
        # Handle numpy arrays
        return np.clip(X, X.min(axis=0) * 0.95, X.max(axis=0) * 1.05)


def build_preprocessor(X: pd.DataFrame) -> ColumnTransformer:
    '''
    Prétraitement "propre" (correspond à l'exercice feature/preprocessing) :
    - numériques: imputation médiane + clipping + standardisation
    - catégorielles: imputation + one-hot
    '''
    numeric_cols, cat_cols = infer_columns(X)

    num_pipe = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("clipper", FunctionTransformer(clip_outliers, validate=False)),
        ("scaler", StandardScaler()),
    ])

    cat_pipe = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("ohe", OneHotEncoder(handle_unknown="ignore")),
    ])

    return ColumnTransformer(
        transformers=[
            ("num", num_pipe, numeric_cols),
            ("cat", cat_pipe, cat_cols),
        ],
        remainder="drop",
        sparse_threshold=0.0,
    )

# UIDAI_1705
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"

RAW_BIOMETRIC_DIR = DATA_DIR / "raw" / "api_data_aadhar_biometric"
RAW_DEMOGRAPHIC_DIR = DATA_DIR / "raw" / "api_data_aadhar_demographic"
RAW_ENROLMENT_DIR = DATA_DIR / "raw" / "api_data_aadhar_enrolment"

CLEANED_DATA_DIR = DATA_DIR / "cleaned"

BIOMETRIC_FILE = CLEANED_DATA_DIR / "biometric_cleaned.csv"
DEMOGRAPHIC_FILE = CLEANED_DATA_DIR / "demographic_cleaned.csv"
ENROLMENT_FILE = CLEANED_DATA_DIR / "enrolment_cleaned.csv"

BIOMETRIC_DIR = RAW_BIOMETRIC_DIR
DEMOGRAPHIC_DIR = RAW_DEMOGRAPHIC_DIR
ENROLMENT_DIR = RAW_ENROLMENT_DIR

DOCS_DIR = BASE_DIR / "docs"

CACHE_DIR = BASE_DIR / "backend" / ".cache"
CACHE_DIR.mkdir(exist_ok=True)

CAPACITY_PER_STAFF = 50
COST_PER_STAFF = 2000.0
SERVICE_LEVEL_TARGET = 0.95

LGB_PARAMS = {
    'objective': 'regression',
    'metric': 'rmse',
    'boosting_type': 'gbdt',
    'linear_tree': True,
    'num_leaves': 31,
    'learning_rate': 0.05,
    'feature_fraction': 0.8,
    'bagging_fraction': 0.8,
    'bagging_freq': 5,
    'verbose': -1,
    'seed': 42
}

ANOMALY_CONTAMINATION = 0.05

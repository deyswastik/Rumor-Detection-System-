# ============================================================
# RUMOR DETECTION SYSTEM - MODEL TRAINING
# Mac-compatible version
# ============================================================

import sys
import joblib
import pandas as pd

from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import SVC


# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "dataset" / "rumor_dataset.csv"
MODEL_DIR = BASE_DIR / "model"

SVM_MODEL_PATH = MODEL_DIR / "svm_model.pkl"
TFIDF_MODEL_PATH = MODEL_DIR / "tfidf_model.pkl"


print("=" * 60)
print("RUMOR DETECTION SYSTEM - MODEL TRAINING")
print("=" * 60)

print("\nProject folder:")
print(BASE_DIR)

print("\nDataset:")
print(DATASET_PATH)


# ============================================================
# CHECK DATASET
# ============================================================

if not DATASET_PATH.exists():
    print("\nERROR: Dataset not found!")
    print(DATASET_PATH)
    sys.exit(1)


# ============================================================
# LOAD DATASET
# ============================================================

try:
    df = pd.read_csv(DATASET_PATH)
except Exception as e:
    print("\nERROR while reading dataset:")
    print(e)
    sys.exit(1)


print("\nDataset loaded successfully.")
print("Rows:", len(df))
print("Columns:", list(df.columns))


# ============================================================
# CHECK REQUIRED COLUMNS
# ============================================================

if "post" not in df.columns:
    print("\nERROR: 'post' column not found.")
    sys.exit(1)

if "label" not in df.columns:
    print("\nERROR: 'label' column not found.")
    sys.exit(1)


# ============================================================
# PREPARE DATA
# ============================================================

df = df.dropna(subset=["post", "label"])

df["post"] = df["post"].astype(str).str.strip()
df["label"] = df["label"].astype(str).str.strip().str.lower()

df = df[df["post"] != ""]

if len(df) < 2:
    print("\nERROR: Not enough training data.")
    sys.exit(1)


X = df["post"]
y = df["label"]


print("\nTraining samples:", len(df))

print("\nLabel distribution:")
print(y.value_counts())


# ============================================================
# CHECK CLASSES
# ============================================================

if y.nunique() < 2:
    print("\nERROR: Dataset must contain at least two different labels.")
    sys.exit(1)


# ============================================================
# TF-IDF
# ============================================================

print("\nCreating TF-IDF vectorizer...")

vectorizer = TfidfVectorizer(
    lowercase=True,
    stop_words="english",
    ngram_range=(1, 2),
    max_features=10000,
    sublinear_tf=True
)

X_tfidf = vectorizer.fit_transform(X)

print("TF-IDF shape:", X_tfidf.shape)


# ============================================================
# TRAIN SVM
# ============================================================

print("\nTraining SVM model...")

model = SVC(
    kernel="linear",
    probability=True,
    class_weight="balanced",
    random_state=42
)

model.fit(X_tfidf, y)


# ============================================================
# CREATE MODEL DIRECTORY
# ============================================================

MODEL_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# SAVE MODELS
# ============================================================

joblib.dump(
    model,
    SVM_MODEL_PATH
)

joblib.dump(
    vectorizer,
    TFIDF_MODEL_PATH
)


# ============================================================
# VERIFY
# ============================================================

print("\n" + "=" * 60)
print("MODEL TRAINING COMPLETE")
print("=" * 60)

if SVM_MODEL_PATH.exists():
    print("\n✓ SVM model created:")
    print(SVM_MODEL_PATH)
else:
    print("\n✗ SVM model was not created.")

if TFIDF_MODEL_PATH.exists():
    print("\n✓ TF-IDF model created:")
    print(TFIDF_MODEL_PATH)
else:
    print("\n✗ TF-IDF model was not created.")


if SVM_MODEL_PATH.exists() and TFIDF_MODEL_PATH.exists():
    print("\nSUCCESS!")
    print("Your model files are ready.")
    print("\nNow run:")
    print("python app.py")
else:
    print("\nERROR: Required model files are missing.")
    sys.exit(1)

print("=" * 60)
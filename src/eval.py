import json
import os
from datetime import datetime

import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, precision_score

from config import CONFIG_PATH, load_config


def evaluate_model(config_path=CONFIG_PATH):
    print("Model evaluation in progress...")
    config = load_config(config_path)
    data_cfg = config["data"]
    model_cfg = config["model"]
    metrics_cfg = config["metrics"]

    X_test = pd.read_csv(data_cfg["x_test_path"])
    y_test = pd.read_csv(data_cfg["y_test_path"]).values.flatten()
    model = joblib.load(model_cfg["path"])

    predictions = model.predict(X_test)

    acc = accuracy_score(y_test, predictions)
    prec = precision_score(y_test, predictions, average=metrics_cfg["precision_average"])

    print(f"Accuracy: {acc:.4f}")
    print("\nClassification report:")
    print(classification_report(y_test, predictions))

    save_metrics(acc, prec, metrics_cfg["path"])

def save_metrics(acc, prec, filepath):
    metrics = {
        "accuracy": acc,
        "precision": prec,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    with open(filepath, "w") as f:
        json.dump(metrics, f, indent=4)
    print(f"Metrics saved to {filepath}")

if __name__ == "__main__":
    evaluate_model()

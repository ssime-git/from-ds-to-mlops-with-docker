import os

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

from config import CONFIG_PATH, load_config


def train_model(config_path=CONFIG_PATH):
    print("Model training in progress...")
    config = load_config(config_path)
    data_cfg = config["data"]
    model_cfg = config["model"]

    X_train = pd.read_csv(data_cfg["x_train_path"])
    y_train = pd.read_csv(data_cfg["y_train_path"]).values.flatten()

    model = RandomForestClassifier(
        n_estimators=model_cfg["n_estimators"],
        random_state=model_cfg["random_state"],
    )
    model.fit(X_train, y_train)

    os.makedirs(os.path.dirname(model_cfg["path"]), exist_ok=True)
    joblib.dump(model, model_cfg["path"])
    print(f"Model trained and saved in {model_cfg['path']}")

if __name__ == "__main__":
    train_model()

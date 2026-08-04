import os

import pandas as pd
from sklearn.model_selection import train_test_split

from config import CONFIG_PATH, load_config


def process_data(config_path=CONFIG_PATH):
    print("Data processing in progress...")
    config = load_config(config_path)
    data_cfg = config["data"]
    split_cfg = config["split"]

    df = pd.read_csv(data_cfg["raw_path"])

    X = df.drop('target', axis=1)
    y = df['target']

    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=split_cfg["test_size"],
        random_state=split_cfg["random_state"],
    )

    os.makedirs(os.path.dirname(data_cfg["x_train_path"]), exist_ok=True)
    X_train.to_csv(data_cfg["x_train_path"], index=False)
    X_test.to_csv(data_cfg["x_test_path"], index=False)
    y_train.to_csv(data_cfg["y_train_path"], index=False)
    y_test.to_csv(data_cfg["y_test_path"], index=False)
    print("Data processing completed successfully.")

if __name__ == "__main__":
    process_data()

import os

import pandas as pd
from sklearn.datasets import load_iris

from config import CONFIG_PATH, load_config


def collect_data(config_path=CONFIG_PATH):
    print("Collection in progress...")
    config = load_config(config_path)
    raw_path = config["data"]["raw_path"]

    iris = load_iris()
    df = pd.DataFrame(iris.data, columns=iris.feature_names)
    df['target'] = iris.target

    os.makedirs(os.path.dirname(raw_path), exist_ok=True)
    df.to_csv(raw_path, index=False)
    print(f"Data collected successfully in {raw_path}")

if __name__ == "__main__":
    collect_data()

import argparse

from collect import collect_data
from config import CONFIG_PATH
from eval import evaluate_model
from processing import process_data
from train import train_model


def main(config_path=CONFIG_PATH):
    collect_data(config_path)
    process_data(config_path)
    train_model(config_path)
    evaluate_model(config_path)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run the full ML pipeline (collect -> process -> train -> eval)."
    )
    parser.add_argument("--config", type=str, default=CONFIG_PATH, help="Path to config.yaml")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    main(args.config)

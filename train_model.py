"""Train and evaluate the EchoFilter baseline classifier."""
from config import Config
from ml.classifier import train_and_save


if __name__ == "__main__":
    report = train_and_save(Config.TRAINING_DATA, Config.MODEL_PATH, Config.MODEL_METADATA_PATH)
    print(f"Saved model v{report['model_version']} with holdout accuracy {report['accuracy']:.2%}")

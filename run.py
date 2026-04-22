import argparse
import yaml
import numpy as np
import sys
import pandas as pd
import time
import json
import logging


def load_config(path):
    try:
        with open(path, "r") as f:
            config = yaml.safe_load(f)
    except Exception as e:
        raise ValueError(f"Error reading config: {e}")

    required_keys = ["seed", "window", "version"]
    for key in required_keys:
        if key not in config:
            raise ValueError(f"Missing config key: {key}")

    np.random.seed(config["seed"])
    return config


def load_data(path):
    try:
        df = pd.read_csv(path)
    except FileNotFoundError:
        raise ValueError("Input file not found")
    except Exception as e:
        raise ValueError(f"Invalid CSV format: {e}")

    if df.empty:
        raise ValueError("CSV file is empty")

    if "close" not in df.columns:
        raise ValueError("Missing required column: close")

    return df


def process_data(df, window):
    df["rolling_mean"] = df["close"].rolling(window=window).mean()
    df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)
    return df


def compute_metrics(df, config, start_time):
    valid_df = df.dropna()

    rows_processed = len(df)
    signal_rate = valid_df["signal"].mean()
    latency_ms = int((time.time() - start_time) * 1000)

    metrics = {
        "version": config["version"],
        "rows_processed": rows_processed,
        "metric": "signal_rate",
        "value": float(round(signal_rate, 4)),
        "latency_ms": latency_ms,
        "seed": config["seed"],
        "status": "success"
    }

    return metrics


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        filename=args.log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

    try:
        start_time = time.time()
        logging.info("Job started")

        config = load_config(args.config)
        logging.info(f"Config loaded: {config}")

        df = load_data(args.input)
        logging.info(f"Rows loaded: {len(df)}")

        df = process_data(df, config["window"])
        logging.info("Processed data (rolling mean + signal)")

        metrics = compute_metrics(df, config, start_time)
        logging.info(f"Metrics: {metrics}")

        # Write metrics.json
        with open(args.output, "w") as f:
            json.dump(metrics, f, indent=2)

        logging.info(f"Metrics saved to {args.output}")
        logging.info("Job completed successfully")

        # Print final metrics (required for Docker later)
        print(json.dumps(metrics, indent=2))

    except Exception as e:
        logging.error(f"Error: {e}")

        error_output = {
            "version": "v1",
            "status": "error",
            "error_message": str(e)
        }

        with open(args.output, "w") as f:
            json.dump(error_output, f, indent=2)

        print(json.dumps(error_output, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
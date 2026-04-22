# MLOps Task – Rolling Signal Pipeline

## Overview
This project implements a simple MLOps pipeline that:
- Loads configuration from YAML
- Processes time-series data
- Computes rolling mean and trading signal
- Outputs metrics with latency tracking
- Runs fully inside Docker

---

## Steps

1. Load config (seed, window, version)
2. Load dataset (CSV with `close` column)
3. Compute rolling mean
4. Generate signal:
   - 1 if close > rolling mean
   - 0 otherwise
5. Compute metrics:
   - rows_processed
   - signal_rate
   - latency

---

## Run (Local)

```bash
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
# From Data Science to MLOps with Docker

> The goal of this repository is to demonstrate the transition from a Data Science workflow to a cleaner MLOps workflow using Docker.

## Roadmap

1. Notebook → scripts
2. Scripts → container
3. Container → volumes
4. Single container → multiple containers

## 1. From Notebook to scripts ✅

Using Jupyter notebooks is fine for development, but it's not production-ready. The code in the notebook is not modular and it's hard to maintain and test.

![Bad architecture in one block](https://assets-datascientest.s3.eu-west-1.amazonaws.com/MLOPS/from_ds_to_mlops_with_docker/1_bad_architecture.png)

The code must be split into multiple scripts and is usually put in a `src` directory. Each script should have a single responsibility.

![Better architecture in scripts](https://assets-datascientest.s3.eu-west-1.amazonaws.com/MLOPS/from_ds_to_mlops_with_docker/2_scripts_architecture.png)

The pipeline is split into `src/collect.py` → `src/processing.py` → `src/train.py` → `src/eval.py`, orchestrated by `src/main.py`. Hardcoded paths and hyperparameters live in `config.yaml`, loaded via `src/config.py`.

### How to run

```bash
make run           # full pipeline (collect -> processing -> train -> eval)
make notebook       # interactive notebook (euporie)
make notebook-run   # notebook run non-interactively
make check          # ruff + mypy
```

## 2. From scripts to container 🔜

*Not yet implemented on this branch — see the `2_docker-one-container` branch.*

## 3. From container to volumes 🔜

*Not yet implemented on this branch — see the `3_docker-one-container-with-volume` branch.*

## 4. From a single container to multiple containers 🔜

*Not yet implemented on this branch — see the `4_docker-multi-container` branch.*

# From Data Science to MLOps with Docker

> The goal of this repository is to demonstrate the transition from a Data Science workflow to a cleaner MLOps workflow using Docker.

## Roadmap

1. Notebook → scripts
2. Scripts → container
3. Container → volumes
4. Single container → multiple containers

## 1. From Notebook to scripts ✅ (Done)

Using Jupyter notebooks is fine for development, but it's not production-ready. The code in the notebook is not modular and it's hard to maintain and test.

![Bad architecture in one block](https://assets-datascientest.s3.eu-west-1.amazonaws.com/MLOPS/from_ds_to_mlops_with_docker/1_bad_architecture.png)

The code must be split into multiple scripts and is usually put in a `src` directory. Each script should have a single responsibility.

![Better architecture in scripts](https://assets-datascientest.s3.eu-west-1.amazonaws.com/MLOPS/from_ds_to_mlops_with_docker/2_scripts_architecture.png)

The pipeline is split into `src/collect.py` → `src/processing.py` → `src/train.py` → `src/eval.py`, orchestrated by `src/main.py`. Hardcoded paths and hyperparameters live in `config.yaml`, loaded via `src/config.py`.

## 2. From scripts to container ✅ (Done)

At this step, the code is already looking better. It still needs to be put in a container to be run anywhere. This avoids problems linked to the environment or OS dependencies.

![One container architecture](https://assets-datascientest.s3.eu-west-1.amazonaws.com/MLOPS/from_ds_to_mlops_with_docker/3_docker_architecture.png)

Now, sharing the container is easy, and the code will run on any machine. However, the output of the script is just a file, that is, by default, not saved.

The build is a **multi-stage** Dockerfile using [`uv`](https://docs.astral.sh/uv/) to keep the image light: dependencies are resolved and installed in a `builder` stage, and only the resulting virtual environment is copied into the final image — no `uv` binary, no build cache, no lockfile metadata at runtime.

| Instruction | Code | Justification |
| :--- | :--- | :--- |
| **Builder base** | `FROM ghcr.io/astral-sh/uv:python3.11-bookworm-slim AS builder` | Official `uv` image, used only to resolve and install dependencies. |
| **Copy deps** | `COPY pyproject.toml uv.lock ./` | Copies only the dependency manifests first to leverage Docker layer caching. |
| **Install** | `RUN uv sync --frozen --no-dev` | Installs the locked, runtime-only dependencies (excludes dev tools like `ruff`/`mypy` and the `notebook` group). |
| **Final base** | `FROM python:3.11-slim` | Lightweight Debian-based Python image, without `uv` or build tooling. |
| **Copy venv** | `COPY --from=builder /app/.venv .venv` | Carries over only the resolved virtual environment from the builder stage. |
| **Copy code** | `COPY src ./src` + `COPY config.yaml .` | Copies just what's needed to run the pipeline — not the whole repo. |
| **Execution** | `CMD ["python", "src/main.py"]` | Runs the full pipeline via the single entry point. |

A `.dockerignore` keeps the build context small (excludes `.venv`, `.git`, `data`, `models`, `notebooks`, `__pycache__`).

## 3. From container to volumes ⬅️ (we are here)

Containers are ephemeral. Any data created inside is trapped within it and will be permanently lost if the container is deleted. Volumes allow us to persist this data on the host machine and share it between different containers.

![One container architecture with volumes](https://assets-datascientest.s3.eu-west-1.amazonaws.com/MLOPS/from_ds_to_mlops_with_docker/4_docker_with_volume_architecture_v2.png)

The Dockerfile now declares the two directories the pipeline writes to as volumes:

```Dockerfile
VOLUME ["/app/data", "/app/models"]
```

By default, Docker stores those volumes somewhere like `/var/lib/docker/volumes/...` on the host — not visible directly in the project folder. To make them land in `./data` and `./models` (visible in your editor), we use a `docker-compose.yml`:

```yaml
services:
  ml-pipeline:
    build: .
    volumes:
      - ./data:/app/data
      - ./models:/app/models
```

### How to run

```bash
make docker-build   # or: docker build -t iris-pipeline .
make docker-run     # anonymous volumes, not visible on the host

# same result as docker compose, but with plain docker run (-v host:container)
#docker run --rm --name iris-run \
#  -v "$(pwd)/data:/app/data" \
#  -v "$(pwd)/models:/app/models" \
#  iris-pipeline

# cleaner: docker-compose.yml wraps the same -v flags above
docker compose up
docker compose down
```

## 4. From a single container to multiple containers 🔜

*Not yet implemented on this branch — see the `4_docker-multi-container` branch.*

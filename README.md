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

## 2. From scripts to container ✅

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
| **Execution** | `CMD ["python", "src/main.py"]` | Default command when the image is run standalone (`make docker-run`). Overridden per-service by `docker-compose.yml` on this branch — see step 4. |

A `.dockerignore` keeps the build context small.

## 3. From container to volumes ✅

Containers are ephemeral. Any data created inside is trapped within it and will be permanently lost if the container is deleted. Volumes allow us to persist this data on the host machine and share it between different containers.

![One container architecture with volumes](https://assets-datascientest.s3.eu-west-1.amazonaws.com/MLOPS/from_ds_to_mlops_with_docker/4_docker_with_volume_architecture_v2.png)

On this branch, volumes are declared per-service in `docker-compose.yml` (see step 4 below) rather than globally in the `Dockerfile`, since each service only needs access to a subset of `./data`/`./models`.

## 4. From a single container to multiple containers ✅

This is completely satisfactory for a simple MLOps project. In a real-world, more complex scenario, modularity is key, and it is often preferable to have several containers instead of just one.

This allows for a greater degree of flexibility and scalability, as each container can be independently scaled and managed.

![Modular architecture](https://assets-datascientest.s3.eu-west-1.amazonaws.com/MLOPS/from_ds_to_mlops_with_docker/5_micro_services_architecture_v2.png)

To manage these multiple containers and their shared volumes without manual intervention, we use Docker Compose. It builds the same image once and starts one container per pipeline step, each running a single script via its own `command:`, sequenced with `depends_on: condition: service_completed_successfully`:

| Service | Task | Shared volumes |
| :--- | :--- | :--- |
| `collect` | Data ingestion | `./data` |
| `process` | Feature engineering | `./data` |
| `train` | Model fitting | `./data`, `./models` |
| `evaluate` | Performance metrics | `./data`, `./models` |

```yaml
services:
  collect:
    build: .
    image: iris-pipeline
    command: python src/collect.py
    volumes:
      - ./data:/app/data

  process:
    image: iris-pipeline
    command: python src/processing.py
    volumes:
      - ./data:/app/data
    depends_on:
      collect:
        condition: service_completed_successfully
  # ... train, evaluate follow the same pattern
```

### One shared image, not four

A common Docker best practice is to give each pipeline step its own, minimal image — a lightweight base shared by steps with light dependencies, and a heavier specialized image only for steps that actually need it (e.g. a GPU-enabled training image). We checked whether that applies here:

```bash
grep -E "^import|^from" src/collect.py src/processing.py src/train.py src/eval.py
```

Every single step imports `scikit-learn` (and `pandas`): `collect` needs `sklearn.datasets`, `process` needs `sklearn.model_selection`, `train`/`eval` need `sklearn.ensemble`/`sklearn.metrics`. There is no real dependency boundary between the steps in this pipeline — splitting into separate images would duplicate the same heavy dependencies (scikit-learn drags in numpy/scipy) in every image, for zero size benefit and more Dockerfiles to maintain.

So only `collect` declares `build: .`; the other three services reference the same `image: iris-pipeline` name without a `build:` key. Docker Compose builds it **once** (confirmed with `docker compose up --build`: a single `Building`/`Built` line, not four), and all four services run as containers from that one image. The architectural win of the multi-container setup here is **execution isolation and orchestration** (independent scaling, separate logs, `depends_on` sequencing) — not image size, since there's no dependency split to exploit.

> If a future step needed genuinely different dependencies (e.g. a `collect` step just doing an HTTP fetch, with no `scikit-learn` at all), *then* splitting into a light base image + a heavier specialized one would pay off.

### How to run

```bash
make compose-up     # or: docker compose up --build
make compose-down    # or: docker compose down
```

Each service's logs are prefixed with its name in the output (`collect-1`, `process-1`, `train-1`, `evaluate-1`), and they run strictly in order — `process` won't start until `collect` exits successfully, and so on.

> This architecture is overkill for a project this size, but the pattern is what lets you scale a single step independently (e.g. run several `collect` containers in parallel if you had several data sources).

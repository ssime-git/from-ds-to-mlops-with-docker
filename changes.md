# Branch: docker-one-container

The goal of this branch is to transition from a local Python environment to a **single-container monolithic architecture**. This container encapsulates the entire ML pipeline (collection, processing, training, and evaluation).

![One container architecture](https://assets-datascientest.s3.eu-west-1.amazonaws.com/MLOPS/from_ds_to_mlops_with_docker/3_docker_architecture.png)

The directory structure now looks like this:

![Files structure](https://assets-datascientest.s3.eu-west-1.amazonaws.com/MLOPS/from_ds_to_mlops_with_docker/docker-one-container.png)

> Notice that the jupyter notebook is shown as a file although it is in a folder. This is just to get a lighter display.

The changes were:

1. **Dockerization**: Added a `Dockerfile` to automate environment setup and execution.

2. **Optimization**: Added `.dockerignore` to keep the image lightweight. It prevents the local files (like __pycache__ or older models) from being copied to the image, which can slow down the build process and increase the image size.

## Dockerfile Breakdown

The build uses a **multi-stage** Dockerfile with [`uv`](https://docs.astral.sh/uv/) to keep the final image as small as possible: dependencies are resolved and installed in a `builder` stage, and only the resulting virtual environment is copied into the final image (no `uv` binary, no build cache, no lockfile metadata at runtime).

| Instruction | Code | Justification |
| :--- | :--- | :--- |
| **Builder base** | `FROM ghcr.io/astral-sh/uv:python3.11-bookworm-slim AS builder` | Official `uv` image, used only to resolve and install dependencies. |
| **Copy deps** | `COPY pyproject.toml uv.lock ./` | Copies only the dependency manifests first to leverage Docker layer caching. |
| **Install** | `RUN uv sync --frozen --no-dev` | Installs the locked, runtime-only dependencies (excludes dev tools like `ruff`/`mypy` and the `notebook` group). |
| **Final base** | `FROM python:3.11-slim` | Lightweight Debian-based Python image, without `uv` or build tooling. |
| **Copy venv** | `COPY --from=builder /app/.venv .venv` | Carries over only the resolved virtual environment from the builder stage. |
| **Copy code** | `COPY src ./src` + `COPY config.yaml .` | Copies just what's needed to run the pipeline — not the whole repo. |
| **Execution** | `CMD ["python", "src/main.py"]` | Runs the full pipeline (collect -> processing -> train -> eval) via the single entry point. |

## How to run

```bash
docker build -t iris-pipeline .
```

This builds the image.
> -t iris-pipeline : gives a name (tag) to the image.  
> . : indicates that the Dockerfile is in the current directory.

```bash
docker run --rm --name iris-run iris-pipeline
```

This runs the container.
> --rm : automatically removes the container when it stops.  
> --name iris-run : gives a name to the container.  
> iriss-pipeline : is the name of the image to run.

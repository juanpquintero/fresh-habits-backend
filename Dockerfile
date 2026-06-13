# Use the official Python 3.14 image with uv pre-installed
FROM ghcr.io/astral-sh/uv:python3.14-bookworm-slim

# Set working directory inside the container
WORKDIR /app

# Set environment variables:
# PYTHONDONTWRITEBYTECODE: Prevents Python from writing .pyc files to disc
# PYTHONUNBUFFERED: Prevents Python from buffering stdout and stderr
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PATH="/app/.venv/bin:$PATH"

# Copy dependency definition files
COPY pyproject.toml uv.lock /app/

# Install the project's dependencies using the uv cache to speed up builds.
# --no-install-project is used to skip installing the actual project package, just the dependencies.
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --no-dev

# Copy the rest of the application source code
COPY . /app

# Expose port 8000 for FastAPI
EXPOSE 8000

# Default command to run the application (in development, this is overridden in docker-compose.yml with --reload)
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]

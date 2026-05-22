ARG PYTHON_VERSION=3.14
ARG NODE_VERSION=22

#
# Stage 1: build the SPA
#
FROM node:${NODE_VERSION}-slim AS web-build

WORKDIR /web

COPY web/package.json web/package-lock.json* ./
RUN if [ -f package-lock.json ]; then npm ci; else npm install; fi

COPY web/ ./
# Output goes to /web/dist (relative override) instead of ../app/static/dist
# because the Python source isn't present in this stage.
RUN npx vite build --outDir dist --emptyOutDir

#
# Stage 2: Python runtime
#
FROM python:${PYTHON_VERSION}-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV UV_CACHE_DIR=/tmp/uv-cache
ENV UV_LINK_MODE=copy

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        curl \
        ca-certificates \
        build-essential \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock* ./

RUN if [ -f uv.lock ]; then uv sync --frozen; else uv sync; fi

COPY . .

# Drop in the built SPA from stage 1. Overrides anything baked into the
# source copy above.
COPY --from=web-build /web/dist /app/app/static/dist

CMD ["uv", "run", "flask", "run", "--host=0.0.0.0", "--port=8080"]

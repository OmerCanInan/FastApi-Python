# 1) Temel imaj: içinde Python 3.12 ve uv hazır gelen küçük bir Linux
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

# 2) Ortam ayarları
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/cache/huggingface \
    PATH="/app/.venv/bin:$PATH"

# 3) Container içinde çalışacağımız klasör
WORKDIR /app

# 4) Önce SADECE bağımlılıkları kur
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --frozen --no-install-project --no-dev

# 5) Sonra proje kodunu kopyala ve projeyi kur
COPY . .
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

# 6) Uygulamanın dinlediği port
EXPOSE 8000

# 7) Container açılınca çalışacak komut
CMD ["uvicorn", "content_creator.main:app", "--host", "0.0.0.0", "--port", "8000"]
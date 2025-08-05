FROM python:3.10-slim

WORKDIR /app

# Install curl and build tools for Python packages
RUN apt-get update && apt-get install -y \
    curl build-essential gcc \
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.cargo/bin:$PATH"

# Copy project files
COPY pyproject.toml uv.lock ./

# Install dependencies using uv + uv.lock
RUN uv pip install --system --no-deps .

# Copy source code
COPY . .

EXPOSE 8060 8501

CMD ["python", "test_main.py"]

# Use a base image with Python, Node, and compilers
FROM ubuntu:22.04

# Prevent interactive prompts during build
ENV DEBIAN_FRONTEND=noninteractive

# 1. Install system dependencies (Python, Node, Go, Rust, SQLite)
RUN apt-get update && apt-get install -y \
    python3 python3-pip python3-venv \
    nodejs npm \
    golang-go \
    curl build-essential \
    sqlite3 \
    && rm -rf /var/lib/apt/lists/*

# Install Rust (via rustup)
RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
ENV PATH="/root/.cargo/bin:${PATH}"

# 2. Set working directory
WORKDIR /app

# 3. Copy the entire project
COPY . /app/

# 4. Setup Python environment
RUN python3 -m venv .venv && \
    ./.venv/bin/pip install --upgrade pip && \
    ./.venv/bin/pip install web3 flask requests typer rich jinja2 pydantic pyyaml pytest

# 5. Build Go Binary
RUN cd go/scanner && go build -o scanner .

# 6. Build Rust Binary
RUN cd rust/parser && cargo build --release && cp target/release/parser ./parser

# 7. Make the entry point executable
RUN chmod +x /app/bin/secplat

# 8. Set the entry point
ENTRYPOINT ["/app/bin/secplat"]

# The recipe for the notes server's container: Python, uv, our packages and our code.
FROM ghcr.io/astral-sh/uv:python3.13-trixie-slim
WORKDIR /app

# First the packages, straight from the lock file.
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-install-project --no-dev

# Then our code and the sample notes.
COPY notes_server.py notes_online.py ./
COPY notes ./notes

CMD ["uv", "run", "--no-sync", "notes_server.py", "--online"]

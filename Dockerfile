FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml README.md ./
COPY ghostrig/ ./ghostrig/

RUN pip install --no-cache-dir . && \
    useradd --create-home --shell /bin/bash gamer

USER gamer

ENTRYPOINT ["ghostrig"]
CMD ["--demo"]

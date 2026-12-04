FROM python:3.12-slim

WORKDIR /app

# Install dependencies first so this layer is cached when only code changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY sample ./sample

# Run as an unprivileged user: a compromised app gets no root inside the container.
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000
# exec: gunicorn replaces the shell, so it receives stop signals.
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT:-8000} --workers 2 --timeout 90 'app:create_app()'"]

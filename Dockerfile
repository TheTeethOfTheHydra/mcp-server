FROM python:3.13-slim-bookworm

# Install necessary tools
RUN apt-get update && apt-get install -y --no-install-recommends curl unzip jq
RUN pip install fastmcp

WORKDIR /app
COPY src /app

EXPOSE 8000

CMD ["python", "main.py"]

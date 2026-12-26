FROM python:3.12-slim

WORKDIR /app

# Copy repository files into the container
COPY . .

EXPOSE 8000

CMD ["python", "server.py"]

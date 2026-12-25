# Base image: replace with your project's runtime (e.g., python:3.12-slim, node:22-alpine) once you add code.
FROM alpine:3.20

WORKDIR /app

# Copy repository files into the container
COPY . .

# Placeholder command so the container stays running until an application entrypoint is added.
# Replace this with your actual app start command (e.g., ["python", "main.py"] or ["npm", "start"]).
CMD ["sh", "-c", "echo 'AutoVision container is running.' && tail -f /dev/null"]

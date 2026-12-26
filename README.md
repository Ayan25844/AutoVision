# AutoVision

## Driver-facing research prototype

[index.html](index.html) is a dependency-free manual simulation. It has no live sensors, maps, LLM, calibrated accident probability or vehicle control. It is not a brake diagnosis or a source of legal speed limits. Do not use it while driving. The default values are hypothetical.

Open index.html in a browser, expand **Try the simulation** and submit examples. Brake history is stored in that browser only. To run online, use a static host such as GitHub Pages; the GitHub file view does not execute the page.

## Legacy Docker placeholder (does not serve the simulation)

Make sure Docker Desktop is running, then from the repository root run:

```bash
docker compose up -d
```

### Common Commands

- **Rebuild and start** (recommended after pulling new changes from GitHub):
  ```bash
  docker compose up -d --build
  ```
- **View container logs:**
  ```bash
  docker compose logs -f
  ```
- **Open a shell inside the running container:**
  ```bash
  docker compose exec app sh
  ```
- **Stop and remove the container:**
  ```bash
  docker compose down
  ```

## Customizing for Your Stack

- Update `Dockerfile` to use your runtime base image (e.g., `python:3.12-slim`, `node:22-alpine`), install dependencies, and set your application `CMD`.
- Update `compose.yaml` to expose `ports`, add `env_file`, or add additional services (such as a database or cache) as needed.

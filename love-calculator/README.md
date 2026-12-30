# Love Calculator (Docker assignment)

**Docker Hub repository:** https://hub.docker.com/r/olalamla/love-calculator
**GitHub repository:** https://github.com/olalamla/docker-assignment

## What the application does

A small Flask web app. You enter two names and it shows a love percentage from 0 to 100.
The score is repeatable: the same two names always give the same score, in either order.
The last 10 calculations are saved in a Redis database and shown on the page.

## Project structure

```
love-calculator/
├── app.py               Flask application
├── requirements.txt     Python packages (flask, redis)
├── Dockerfile           how the web image is built
├── compose.yaml         the two services, the network and the volume
├── README.md
└── screenshots/         proof that each task was completed
```

## How to build and run it

Build the image and run it with plain Docker (the app needs Redis, so Compose below is the easier way):

```bash
docker build -t olalamla/love-calculator:1.0 .
docker images
```

Push it to Docker Hub:

```bash
docker login
docker push olalamla/love-calculator:1.0
```

## How to start the application using Docker Compose

```bash
docker compose up -d --build
docker compose ps
```

Then open http://localhost:8000. To stop it, run `docker compose down`
(add `-v` only if you also want to delete the saved data).

## How the Docker volume works

Redis keeps its data inside its container, and a container's own filesystem is thrown away
when the container is removed. To keep the data, `compose.yaml` creates a **named volume**
called `lovedata` and mounts it at `/data`, the folder where Redis writes its files.
Redis is started with `--appendonly yes`, so every change is written to disk there.

Test it: calculate a few names, run `docker compose down`, then `docker compose up -d`.
The history is still on the page, because the volume survived. Inspect it with:

```bash
docker volume ls
docker volume inspect love-calculator_lovedata
```

## How the containers communicate

Both services are attached to a user-defined network called `lovenet`. On a user-defined
network, Docker provides DNS, so containers can reach each other by **service name**.
The web container connects to Redis at the hostname `redis` (set with `REDIS_HOST=redis`),
on Redis's internal port 6379. Only the web service publishes a port to the host (`8000:8000`).
Redis has no published port, so it can only be reached from inside the network.

```bash
docker network ls
docker network inspect love-calculator_lovenet
```

## Screenshots

| File | Shows |
|---|---|
| `screenshots/docker-images.png` | the built image in `docker images` |
| `screenshots/dockerhub-repository.png` | the public repository on Docker Hub |
| `screenshots/docker-volumes.png` | the `lovedata` volume |
| `screenshots/docker-network.png` | the `lovenet` network |
| `screenshots/docker-compose.png` | `docker compose ps` with both containers running |

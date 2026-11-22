# SKYLAR in Docker and Kubernetes

Compact, verified commands for the API image, the local Compose stack and Docker
Desktop's built-in Kubernetes cluster.

| Check | Result |
|---|---|
| Image | `skylar-api:local`, Alpine runtime, non-root UID 10001 |
| Image size | ~178 MB (`docker images skylar-api:local`) |
| Docker Scout | **0 critical**, 2 high, 5 medium (`docker scout quickview`) |
| Compose | API + PostgreSQL healthy, all log lines JSON, read-only root filesystem |
| Tests | `uv run python scripts/tasks.py check` |

## 1. Build and scan

```bash
docker build -t skylar-api:local --build-arg SKYLAR_BUILD_SHA=$(git rev-parse --short HEAD) .
docker scout quickview skylar-api:local
docker scout cves skylar-api:local --only-severity critical   # expect: 0
```

The runtime stage refreshes Alpine's packages (`apk upgrade`) because the
`python:3.12-alpine` base still pins `zlib 1.3.2-r1` (CVE-2026-4738). That one
upgrade is what moves the image from 1 critical to 0.

## 2. Tag and push to Docker Hub

```bash
export DOCKERHUB_USER=<your-dockerhub-username>
docker login
docker tag skylar-api:local "$DOCKERHUB_USER/skylar-api:0.1.0"
docker push "$DOCKERHUB_USER/skylar-api:0.1.0"
```

## 3. Run locally with Compose

```bash
cp .env.example .env          # set SKYLAR_ACCESS_TOKEN (required)
docker compose up -d --build
docker compose ps             # api and db should say "healthy"
docker compose logs -f api    # one JSON object per line
docker compose down           # keeps the skylar-db volume
```

The API is at <http://127.0.0.1:8000>. Limits: API 1 CPU / 512 MB, PostgreSQL
0.5 CPU / 256 MB, logs rotated at 10 MB × 3. `read_only: true` plus a 64 MB
`/tmp` tmpfs means the container cannot write to its own filesystem.

## 4. Deploy on Docker Desktop Kubernetes

Turn the cluster on once: **Docker Desktop → Settings → Kubernetes → Enable
Kubernetes → Apply & restart**. `docker desktop kubernetes status` should then
say `running`. Stop Compose first, because both publish port 8000.

```bash
kubectl config use-context docker-desktop

# The token is a Secret, never a committed manifest.
kubectl create secret generic skylar-secrets \
  --from-literal=SKYLAR_ACCESS_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"

kubectl apply -f k8s/                    # configmap, pvc, deployment, service
kubectl rollout status deployment/skylar-api
kubectl get pods,svc,pvc
```

Verify:

```bash
TOKEN=$(kubectl get secret skylar-secrets -o jsonpath='{.data.SKYLAR_ACCESS_TOKEN}' | base64 -d)
curl -s -H "Authorization: Bearer $TOKEN" http://localhost:8000/health
kubectl logs -l app=skylar-api --tail=20     # JSON, same as Compose
kubectl exec deploy/skylar-api -- id          # uid=10001
```

Remove it:

```bash
kubectl delete -f k8s/
kubectl delete pvc skylar-data      # only if the chat history should go too
kubectl delete secret skylar-secrets
```

### What the manifests assume

- **One replica**, `Recreate`: the API is single-user and its rate limits live in
  process; the SQLite file sits on a `ReadWriteOnce` claim.
- **SQLite on the PVC** (`/data/skylar.db`) instead of a PostgreSQL pod, so the
  cluster stays one workload. Point `DATABASE_URL` in `k8s/configmap.yaml` at a
  real PostgreSQL if you prefer Compose's layout.
- **`imagePullPolicy: IfNotPresent`**, so the cluster runs the image built on
  this laptop without a registry round-trip.
- **Read-only root**, `runAsUser: 10001`, all capabilities dropped, `seccomp`
  RuntimeDefault. The init container chowns the volume once, because Docker
  Desktop's hostPath provisioner does not apply `fsGroup`.
- **Probes** call `/health` with the token from the environment, since that route
  is authenticated like every other data route.
- **Ollama** is reached at `host.docker.internal:11434`, the same way Compose
  does it.

### Verified on a temporary kind cluster

These manifests were applied to kind v0.34 (Kubernetes 1.34) with
`skylar-api:local` loaded via `kind load docker-image`:

- rollout finished, pod `1/1` Ready with 0 restarts and no `Unhealthy` events;
- the `own-data` init container exited 0 and `/data` ended up owned by `10001`;
- a real `llama3.2:1b` answer streamed through `host.docker.internal`, and the
  Q&A was stored in `/data/skylar.db`;
- deleting the pod recreated it with `/data/probe.txt` and the chat history
  intact, so the claim and the ownership fix both hold;
- the Service reached `/health` through `kubectl port-forward`, and
  `/app/workspace` was writable while `/app` stayed read-only.

Cluster-specific differences:

- **LoadBalancer external IP.** Docker Desktop publishes it on `localhost`;
  kind has no load-balancer implementation, so `EXTERNAL-IP` stays `<pending>`.
  On any non-Desktop cluster use
  `kubectl port-forward svc/skylar-api 8000:8000` instead.
- **`host.docker.internal`.** It resolves in kind here only because the kind
  nodes are Docker Desktop containers. A kind cluster on plain Linux (CI) has
  no such name, so point `OLLAMA_BASE_URL` in `k8s/configmap.yaml` at a reachable
  host there.
- **Storage.** kind provisions the claim with `rancher.io/local-path`, Docker
  Desktop with its hostPath provisioner. Neither applies `fsGroup`, which is
  exactly why the init container chowns the volume.

## 5. Docker MCP

`.agents/mcp.json` registers Docker's MCP gateway as one local server:

```json
{ "mcpServers": { "docker": { "command": "docker", "args": ["mcp", "gateway", "run"] } } }
```

Start Docker Desktop before the gateway so the Docker tools can reach the engine.

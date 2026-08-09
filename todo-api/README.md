# Todo App — Full Stack

A complete Todo application with a **Flask REST API** backend and a **React + Vite + Tailwind CSS** frontend, deployed to a local **k3s** Kubernetes cluster.

---

## Table of Contents

1. [Project Structure](#project-structure)
2. [Backend — Flask API](#backend--flask-api)
3. [Frontend — React + Vite](#frontend--react--vite)
4. [Deploy to k3s](#deploy-to-k3s)
5. [Start / Stop / Restart](#start--stop--restart)
6. [Useful Commands](#useful-commands)
7. [Troubleshooting](#troubleshooting)

---

## Project Structure

```
todo-api/
├── app.py                        # Flask entry point
├── config.py                     # App configuration
├── models.py                     # Todo model + Marshmallow schema
├── requirements.txt              # Python dependencies
├── nginx.conf                    # Nginx config for frontend (SPA routing)
├── Dockerfile.api                # Docker image for Flask API
├── Dockerfile.frontend           # Docker image for React frontend
├── .dockerignore                 # Files excluded from Docker builds
├── deploy.sh                     # Build images + deploy to k3s
├── routes/
│   └── todo_routes.py            # All CRUD endpoints
├── tests/
│   └── test_todos.py             # 20 tests covering all endpoints
├── frontend/
│   ├── package.json
│   ├── vite.config.js            # Vite config + API proxy
│   └── src/
│       ├── main.jsx              # React entry point
│       ├── App.jsx               # Router setup
│       ├── index.css             # Tailwind CSS v4
│       ├── api/
│       │   └── todos.js          # Fetch wrapper for all API calls
│       ├── context/
│       │   └── ThemeContext.jsx   # Dark mode with localStorage
│       ├── components/
│       │   ├── Layout.jsx        # Navbar + page content
│       │   ├── ThemeToggle.jsx   # Light/dark toggle button
│       │   ├── StatCard.jsx      # Dashboard metric card
│       │   └── TodoCard.jsx      # Todo item with edit/delete/toggle
│       └── pages/
│           ├── Dashboard.jsx     # Stats + quick-add + recent todos
│           └── TodoList.jsx      # Full CRUD with filter tabs
├── k8s/
│   ├── namespace.yaml            # todo-app namespace
│   ├── deployment-api.yaml       # Flask API deployment
│   ├── service-api.yaml          # Flask API ClusterIP service
│   ├── deployment-frontend.yaml  # Nginx deployment
│   ├── service-frontend.yaml     # Frontend ClusterIP service
│   └── ingress.yaml              # Traefik Ingress (routes /api → backend, / → frontend)
└── README.md                     # This file
```

---

## Backend — Flask API

### Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| `GET` | `/api/todos` | List all todos (use `?completed=true` to filter) |
| `GET` | `/api/todos/<id>` | Get a single todo |
| `POST` | `/api/todos` | Create a todo |
| `PUT` | `/api/todos/<id>` | Full update (all fields required) |
| `PATCH` | `/api/todos/<id>` | Partial update (only provided fields) |
| `PATCH` | `/api/todos/<id>/toggle` | Toggle completion status |
| `DELETE` | `/api/todos/<id>` | Delete a todo |

### Data Model

| Field | Type | Notes |
|-------|------|-------|
| `id` | integer | Auto-generated primary key |
| `title` | string (200) | **Required** |
| `description` | text | Optional |
| `completed` | boolean | Defaults to `false` |
| `created_at` | datetime | Auto-set on creation |
| `updated_at` | datetime | Auto-updated on modification |

### Run Locally (without Docker)

```bash
cd /opt/claude/todo-api

# Create virtual environment (one-time)
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Start the server
python app.py
```

The API will be available at `http://localhost:5000`.

### Run Tests

```bash
cd /opt/claude/todo-api
source venv/bin/activate
python -m pytest tests/ -v
```

---

## Frontend — React + Vite

### Run Locally (without Docker)

```bash
cd /opt/claude/todo-api/frontend

# Install dependencies (one-time)
npm install

# Start dev server
npm run dev
```

The frontend will be available at `http://localhost:5173` with the Vite dev server proxying `/api` requests to the Flask backend at `http://127.0.0.1:5000`.

> **Note:** The Flask API must be running on port 5000 for the frontend to work in development mode.

### Build for Production

```bash
cd /opt/claude/todo-api/frontend
npm run build
```

The output is written to `frontend/dist/`.

---

## Deploy to k3s

### Prerequisites

- k3s cluster installed and running
- Docker installed
- `kubectl` configured

### One-Command Deploy

```bash
cd /opt/claude/todo-api
sudo ./deploy.sh
```

This script:

1. **Builds** Docker images for both the API and frontend
2. **Loads** them into the k3s containerd image store
3. **Applies** all Kubernetes manifests from the `k8s/` directory
4. **Waits** for both deployments to be ready

### Manual Deploy (step by step)

```bash
cd /opt/claude/todo-api

# 1. Build images
docker build -f Dockerfile.api -t todo-api:latest .
docker build -f Dockerfile.frontend -t todo-frontend:latest .

# 2. Load into k3s
docker save todo-api:latest | sudo k3s ctr images import -
docker save todo-frontend:latest | sudo k3s ctr images import -

# 3. Apply manifests
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/

# 4. Wait for pods
kubectl -n todo-app wait --for=condition=Available --timeout=120s deployment/todo-api
kubectl -n todo-app wait --for=condition=Available --timeout=120s deployment/todo-frontend
```

### Access the Application

Once deployed, open **http://192.168.1.6** in your browser.

The Traefik Ingress routes:
- `/*` → React frontend (Nginx on port 80)
- `/api/*` → Flask API (Gunicorn on port 5000)

---

## Start / Stop / Restart

### Start the Application

The application starts automatically when you deploy it. If the pods are stopped or deleted, start them again with:

```bash
# Start deployments (if they exist but are scaled to 0)
kubectl -n todo-app scale deployment/todo-api --replicas=1
kubectl -n todo-app scale deployment/todo-frontend --replicas=1

# Or re-apply manifests (creates/updates everything)
kubectl apply -f /opt/claude/todo-api/k8s/
```

### Stop the Application

```bash
# Scale down to 0 replicas (pods are stopped but configs remain)
kubectl -n todo-app scale deployment/todo-api --replicas=0
kubectl -n todo-app scale deployment/todo-frontend --replicas=0

# Verify pods are terminated
kubectl -n todo-app get pods
```

### Restart the Application

```bash
# Quick restart (delete pods — deployments recreate them)
kubectl -n todo-app delete pod -l app=todo-api
kubectl -n todo-app delete pod -l app=todo-frontend

# Or rollout restart
kubectl -n todo-app rollout restart deployment/todo-api
kubectl -n todo-app rollout restart deployment/todo-frontend

# Wait for new pods
kubectl -n todo-app rollout status deployment/todo-api
kubectl -n todo-app rollout status deployment/todo-frontend
```

### Redeploy After Code Changes

```bash
cd /opt/claude/todo-api
sudo ./deploy.sh
```

This rebuilds the Docker images, reloads them into k3s, and updates the deployments.

### Delete Everything

```bash
# Remove the entire namespace (pods, services, ingress — all gone)
kubectl delete namespace todo-app

# Verify it's removed
kubectl get ns todo-app
```

---

## Useful Commands

### Kubernetes

```bash
# View pods
kubectl -n todo-app get pods

# View detailed pod info
kubectl -n todo-app get pods -o wide

# View logs
kubectl -n todo-app logs deployment/todo-api
kubectl -n todo-app logs deployment/todo-frontend

# Follow live logs
kubectl -n todo-app logs -f deployment/todo-api

# View services
kubectl -n todo-app get svc

# View ingress
kubectl -n todo-app get ingress

# Describe a pod (for debugging)
kubectl -n todo-app describe pod <pod-name>

# Exec into a running container
kubectl -n todo-app exec -it deployment/todo-api -- /bin/sh
kubectl -n todo-app exec -it deployment/todo-frontend -- /bin/sh

# View all resources in the namespace
kubectl -n todo-app get all
```

### API Testing

```bash
# Set the base URL (use the k3s node IP)
BASE="http://192.168.1.6"

# List todos
curl -s "$BASE/api/todos" | python3 -m json.tool

# Create a todo
curl -s -X POST "$BASE/api/todos" \
  -H "Content-Type: application/json" \
  -d '{"title": "My first todo", "description": "Something to do"}' | python3 -m json.tool

# Toggle completion
curl -s -X PATCH "$BASE/api/todos/1/toggle" | python3 -m json.tool

# Update a todo
curl -s -X PUT "$BASE/api/todos/1" \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated title", "description": "Updated description", "completed": true}' | python3 -m json.tool

# Partial update
curl -s -X PATCH "$BASE/api/todos/1" \
  -H "Content-Type: application/json" \
  -d '{"completed": false}' | python3 -m json.tool

# Delete a todo
curl -s -X DELETE "$BASE/api/todos/1" | python3 -m json.tool
```

---

## Troubleshooting

### Pods are not starting

```bash
# Check pod status
kubectl -n todo-app get pods

# Get detailed error info
kubectl -n todo-app describe pod <pod-name>

# Check logs
kubectl -n todo-app logs <pod-name>
```

### "ErrImageNeverPull" or "ImagePullBackOff"

The images are built locally and loaded into k3s containerd. If you see these errors:

```bash
# Rebuild and reload the images
cd /opt/claude/todo-api
docker build -f Dockerfile.api -t todo-api:latest .
docker build -f Dockerfile.frontend -t todo-frontend:latest .
docker save todo-api:latest | sudo k3s ctr images import -
docker save todo-frontend:latest | sudo k3s ctr images import -

# Restart the pods
kubectl -n todo-app delete pod -l app=todo-api
kubectl -n todo-app delete pod -l app=todo-frontend
```

### Cannot connect to http://192.168.1.6

```bash
# Check that the Ingress exists
kubectl -n todo-app get ingress

# Check Traefik is running
kubectl -n kube-system get pods -l app.kubernetes.io/name=traefik

# Check the Traefik service has an external IP
kubectl -n kube-system get svc traefik

# Verify the API works directly (bypass Ingress)
kubectl -n todo-app port-forward svc/todo-api 5000:5000
# Then curl http://localhost:5000/api/todos
```

### Frontend shows blank page or API calls fail

Open the browser developer console (F12) and check for network errors. The API calls are made to `/api/todos` — make sure the Ingress rule is routing `/api` correctly:

```bash
# Test the API through the Ingress
curl http://192.168.1.6/api/todos
```

### Docker build is slow

The first build downloads base images (Python 3.14-slim, Node 22-alpine, Nginx 1.27-alpine) which takes time. Subsequent builds are faster because the layers are cached. To force a clean rebuild:

```bash
docker build --no-cache -f Dockerfile.api -t todo-api:latest .
docker build --no-cache -f Dockerfile.frontend -t todo-frontend:latest .
```

---

## Configuration

### Backend (Environment Variables)

| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | `dev-secret-key-change-in-production` | Flask secret key |
| `DATABASE_URL` | `sqlite:///todos.db` | Database connection string |

### Frontend (Vite Config)

The Vite dev server proxies `/api` requests to `http://127.0.0.1:5000` (see `frontend/vite.config.js`). In production, the k3s Traefik Ingress handles this routing instead.

### Kubernetes (Resource Limits)

- **API**: Requests 64MB / 100m CPU, Limits 256MB / 500m CPU
- **Frontend**: Requests 32MB / 50m CPU, Limits 128MB / 200m CPU

Adjust these values in `k8s/deployment-api.yaml` and `k8s/deployment-frontend.yaml` if needed.
#!/usr/bin/env bash
set -euo pipefail

# ─────────────────────────────────────────────────────────────────
# Deploy Todo App to local k3s
# 1. Build Docker images
# 2. Load them into k3s containerd
# 3. Apply Kubernetes manifests
# ─────────────────────────────────────────────────────────────────

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "==> Step 1: Building Docker images..."

# Build Flask API image
docker build -f Dockerfile.api -t todo-api:latest .

# Build frontend image (multi-stage: node build → nginx)
docker build -f Dockerfile.frontend -t todo-frontend:latest .

echo ""
echo "==> Step 2: Loading images into k3s containerd..."

# Save and import each image so k3s can find them
docker save todo-api:latest | sudo k3s ctr images import -
docker save todo-frontend:latest | sudo k3s ctr images import -

echo ""
echo "==> Step 3: Applying Kubernetes manifests..."

kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/

echo ""
echo "==> Step 4: Waiting for deployments to be ready..."

kubectl -n todo-app wait --for=condition=Available --timeout=120s deployment/todo-api
kubectl -n todo-app wait --for=condition=Available --timeout=120s deployment/todo-frontend

echo ""
echo "==> All done!"
echo ""
echo "Your Todo App is deployed to k3s."
echo "Access it at: http://192.168.1.6"
echo ""
echo "Useful commands:"
echo "  kubectl -n todo-app get pods"
echo "  kubectl -n todo-app logs deployment/todo-api"
echo "  kubectl -n todo-app logs deployment/todo-frontend"
echo "  kubectl -n todo-app delete ingress/todo-app  # to remove the ingress"
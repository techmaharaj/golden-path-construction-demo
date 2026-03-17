#!/bin/bash
# Team Beta deployment - v4 FINAL (please use this one)
# don't ask about v1 v2 v3 v3-final v3-final-ACTUAL
APP=$1
IMAGE=${2:-nginx:latest}           # ❌ defaults to latest

kubectl create namespace team-beta 2>/dev/null || true

cat <<EOF | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ${APP}-Deployment          # ❌ capital D — invalid K8s resource name
  namespace: team-beta
  labels:
    App: $APP                      # ❌ capital A — won't match selector below
spec:
  replicas: 3                      # ❌ always 3, even in dev
  selector:
    matchLabels:
      app: $APP
  template:
    metadata:
      labels:
        app: $APP
    spec:
      containers:
      - name: $APP
        image: $IMAGE
        resources:
          limits:
            memory: "2Gi"          # ❌ 2GB for nginx?
            cpu: "2"               # ❌ 2 CPUs for nginx?
        livenessProbe:
          httpGet:
            path: /healthz         # ❌ nginx has no /healthz — will crash loop
            port: 80
          initialDelaySeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: ${APP}Svc                  # ❌ camelCase — not DNS-compatible
  namespace: team-beta
spec:
  selector:
    App: $APP                      # ❌ capital A — selects zero pods
  ports:
  - port: 80
EOF

echo "Deployed ${APP}. Service probably won't work. It never does."
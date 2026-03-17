#!/bin/bash
# Team Alpha deploy script
# "just push it" - Developer A

kubectl apply -f - <<EOF
apiVersion: apps/v1
kind: Deployment
metadata:
  name: myapp
spec:
  replicas: 1
  selector:
    matchLabels:
      app: myapp
  template:
    metadata:
      labels:
        app: myapp
    spec:
      containers:
      - name: myapp
        image: nginx:latest        # ❌ latest tag
        ports:
        - containerPort: 80
        # ❌ no resource limits
        # ❌ no health checks
        # ❌ no namespace
EOF

kubectl expose deployment myapp --port=80 --type=NodePort
echo "done. probably."
#!/bin/bash
# Standardized deploy script — same command, every team, every app
# Usage: ./deploy.sh <app-name> <image>
# Example: ./deploy.sh web-app nginx:1.21.6

set -e

APP_NAME=$1
IMAGE=$2
NAMESPACE="demo"

if [ -z "$APP_NAME" ] || [ -z "$IMAGE" ]; then
  echo "Usage: ./deploy.sh <app-name> <image>"
  echo "Example: ./deploy.sh web-app nginx:1.21.6"
  exit 1
fi

export APP_NAME IMAGE NAMESPACE
envsubst < template.yaml | kubectl apply -f -

echo "✅ Deployed $APP_NAME ($IMAGE) → namespace: $NAMESPACE"
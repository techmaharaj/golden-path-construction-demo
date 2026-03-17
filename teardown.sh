#!/bin/bash
set -e

echo "🧹 Tearing down golden-path-demo..."

# Remove Kubernetes resources
kubectl delete namespace demo --ignore-not-found=true
echo "  ✓ namespace demo deleted"

# Remove any generated manifest files from apps/
find apps/ -name "*.yaml" -not -name ".gitkeep" -delete 2>/dev/null || true
echo "  ✓ apps/ folder cleared"

# Remove venv
rm -rf venv
echo "  ✓ venv removed"

# Remove any generated manifests from phase directories
rm -f phase3-validate/generated-*.yaml
rm -f phase4-gitops/generated-*.yaml

echo ""
echo "✅ Teardown complete. Run ./setup.sh to start fresh."
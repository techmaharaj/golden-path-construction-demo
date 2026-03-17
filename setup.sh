#!/bin/bash
set -e

echo "🔧 Setting up Python venv..."
python3 -m venv venv
source venv/bin/activate
pip3 install --quiet -r requirements.txt
echo "✅ venv ready. Run: source venv/bin/activate"

echo "🔧 Setting up Kubernetes namespace..."
kubectl create namespace demo --dry-run=client -o yaml | kubectl apply -f -

echo ""
echo "✅ All done! Before running any Python scripts:"
echo "   source venv/bin/activate"
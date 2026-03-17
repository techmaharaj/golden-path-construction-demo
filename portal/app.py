#!/usr/bin/env python3
"""
Golden Path Portal — Flask backend
Backstage-style UI that triggers the same git push logic as phase4-gitops
"""
import os
import re
import subprocess
import yaml
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# ── Config ────────────────────────────────────────────────────────────────────

REPO_ROOT      = Path(__file__).parent.parent
APPS_DIR       = REPO_ROOT / "apps"
ARGOCD_URL     = "http://128.203.68.219/applications/argocd/golden-path-demo"
GITHUB_REPO    = "https://github.com/techmaharaj/golden-path-construction-demo"

ENV_DEFAULTS = {
    "dev":     {"replicas": 1, "mem_request": "64Mi",  "mem_limit": "128Mi", "cpu_request": "50m",  "cpu_limit": "100m"},
    "staging": {"replicas": 2, "mem_request": "128Mi", "mem_limit": "256Mi", "cpu_request": "100m", "cpu_limit": "200m"},
    "prod":    {"replicas": 3, "mem_request": "256Mi", "mem_limit": "512Mi", "cpu_request": "200m", "cpu_limit": "500m"},
}

TEMPLATE = """\
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {name}
  namespace: demo
  labels:
    app: {name}
    team: {team}
    environment: {environment}
    managed-by: platform-golden-path
spec:
  replicas: {replicas}
  selector:
    matchLabels:
      app: {name}
  template:
    metadata:
      labels:
        app: {name}
        team: {team}
        environment: {environment}
        managed-by: platform-golden-path
    spec:
      containers:
      - name: {name}
        image: {image}
        ports:
        - containerPort: 80
        resources:
          requests:
            memory: "{mem_request}"
            cpu: "{cpu_request}"
          limits:
            memory: "{mem_limit}"
            cpu: "{cpu_limit}"
        livenessProbe:
          httpGet:
            path: /
            port: 80
          initialDelaySeconds: 10
        readinessProbe:
          httpGet:
            path: /
            port: 80
          initialDelaySeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: {name}-service
  namespace: demo
  labels:
    app: {name}
    team: {team}
    managed-by: platform-golden-path
spec:
  selector:
    app: {name}
  ports:
  - port: 80
    targetPort: 80
"""

# ── Validation ────────────────────────────────────────────────────────────────

def validate(data):
    errors = []
    for field in ["name", "image", "team"]:
        if not data.get(field, "").strip():
            errors.append(f"'{field}' is required")
    name = data.get("name", "")
    if name and not re.match(r'^[a-z][a-z0-9-]*$', name):
        errors.append(f"App name must be lowercase and DNS-compatible (got: '{name}')")
    image = data.get("image", "")
    if image and (":latest" in image or ":" not in image):
        errors.append(f"Image must use a specific version tag, not ':latest' (got: '{image}')")
    env = data.get("environment", "dev")
    if env not in ENV_DEFAULTS:
        errors.append(f"Environment must be one of {list(ENV_DEFAULTS.keys())}")
    return errors

# ── Git push ──────────────────────────────────────────────────────────────────

def git_push(app_name, manifest):
    app_dir = APPS_DIR / app_name
    app_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = app_dir / "manifest.yaml"

    timestamped = manifest + f"\n# deployed: {datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')}\n"
    manifest_path.write_text(timestamped)

    cmds = [
        ["git", "add", str(manifest_path)],
        ["git", "commit", "-m", f"chore: deploy {app_name} via golden path portal"],
        ["git", "push"],
    ]

    for cmd in cmds:
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=str(REPO_ROOT))
        if cmd[1] == "commit" and result.returncode == 1 and "nothing to commit" in result.stdout:
            continue
        if result.returncode != 0:
            raise RuntimeError(f"Git command failed: {' '.join(cmd)}\n{result.stderr}")

    # Get the latest commit SHA for the GitHub link
    sha_result = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        capture_output=True, text=True, cwd=str(REPO_ROOT)
    )
    return sha_result.stdout.strip()

# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/deploy", methods=["POST"])
def deploy():
    data = request.get_json()

    errors = validate(data)
    if errors:
        return jsonify({"success": False, "errors": errors}), 400

    env     = data.get("environment", "dev")
    manifest = TEMPLATE.format(
        name=data["name"].strip(),
        image=data["image"].strip(),
        team=data["team"].strip(),
        environment=env,
        **ENV_DEFAULTS[env]
    )

    try:
        commit_sha = git_push(data["name"].strip(), manifest)
    except RuntimeError as e:
        return jsonify({"success": False, "errors": [str(e)]}), 500

    return jsonify({
        "success":    True,
        "app_name":   data["name"].strip(),
        "environment": env,
        "replicas":   ENV_DEFAULTS[env]["replicas"],
        "commit_sha": commit_sha,
        "commit_url": f"{GITHUB_REPO}/commit/{commit_sha}",
        "argocd_url": ARGOCD_URL,
        "manifest_url": f"{GITHUB_REPO}/blob/main/apps/{data['name'].strip()}/manifest.yaml",
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5100, debug=True)
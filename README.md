# Golden Path Construction Playbook

A practical demonstration of platform engineering maturity - showing the evolution from "Wild West" deployments to production-ready **Golden Paths**.

> **The core idea:** Golden Paths aren't about fancy UIs. They're about the same logic, wrapped in better interfaces at each maturity level. Every transition in this demo proves it.

---

## The Talk

**"Build Your Golden Path Construction Playbook: A Maturity-First Implementation Approach"**
- Conference: KubeCon + CloudNativeCon Europe 2026 
- Where: Hall 8, Room G 
- When: Monday March 23, 2026 13:55 - 14:20 CET
- RSVP: [Sched Link](https://sched.co/2DY6g)

---

## The Journey

```
Phase 1: Chaos          →   Every team, their own script, their own broken way
Phase 2: Standardize    →   One script, consistent output, every team
Phase 3: Validate       →   Config-driven, guardrails, bad inputs rejected
Phase 4: GitOps         →   Git is the source of truth, ArgoCD deploys
Portal:  Self-Service   →   Same logic, now any developer triggers it via a form
```

**The line that connects every transition:**
> *"The logic didn't change. The interface did."*

---

## Repository Structure

```
golden-path-construction-playbook/
│
├── README.md
├── DEMO.md                        ← on-stage cheat sheet
├── requirements.txt               ← Python dependencies
├── setup.sh                       ← one-time environment setup
├── teardown.sh                    ← clean everything up
├── .gitignore
│
├── phase1-chaos/
│   ├── team-alpha-deploy.sh       ← inline kubectl, no standards
│   └── team-beta-deploy.sh        ← YAML approach, different broken ways
│
├── phase2-standardize/
│   ├── deploy.sh                  ← parameterized script, uses template
│   └── template.yaml              ← the standard manifest (envsubst vars)
│
├── phase3-validate/
│   ├── golden-path.py             ← validates config, generates manifest, deploys
│   ├── app-config.yaml            ← good config (passes validation)
│   └── bad-config.yaml            ← bad config (fails — intentional demo effect)
│
├── phase4-gitops/
│   ├── golden-path-gitops.py      ← same as phase3 but git pushes to apps/
│   ├── app-config.yaml            ← same good config
│   └── argocd-app.yaml            ← one-time: registers repo with ArgoCD
│
├── apps/                          ← ArgoCD watches this folder
│   └── .gitkeep
│
└── portal/
    ├── backstage-template.yaml    ← Backstage Software Template (the form)
    └── README.md
```

---

## Prerequisites

- Docker Desktop with Kubernetes enabled (or any K8s cluster)
- `kubectl` configured and pointing at your cluster
- Python 3.8+
- `git` configured with push access to this repo (Phase 4 only)
- ArgoCD installed on the cluster (Phase 4 only)

---

## Quick Start

```bash
git clone https://github.com/techmaharaj/golden-path-construction-demo.git
cd golden-path-construction-playbook

# Set up venv and Kubernetes namespace
./setup.sh
source venv/bin/activate
```

---

## Phase 1: The Chaos

Two teams. Same goal — deploy an nginx app. Zero consistency.

```bash
# Show both scripts — the visual diff is the whole point
cat phase1-chaos/team-alpha-deploy.sh
cat phase1-chaos/team-beta-deploy.sh

# Team Alpha — runs, but no namespace, no limits, no labels
bash phase1-chaos/team-alpha-deploy.sh

# Team Beta — different approach, different problems
bash phase1-chaos/team-beta-deploy.sh web-app nginx:1.25

# See the mess
kubectl get pods
kubectl get deployment myapp -o yaml | grep -A5 "resources:"
# → empty. That's the point.

# Clean up before Phase 2
kubectl delete deployment myapp --ignore-not-found
kubectl delete service myapp --ignore-not-found
kubectl delete namespace team-beta --ignore-not-found
```

**What's wrong in Team Alpha's script:** `latest` tag, no resource limits, no health checks, no namespace — lands in `default`.

**What's wrong in Team Beta's script:** Capital letter in Deployment name (invalid), wrong health check path (`/healthz` on nginx), 2GB memory limit for a static web server, service selector mismatch.

---

## Phase 2: Standardize

One script. One template. Every team gets the same result.

```bash
cd phase2-standardize

cat deploy.sh        # parameterized, reads from template
cat template.yaml    # resource limits, health checks, consistent labels

./deploy.sh web-app nginx:1.25

# Now compare
kubectl get pods -n demo
kubectl get deployment web-app -n demo -o yaml | grep -A10 "resources:"
# → limits set, labels consistent, health checks present
```

**What changed:** Consistency. Every team runs the same command, gets the same manifest.
**What's still missing:** Nothing stops a developer passing `nginx:latest` or a bad name.

---

## Phase 3: Validate + Guardrails

Config-driven. Bad inputs are rejected before they touch the cluster.

```bash
cd ../phase3-validate
source ../venv/bin/activate

# Show the bad config — validation rejects it
cat bad-config.yaml
python3 golden-path.py bad-config.yaml
# → Validation FAILED: name must be lowercase, no 'latest' tag

# Show the good config — passes, generates manifest, deploys
cat app-config.yaml
python3 golden-path.py app-config.yaml
# → Validation passed! → manifest printed → kubectl apply

kubectl get pods -n demo

# Optional: hit it in the browser
kubectl port-forward service/web-app-service 8080:80 -n demo
# open http://localhost:8080
```

**What changed:** The platform enforces standards. Developers can't accidentally do it wrong.
**What's still missing:** Every developer runs `kubectl apply` directly. No audit trail.

---

## Phase 4: GitOps

Same validation. Same manifest. One change: Git is now the source of truth.

### One-time setup

```bash
# Register the repo with ArgoCD
kubectl apply -f phase4-gitops/argocd-app.yaml

# Access ArgoCD UI
kubectl port-forward svc/argocd-server -n argocd 8080:443
# open https://localhost:8080
```

### Demo run

```bash
cd ../phase4-gitops
source ../venv/bin/activate

python3 golden-path-gitops.py app-config.yaml
# → Validation passed
# → Written: apps/web-app/manifest.yaml
# → git add → git commit → git push
# → ArgoCD detects change and syncs automatically

# Switch to ArgoCD UI — watch OutOfSync → Syncing → Healthy
```

**What changed:** One line. `kubectl apply` → `git push`. ArgoCD does the rest.
**The audit trail:** Every deployment is a Git commit. Rollback = `git revert`.

---

## Portal: Self-Service (Backstage)

The same Git commit, now triggered by a form. Developers never touch YAML or the terminal.

The Backstage Software Template at `portal/backstage-template.yaml` presents a form with four fields — App Name, Image Tag, Team, Environment — and on submit commits to `apps/` exactly like `golden-path-gitops.py` does. ArgoCD picks it up identically.

---

## Maturity Model Mapping

| Phase | Maturity Level | Interfaces | Operations |
|---|---|---|---|
| 1 — Chaos | Provisional | Custom processes | By request |
| 2 — Standardize | Operational | Standard tooling | Centrally tracked |
| 3 — Validate | Scalable | Self-service solutions | Centrally enabled |
| 4 — GitOps | Scalable → Optimizing | Self-service + audit | Managed services |
| Portal | Optimizing | Integrated services | Managed services |

Full model: [CNCF Platform Engineering Maturity Model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/)

---

## Teardown

```bash
cd ..
./teardown.sh
```

Removes the `demo` namespace, clears `apps/`, and deletes the venv.

---

## Tech Stack

| Tool | Role |
|---|---|
| Kubernetes (Docker Desktop) | Runtime |
| Python 3 + venv | Phases 3 & 4 scripts |
| `pyyaml` | Config parsing |
| `gitpython` | Git operations in Phase 4 |
| ArgoCD | GitOps controller |
| Backstage | Developer portal (Phase 5) |

---

## About

Built for the talk **"Build Your Golden Path Construction Playbook"** at KubeCon Europe 2026.

**Atulpriya Sharma** 
Sr. Developer Advocate, Improving | CNCF Ambassador | Organizer - CNCF Platform Engineering Technical Community Group, Hyderabad Community

- LinkedIn: [Atulpriya Sharma](https://www.linkedin.com/in/atulpriyasharma/)
- Portfolio: [techmaharaj.in](https://techmaharaj.in)
- Twitter: [@TheTechMaharaj](https://twitter.com/TheTechMaharaj)
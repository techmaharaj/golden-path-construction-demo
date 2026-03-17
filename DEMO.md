# Demo Cheat Sheet — Golden Path Construction

## Setup (before going on stage)
```sh
./setup.sh
source venv/bin/activate      ← do this once per terminal session
```

## PHASE 1: The Chaos (show the problem)

**Show Team Alpha's script — no standards**

`cat phase1-chaos/team-alpha-deploy.sh`

**Show Team Beta's script — different broken approach**

`cat phase1-chaos/team-beta-deploy.sh`

_"Same goal. Same app. Zero consistency_

## PHASE 2: Standardize (same logic, consistent output)

**Show what changed**
```sh
cat phase2-standardize/deploy.sh
cat phase2-standardize/template.yaml
```

**Run it**
```sh
cd phase2-standardize
./deploy.sh web-app nginx:1.21.6
kubectl get pods -n demo
```

_One script. Every team. Same result._

## PHASE 3: Validate + Guardrails

**Show bad config failing first — this is the wow moment**
```sh
cd ../phase3-validate
python3 golden-path.py bad-config.yaml
```

**Now show good config passing**
```sh
python3 golden-path.py app-config.yaml
kubectl get pods -n demo
```

_"The platform enforces standards. Developers can't accidentally do it wrong."_

## PHASE 4: GitOps — same logic, Git becomes the source of truth

```sh
cd ../phase4-gitops
python3 golden-path-gitops.py app-config.yaml
```

Switch to ArgoCD UI — show it auto-syncing
_"We didn't run kubectl. Git did."_

## PORTAL: Show Backstage form → same Git commit → same ArgoCD sync
Open Backstage URL, fill the form, hit Create, switch to ArgoCD
_"Same logic. Now any developer can trigger it from a form."_
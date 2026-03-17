# Create the top-level files
touch README.md DEMO.md setup.sh

# Create phase1-chaos directory and files
mkdir -p phase1-chaos
touch phase1-chaos/team-alpha-deploy.sh
touch phase1-chaos/team-beta-deploy.sh

# Create phase2-standardize directory and files
mkdir -p phase2-standardize
touch phase2-standardize/deploy.sh
touch phase2-standardize/template.yaml

# Create phase3-validate directory and files
mkdir -p phase3-validate
touch phase3-validate/golden-path.py
touch phase3-validate/app-config.yaml
touch phase3-validate/bad-config.yaml

# Create phase4-gitops directory and files
mkdir -p phase4-gitops
touch phase4-gitops/golden-path-gitops.py
touch phase4-gitops/app-config.yaml
touch phase4-gitops/argocd-app.yaml

# Create apps directory and .gitkeep file
mkdir -p apps
touch apps/.gitkeep

# Create portal directory and files
mkdir -p portal
touch portal/backstage-template.yaml
touch portal/README.md
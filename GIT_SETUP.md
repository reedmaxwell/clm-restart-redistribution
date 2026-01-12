# Git Setup Instructions

This file contains the complete instructions for pushing this repository to GitHub.

## Repository Information

- **GitHub User**: reedmaxwell
- **Repository Name**: clm-restart-redistribution
- **SSH URL**: git@github.com:reedmaxwell/clm-restart-redistribution.git
- **HTTPS URL**: https://github.com/reedmaxwell/clm-restart-redistribution

## Step 1: Create GitHub Repository

1. Go to: https://github.com/new
2. Repository name: `clm-restart-redistribution`
3. Description: `Python tool for redistributing CLM restart files between different processor topologies in ParFlow simulations`
4. Visibility: **Public** (recommended)
5. **DO NOT** initialize with README, .gitignore, or license (already included)
6. Click "Create repository"

## Step 2: Initialize and Push

```bash
# Navigate to repository directory
cd /Users/reed/parflow/redist_CLM_restart/restart-redistribution-final_2/clm-restart-redistribution

# Initialize git repository
git init

# Add all files
git add .

# Verify what will be committed
git status

# Create initial commit
git commit -m "Initial release v1.0.0

- Python implementation of CLM restart redistribution tool
- Based on original Fortran code by Chen Yang (2019)
- Complete documentation and examples
- Validated against Fortran reference (bit-for-bit identical)
"

# Add remote using SSH
git remote add origin git@github.com:reedmaxwell/clm-restart-redistribution.git

# Verify remote
git remote -v

# Set main as default branch
git branch -M main

# Push to GitHub
git push -u origin main
```

## Step 3: Verify on GitHub

After pushing, visit:
- Repository: https://github.com/reedmaxwell/clm-restart-redistribution
- Issues: https://github.com/reedmaxwell/clm-restart-redistribution/issues
- Docs: https://github.com/reedmaxwell/clm-restart-redistribution/tree/main/docs

## Optional: Add Repository Topics

On GitHub, add these topics to help with discoverability:
- `parflow`
- `clm`
- `hydrology`
- `land-model`
- `restart-files`
- `redistribution`
- `python`
- `scientific-computing`

## Optional: Set Up GitHub Pages (for documentation)

If you want to host documentation via GitHub Pages:

1. Go to repository Settings → Pages
2. Source: Deploy from a branch
3. Branch: main
4. Folder: /docs
5. Save

## Files Updated with Your Repository URL

The following files have been updated with `github.com/reedmaxwell/clm-restart-redistribution`:

✅ README.md
  - Clone instructions
  - Citation URL

✅ setup.py
  - Project URL
  - Bug Tracker URL
  - Documentation URL
  - Source Code URL

✅ pyproject.toml
  - Homepage URL
  - Documentation URL
  - Repository URL
  - Bug Tracker URL

✅ CONTRIBUTING.md
  - Clone instructions
  - Upstream remote URL
  - Contributors page URL

## Troubleshooting

### SSH Key Issues

If you get "Permission denied (publickey)" error:

```bash
# Check if SSH key exists
ls -la ~/.ssh/

# Generate new SSH key if needed
ssh-keygen -t ed25519 -C "your_email@example.com"

# Start ssh-agent
eval "$(ssh-agent -s)"

# Add SSH key
ssh-add ~/.ssh/id_ed25519

# Copy public key to clipboard
cat ~/.ssh/id_ed25519.pub

# Add to GitHub: Settings → SSH and GPG keys → New SSH key
```

### If Repository Already Exists

If you've already created the repository with README or license:

```bash
# Pull first, then push
git pull origin main --allow-unrelated-histories
git push -u origin main
```

## Next Steps After Pushing

1. ✅ Verify all files are visible on GitHub
2. ✅ Check that README renders correctly
3. ✅ Add repository topics
4. ✅ Create first release (v1.0.0)
5. ✅ Consider setting up GitHub Actions for testing
6. ✅ Share with ParFlow community

## Creating a Release

After pushing, create an official release:

1. Go to: https://github.com/reedmaxwell/clm-restart-redistribution/releases/new
2. Tag: `v1.0.0`
3. Target: `main`
4. Title: `v1.0.0 - Initial Release`
5. Description: Use content from CHANGELOG.md
6. Publish release

## Contact

For questions about this repository setup, see CONTRIBUTING.md or open an issue.

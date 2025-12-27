# Connect to GitHub and Push Repository

## Option 1: Install GitHub CLI (Recommended)

### Install GitHub CLI

```bash
# Using snap (if available)
snap install gh

# Or using apt (requires sudo)
sudo apt install gh
```

### Authenticate with GitHub

```bash
# Login to GitHub
gh auth login

# Follow the prompts:
# 1. Choose "GitHub.com"
# 2. Choose "HTTPS" or "SSH" (HTTPS recommended)
# 3. Authenticate via web browser or token
```

### Create Repository and Push

```bash
cd /home/eduard/Documents/se-fashion-app

# Create repository and push in one command
gh repo create fashion-plm-system --public --source=. --remote=origin --push
```

## Option 2: Manual Git Push (No GitHub CLI)

### Step 1: Create Repository on GitHub

1. Go to https://github.com/new
2. Repository name: `fashion-plm-system`
3. Description: "Fashion Product Lifecycle Management System"
4. Choose **Public** or **Private**
5. **DO NOT** initialize with README, .gitignore, or license
6. Click **Create repository**

### Step 2: Configure Git Credentials (if not already done)

```bash
# Set your GitHub username (if different from current)
git config --global user.name "YOUR_GITHUB_USERNAME"

# Set your GitHub email
git config --global user.email "YOUR_EMAIL@example.com"
```

### Step 3: Add Remote and Push

```bash
cd /home/eduard/Documents/se-fashion-app

# Add remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/fashion-plm-system.git

# Push to GitHub
git push -u origin main
```

**Note:** You'll be prompted for your GitHub username and password/token:
- Username: Your GitHub username
- Password: Use a **Personal Access Token** (not your GitHub password)
  - Create token at: https://github.com/settings/tokens
  - Select scopes: `repo` (full control of private repositories)

## Option 3: Using SSH (If you have SSH keys set up)

```bash
cd /home/eduard/Documents/se-fashion-app

# Add SSH remote
git remote add origin git@github.com:YOUR_USERNAME/fashion-plm-system.git

# Push
git push -u origin main
```

## Verify Push

After pushing, check:
- https://github.com/YOUR_USERNAME/fashion-plm-system
- All files should be visible
- README.md should display correctly

## Current Git Configuration

Your current git config:
- Username: `eduard`
- Email: `punisher@sim-city.io`

If these match your GitHub account, you're ready to push!


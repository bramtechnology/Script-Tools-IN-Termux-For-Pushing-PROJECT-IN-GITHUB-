#Step ya Kwanza
Install git 

#hii Kwa ajiri ya Folder permission 
 termux-setup-storage
 
#weka Hii Command ya kuunda file jipya
 nano pushgithub.sh
 
 #UKitaka kufuta file la zamani
 = rm pushgithub.sh
 
#step ya pili weka code zako
Hizi bashi Script functionality 

#step ya tatu
save Kwa neno= CTRL + O ,then Enter ,then CTRL + X

#step ya nne
#Fanya Script Iwe executable weka Hii command: 
  chmod +x pushgithub.sh
  
#step ya Tano
#push code zako weka Hii command pia itakuuliza username na password 
 ./pushgithub.sh
 
#Example of how can choose my directory
/sdcard/Download/My-Project

#Finish






#!/bin/bash

# ===========================
# Termux Git Project Pusher
# ===========================

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# ===========================
# Configure Git credentials
# ===========================
echo -e "${BLUE}🔧 Configuring Git credentials...${NC}"
read -p "Ingiza GitHub username yako: " GIT_USER
read -p "Ingiza GitHub email yako: " GIT_EMAIL

# Validate input
if [[ -z "$GIT_USER" || -z "$GIT_EMAIL" ]]; then
    echo -e "${RED}❌ Username na email ni lazima${NC}"
    exit 1
fi

git config --global user.name "$GIT_USER"
git config --global user.email "$GIT_EMAIL"
git config --global credential.helper store
git config --global init.defaultBranch main
echo -e "${GREEN}✅ Git credentials configured${NC}"

# ===========================
# Function: validate project folder by language
# ===========================
validate_project_folder() {
    local FOLDER="$1"
    local LANG="$2"

    case "$LANG" in
        python)
            [[ -f "$FOLDER/manage.py" || -f "$FOLDER/requirements.txt" || -f "$FOLDER/setup.py" || $(find "$FOLDER" -maxdepth 2 -name "*.py" 2>/dev/null | head -1) ]] && return 0
            ;;
        php)
            [[ -f "$FOLDER/composer.json" || $(find "$FOLDER" -maxdepth 2 -name "*.php" 2>/dev/null | head -1) ]] && return 0
            ;;
        javascript)
            [[ -f "$FOLDER/package.json" || $(find "$FOLDER" -maxdepth 2 -name "*.js" 2>/dev/null | head -1) ]] && return 0
            ;;
        java)
            [[ -f "$FOLDER/pom.xml" || -f "$FOLDER/build.gradle" || $(find "$FOLDER" -maxdepth 2 -name "*.java" 2>/dev/null | head -1) ]] && return 0
            ;;
        c|cpp)
            [[ $(find "$FOLDER" -maxdepth 2 -name "*.c" -o -name "*.cpp" -o -name "*.h" 2>/dev/null | head -1) ]] && return 0
            ;;
        *)
            return 0
            ;;
    esac
    return 1
}

# ===========================
# Interactive nested folder picker
# ===========================
choose_folder() {
    local BASE_PATH="/sdcard"
    
    # Check if /sdcard exists, fallback to $HOME
    if [[ ! -d "$BASE_PATH" ]]; then
        BASE_PATH="$HOME"
        echo -e "${YELLOW}⚠️ /sdcard not found, using $HOME instead${NC}"
    fi

    while true; do
        echo
        echo -e "${BLUE}📂 Current path: $BASE_PATH${NC}"
        
        # Get directories
        local FOLDERS=()
        while IFS= read -r -d '' dir; do
            FOLDERS+=("$dir")
        done < <(find "$BASE_PATH" -maxdepth 1 -type d ! -path "$BASE_PATH" -print0 2>/dev/null | sort -z)

        if [[ ${#FOLDERS[@]} -eq 0 ]]; then
            echo -e "${YELLOW}No subdirectories found${NC}"
        else
            for i in "${!FOLDERS[@]}"; do
                echo "[$i] $(basename "${FOLDERS[$i]}")"
            done
        fi
        
        echo "[m] Manual path"
        echo "[s] Select current folder"
        echo "[..] Go up one level"

        read -p "Chagua folder number, 'm', 's', au '..': " CHOICE

        if [[ "$CHOICE" == "m" ]]; then
            read -p "Andika path kamili ya folder: " MANUAL_PATH
            MANUAL_PATH=$(echo "$MANUAL_PATH" | tr -d '\r\n')
            if [[ -d "$MANUAL_PATH" ]]; then
                PROJECT_PATH="$MANUAL_PATH"
                break
            else
                echo -e "${RED}❌ Folder haipo: $MANUAL_PATH${NC}"
            fi
        elif [[ "$CHOICE" == "s" ]]; then
            PROJECT_PATH="$BASE_PATH"
            break
        elif [[ "$CHOICE" == ".." ]]; then
            BASE_PATH=$(dirname "$BASE_PATH")
        elif [[ "$CHOICE" =~ ^[0-9]+$ ]] && [ "$CHOICE" -ge 0 ] && [ "$CHOICE" -lt ${#FOLDERS[@]} ]; then
            BASE_PATH="${FOLDERS[$CHOICE]}"
        else
            echo -e "${RED}❌ Chaguo si sahihi, jaribu tena.${NC}"
        fi
    done
}

# ===========================
# Pick folder
# ===========================
echo -e "${BLUE}📁 Selecting project folder...${NC}"
choose_folder

if [[ ! -d "$PROJECT_PATH" ]]; then
    echo -e "${RED}❌ Folder haipo: $PROJECT_PATH${NC}"
    exit 1
fi

cd "$PROJECT_PATH" || { echo -e "${RED}❌ Cannot access folder: $PROJECT_PATH${NC}"; exit 1; }
echo -e "${GREEN}✅ Working in: $(pwd)${NC}"

# ===========================
# Pick project language
# ===========================
echo
echo -e "${BLUE}🔤 Chagua project language:${NC}"
echo "[1] Python"
echo "[2] PHP"
echo "[3] JavaScript/Node.js"
echo "[4] Java"
echo "[5] C/C++"
echo "[6] Any/Other"
read -p "Chagua option (1-6): " LANG_OPTION

case "$LANG_OPTION" in
    1) LANG="python" ;;
    2) LANG="php" ;;
    3) LANG="javascript" ;;
    4) LANG="java" ;;
    5) LANG="c" ;;
    6) LANG="any" ;;
    *) LANG="any" ;;
esac

# Validate folder
if [[ "$LANG" != "any" ]] && ! validate_project_folder "$PROJECT_PATH" "$LANG"; then
    echo -e "${YELLOW}⚠️ Folder hii haionekani kama project ya $LANG, but continuing...${NC}"
fi

# ===========================
# Safe directory
# ===========================
git config --global --add safe.directory "$PROJECT_PATH"

# ===========================
# GitHub repo & commit
# ===========================
echo
echo -e "${BLUE}🌐 GitHub repository configuration${NC}"

while true; do
    read -p "Ingiza GitHub repo URL (HTTPS format): " GIT_REPO
    # Validate URL format
    if [[ "$GIT_REPO" =~ ^https://github\.com/.+/.+\.git$ ]] || [[ "$GIT_REPO" =~ ^https://github\.com/.+/[^/]+$ ]]; then
        # Add .git if missing
        if [[ ! "$GIT_REPO" =~ \.git$ ]]; then
            GIT_REPO="${GIT_REPO}.git"
        fi
        break
    else
        echo -e "${RED}❌ Invalid GitHub URL format. Use: https://github.com/username/repo${NC}"
    fi
done

read -p "Andika commit message: " COMMIT_MSG
if [[ -z "$COMMIT_MSG" ]]; then
    COMMIT_MSG="Update from Termux"
    echo -e "${YELLOW}Using default commit message: $COMMIT_MSG${NC}"
fi

# ===========================
# Create .gitignore by language
# ===========================
if [ ! -f .gitignore ]; then
    echo -e "${BLUE}📝 Creating .gitignore for $LANG...${NC}"
    case "$LANG" in
        python)
            cat <<EOL > .gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
pip-wheel-metadata/
share/python-wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# Virtual environments
venv/
env/
ENV/
env.bak/
venv.bak/

# IDE
.idea/
.vscode/
*.swp
*.swo

# Logs
*.log

# OS
.DS_Store
Thumbs.db

# Termux specific
*.apk
EOL
            ;;
        php)
            cat <<EOL > .gitignore
# PHP
*.log
/vendor/
/node_modules/
composer.phar
composer.lock

# IDE
.idea/
.vscode/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Termux specific
*.apk
EOL
            ;;
        javascript)
            cat <<EOL > .gitignore
# Node.js
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*
package-lock.json
yarn.lock

# Build outputs
dist/
build/

# IDE
.idea/
.vscode/
*.swp
*.swo

# Logs
*.log

# OS
.DS_Store
Thumbs.db

# Termux specific
*.apk
EOL
            ;;
        java)
            cat <<EOL > .gitignore
# Java
*.class
*.log
*.ctxt
.mtj.tmp/
*.jar
*.war
*.nar
*.ear
*.zip
*.tar.gz
*.rar
hs_err_pid*

# Build tools
target/
bin/
build/
.gradle/

# IDE
.idea/
.vscode/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Termux specific
*.apk
EOL
            ;;
        c)
            cat <<EOL > .gitignore
# C/C++
*.o
*.obj
*.out
*.exe
*.dll
*.so
*.dylib
*.a
*.lib
*.log

# Build directories
build/
bin/

# IDE
.idea/
.vscode/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Termux specific
*.apk
EOL
            ;;
        *)
            cat <<EOL > .gitignore
# Logs
*.log

# IDE
.idea/
.vscode/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Termux specific
*.apk
EOL
            ;;
    esac
    echo -e "${GREEN}✅ .gitignore created for $LANG${NC}"
else
    echo -e "${YELLOW}⚠️ .gitignore already exists${NC}"
fi

# ===========================
# Git operations
# ===========================
echo -e "${BLUE}🚀 Starting Git operations...${NC}"

# Initialize git if needed
if [[ ! -d .git ]]; then
    echo -e "${BLUE}📦 Initializing Git repository...${NC}"
    git init
fi

# Remove and add remote
echo -e "${BLUE}🔗 Configuring remote origin...${NC}"
git remote remove origin 2>/dev/null || true
git remote add origin "$GIT_REPO"

# Verify remote connection
echo -e "${BLUE}🌐 Verifying remote connection...${NC}"
if ! git ls-remote origin >/dev/null 2>&1; then
    echo -e "${RED}❌ Cannot connect to remote repository. Check:${NC}"
    echo "  - Repository URL is correct"
    echo "  - You have access to the repository"
    echo "  - Your internet connection"
    exit 1
fi

# Get remote branch info
REMOTE_BRANCH=$(git ls-remote --symref origin HEAD | grep "^ref:" | awk '{print $2}' | sed 's|refs/heads/||' 2>/dev/null)
if [[ -z "$REMOTE_BRANCH" ]]; then
    REMOTE_BRANCH="main"
fi
echo -e "${GREEN}🌐 Remote branch: $REMOTE_BRANCH${NC}"

# ===========================
# Handle existing remote content
# ===========================
echo -e "${BLUE}⏳ Checking for remote changes...${NC}"

# Fetch remote refs
git fetch origin "$REMOTE_BRANCH" 2>/dev/null || {
    echo -e "${YELLOW}⚠️ Remote branch doesn't exist yet, will create it${NC}"
    REMOTE_EXISTS=false
}

if [[ "$REMOTE_EXISTS" != "false" ]]; then
    # Check if we have any commits locally
    if git rev-parse HEAD >/dev/null 2>&1; then
        # We have local commits, try to merge
        echo -e "${BLUE}🔄 Attempting to merge remote changes...${NC}"
        if ! git pull origin "$REMOTE_BRANCH" --no-rebase 2>/dev/null; then
            echo -e "${YELLOW}⚠️ Merge conflicts detected or pull failed${NC}"
            echo "Choose an option:"
            echo "[1] Force push (overwrites remote)"
            echo "[2] Reset and pull (loses local changes)"
            echo "[3] Abort"
            read -p "Your choice (1-3): " CONFLICT_CHOICE
            
            case "$CONFLICT_CHOICE" in
                1) 
                    echo -e "${YELLOW}⚠️ Will force push${NC}"
                    FORCE_PUSH=true
                    ;;
                2)
                    echo -e "${YELLOW}⚠️ Resetting local changes${NC}"
                    git reset --hard origin/"$REMOTE_BRANCH"
                    ;;
                3)
                    echo -e "${RED}❌ Operation aborted${NC}"
                    exit 1
                    ;;
                *)
                    echo -e "${RED}❌ Invalid choice${NC}"
                    exit 1
                    ;;
            esac
        fi
    else
        # No local commits, safe to pull
        git pull origin "$REMOTE_BRANCH" 2>/dev/null || true
    fi
fi

# ===========================
# Stage and commit changes
# ===========================
echo -e "${BLUE}📝 Staging files...${NC}"
git add .

# Check if there are changes to commit
if git diff --staged --quiet; then
    echo -e "${YELLOW}⚠️ No changes to commit${NC}"
    exit 0
fi

echo -e "${BLUE}💾 Committing changes...${NC}"
git commit -m "$COMMIT_MSG"

# ===========================
# Push to remote
# ===========================
echo -e "${BLUE}🚀 Pushing to remote repository...${NC}"

if [[ "$FORCE_PUSH" == "true" ]]; then
    git push -f origin "$REMOTE_BRANCH"
else
    git push origin "$REMOTE_BRANCH" 2>/dev/null || {
        echo -e "${YELLOW}⚠️ Normal push failed, trying to set upstream...${NC}"
        git push -u origin "$REMOTE_BRANCH" 2>/dev/null || {
            echo -e "${RED}❌ Push failed. You may need to:${NC}"
            echo "  - Check repository permissions"
            echo "  - Authenticate with GitHub"
            echo "  - Use force push if needed"
            exit 1
        }
    }
fi

echo
echo -e "${GREEN}🎉 Successfully pushed to GitHub!${NC}"
echo -e "${GREEN}📁 Project: $(basename "$PROJECT_PATH")${NC}"
echo -e "${GREEN}🌐 Repository: $GIT_REPO${NC}"
echo -e "${GREEN}💬 Commit: $COMMIT_MSG${NC}"

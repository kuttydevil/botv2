#!/bin/bash

# ==============================================================================
#   PWOLI v5 - ENTERPRISE CLOUDFLARE DEPLOYMENT (v18.0)
#   Global Single-Display Engine | Termux / Android
#   *** DUAL-CORE EDITION ***
# ==============================================================================

export GREEN='\033[0;32m'
export MAGENTA='\033[0;35m'
export CYAN='\033[0;36m'
export YELLOW='\033[1;33m'
export RED='\033[0;31m'
export NC='\033[0m'

clear
echo -e "${MAGENTA}"
echo "    █████╗ ██╗   ██╗████████╗ ██████╗ ███╗   ███╗███████╗██╗███████╗"
echo "   ██╔══██╗██║   ██║╚══██╔══╝██╔═══██╗████╗ ████║██╔════╝██║██╔════╝"
echo "   ███████║██║   ██║   ██║   ██║   ██║██╔████╔██║█████╗  ██║███████╗"
echo "   ██╔══██║██║   ██║   ██║   ██║   ██║██║╚██╔╝██║██╔══╝  ██║╚════██║"
echo "   ██║  ██║╚██████╔╝   ██║   ╚██████╔╝██║ ╚═╝ ██║███████╗██║███████║"
echo "   ╚═╝  ╚═╝ ╚═════╝    ╚═╝    ╚═════╝ ╚═╝     ╚═╝╚══════╝╚═╝╚══════╝"
echo -e "${NC}"
echo -e "${GREEN}   PWOLI v5 Command Center | v18.0 DUAL-CORE ENGINE${NC}"
echo "-------------------------------------------------------------------------"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR" || exit 1

# ==============================================================================
# 0. STORAGE PERMISSIONS (CRITICAL FOR FRESH INSTALLS)
# ==============================================================================
if [ ! -d "$HOME/storage" ]; then
    echo -e "[0/11] ${YELLOW}Requesting Android Storage Permissions...${NC}"
    echo -e "       ${RED}>>> PLEASE ACCEPT THE POPUP ON YOUR SCREEN <<<${NC}"
    termux-setup-storage
    sleep 5
fi

# ==============================================================================
# 1. BASE REPOSITORIES & SYSTEM UPDATE
# ==============================================================================
echo -e "[1/11] ${CYAN}Setting up Termux Repositories (x11-repo, tur-repo)...${NC}"
pkg update -y -o Dpkg::Options::="--force-confold" > /dev/null 2>&1
pkg install x11-repo tur-repo -y > /dev/null 2>&1
pkg upgrade -y -o Dpkg::Options::="--force-confold" > /dev/null 2>&1

# ==============================================================================
# 2. CORE SYSTEM TOOLS & BUILD ESSENTIALS
# ==============================================================================
echo -e "[2/11] ${CYAN}Installing Core Tools & C++ Build Essentials...${NC}"
pkg install \
    python \
    git \
    wget \
    curl \
    procps \
    build-essential \
    libffi \
    openssl \
    -y > /dev/null 2>&1

PYTHON_BIN="$(which python3 || which python)"

# ==============================================================================
# 3. GUI ENGINE & BROWSER PACKAGES
# ==============================================================================
echo -e "[3/11] ${CYAN}Installing GUI Engine, Chromium & Media Tools...${NC}"
pkg install \
    chromium \
    ffmpeg \
    xorg-xvfb \
    xdotool \
    fluxbox \
    scrot \
    imagemagick \
    termux-api \
    -y > /dev/null 2>&1

# ==============================================================================
# 4. FFMPEG PATH PATCHING
# ==============================================================================
echo -e "[4/11] ${CYAN}Patching FFmpeg environment paths for yt-dlp...${NC}"
ln -sf /data/data/com.termux/files/usr/bin/ffmpeg /usr/bin/ffmpeg 2>/dev/null || true
ln -sf /data/data/com.termux/files/usr/bin/ffmpeg $PREFIX/bin/ffmpeg 2>/dev/null || true
ln -sf /data/data/com.termux/files/usr/bin/ffprobe $PREFIX/bin/ffprobe 2>/dev/null || true

# ==============================================================================
# 5. PYTHON DEPENDENCIES
# ==============================================================================
echo -e "[5/11] ${CYAN}Upgrading PIP & Installing Python AI/Automation Libraries...${NC}"
$PYTHON_BIN -m pip install --upgrade pip -q > /dev/null 2>&1
$PYTHON_BIN -m pip install \
    "google-genai>=0.7.0" \
    "selenium>=4.15.0" \
    "flask>=3.0.0" \
    "flask-sock>=0.7.0" \
    "yt-dlp>=2024.1.0" \
    "requests>=2.31.0" \
    "beautifulsoup4" \
    "pyperclip" \
    "filelock" \
    "tqdm" \
    "rich" \
    -q > /dev/null 2>&1

# ==============================================================================
# 6. CHROMEDRIVER STEALTH PATCH
# ==============================================================================
echo -e "[6/11] ${CYAN}Applying C++ Stealth Patch to Chromedriver Binary...${NC}"
$PYTHON_BIN -c "
import os

filepath = '/data/data/com.termux/files/usr/bin/chromedriver'

if os.path.exists(filepath):
    with open(filepath, 'rb') as f: 
        data = f.read()
        
    if b'cdc_' in data:
        with open(filepath, 'wb') as f: 
            f.write(data.replace(b'cdc_', b'xyz_'))
        print('      -> Chromedriver Anti-Bot Signature Erased successfully!')
    else:
        print('      -> Chromedriver is already patched.')
else:
    print('      -> Chromedriver binary not found at expected path.')
"

# ==============================================================================
# 7. ANDROID WAKE-LOCK
# ==============================================================================
echo -e "[7/11] ${CYAN}Locking CPU wake-state to prevent Android doze...${NC}"
termux-wake-lock 2>/dev/null || true

# ==============================================================================
# 8. PROCESS CLEANUP & QUEUE RESET
# ==============================================================================
echo -e "[8/11] ${CYAN}Nuking zombie processes & Resetting Queue State...${NC}"
mkdir -p promotion_images bots/instagram/data bots/tiktok/data

# Nuke all processes
killall -9 python chromium chromedriver Xvfb cloudflared fluxbox 2>/dev/null
rm -f "$SCRIPT_DIR/cloudflare.log" 2>/dev/null
rm -f "$SCRIPT_DIR/"*.jpg 2>/dev/null

# CRITICAL BUG FIX: Ensure old directory locks are totally wiped
rm -rf "$SCRIPT_DIR/bots/instagram/data/engine.lock" 2>/dev/null
rm -rf "$SCRIPT_DIR/bots/tiktok/data/engine.lock" 2>/dev/null
rm -f "$SCRIPT_DIR/bots/instagram/data/engine_owner.txt" 2>/dev/null
rm -f "$SCRIPT_DIR/bots/tiktok/data/engine_owner.txt" 2>/dev/null
sleep 0.5

# ==============================================================================
# 9. CLOUDFLARE TUNNEL SETUP
# ==============================================================================
echo -e "[9/11] ${CYAN}Verifying Cloudflare Secure Tunnel...${NC}"
if ! command -v cloudflared &>/dev/null; then
    pkg install cloudflared -y > /dev/null 2>&1
fi

# ==============================================================================
# 10. SPAWN TUNNEL & HARVEST URL
# ==============================================================================
CF_LOG="$SCRIPT_DIR/cloudflare.log"
> "$CF_LOG"

if command -v cloudflared &>/dev/null; then
    cloudflared tunnel --url http://127.0.0.1:5000 > "$CF_LOG" 2>&1 &
    CF_PID=$!
    
    echo -n -e "[10/11] ${CYAN}Harvesting Public URL${NC}"
    for i in $(seq 1 25); do
        sleep 1
        echo -n "."
        PUBLIC_URL=$(grep -o 'https://[a-zA-Z0-9.-]*\.trycloudflare\.com' "$CF_LOG" 2>/dev/null | head -1)
        if [ -n "$PUBLIC_URL" ]; then
            break
        fi
    done
    echo ""
fi

# ==============================================================================
# 11. LAUNCH DASHBOARD
# ==============================================================================
LOCAL_IP=$(ifconfig wlan0 2>/dev/null | grep "inet " | awk '{print $2}')

echo "-------------------------------------------------------------------------"
echo -e "   ${GREEN}✅ PWOLI v18.0 SYSTEM ONLINE - ACCESS PORTS:${NC}"
echo "-------------------------------------------------------------------------"
if [ -n "$PUBLIC_URL" ]; then
    echo -e "   🌍 GLOBAL : ${MAGENTA}$PUBLIC_URL${NC}"
else
    echo -e "   🌍 GLOBAL : ${YELLOW}Tunnel failed. Check network or local IP.${NC}"
fi

echo -e "   🏠 LOCAL  : ${MAGENTA}http://localhost:5000${NC}"

if [ -n "$LOCAL_IP" ]; then
    echo -e "   📡 WIFI   : ${MAGENTA}http://$LOCAL_IP:5000${NC}"
fi
echo "-------------------------------------------------------------------------"
echo ""

# Launch the Dashboard Server
echo -e "[11/11] ${CYAN}Booting Enterprise Dashboard...${NC}"
$PYTHON_BIN -u dashboard.py

# Cleanup triggered when user hits CTRL+C
echo -e "\n🛑 ${RED}Shutting down processes...${NC}"
if [ -n "$CF_PID" ]; then
    kill "$CF_PID" 2>/dev/null
fi
killall -9 python chromium chromedriver Xvfb fluxbox scrot 2>/dev/null
termux-wake-unlock 2>/dev/null || true
echo -e "✅ ${GREEN}Shutdown complete.${NC}"
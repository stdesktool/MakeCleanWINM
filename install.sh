#!/bin/bash
# MakeClean - Automated Installation Script

set -e

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}"
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                                                              ║"
echo "║   ███╗   ███╗ █████╗ ██╗  ██╗███████╗ ██████╗██╗     ███████╗ █████╗ ███╗   ██╗"
echo "║   ████╗ ████║██╔══██╗██║ ██╔╝██╔════╝██╔════╝██║     ██╔════╝██╔══██╗████╗  ██║"
echo "║   ██╔████╔██║███████║█████╔╝ █████╗  ██║     ██║     █████╗  ███████║██╔██╗ ██║"
echo "║   ██║╚██╔╝██║██╔══██║██╔═██╗ ██╔══╝  ██║     ██║     ██╔══╝  ██╔══██║██║╚██╗██║"
echo "║   ██║ ╚═╝ ██║██║  ██║██║  ██╗███████╗╚██████╗███████╗███████╗██║  ██║██║ ╚████║"
echo "║   ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝ ╚═════╝╚══════╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═══╝"
echo "║                                                              ║"
echo "║                    Email Verification Tool                    ║"
echo "║                         Installation                          ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}MakeClean Installation Starting...${NC}"
echo -e "${GREEN}========================================${NC}\n"

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}❌ This script must be run as root${NC}"
   echo -e "${YELLOW}Try: sudo ./install.sh${NC}"
   exit 1
fi

echo -e "${GREEN}[1/6] Updating system packages...${NC}"
apt update && apt upgrade -y

echo -e "${GREEN}[2/6] Installing Python and dependencies...${NC}"
apt install -y python3 python3-pip python3-venv git curl

echo -e "${GREEN}[3/6] Creating virtual environment...${NC}"
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo -e "${GREEN}[4/6] Creating directories...${NC}"
mkdir -p uploads results logs

echo -e "${GREEN}[5/6] Setting permissions...${NC}"
chmod +x MakeClean.py verify_txt.py 2>/dev/null || true

echo -e "${GREEN}[6/6] Testing installation...${NC}"
python3 -c "import dns.resolver; print('  ✅ DNS module OK')"
python3 -c "import smtplib; print('  ✅ SMTP module OK')"

# Test port 25
echo -e "\n${YELLOW}Testing port 25 connectivity...${NC}"
timeout 3 telnet gmail-smtp-in.l.google.com 25 2>/dev/null | grep -q "Connected" && echo -e "  ${GREEN}✅ Port 25 is OPEN${NC}" || echo -e "  ${RED}⚠️ Port 25 may be BLOCKED${NC}"

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}✅ Installation Complete!${NC}"
echo -e "${GREEN}========================================${NC}\n"

echo -e "${BLUE}📖 How to use MakeClean:${NC}"
echo -e "  source venv/bin/activate"
echo -e "  python MakeClean.py"
echo ""
echo -e "${BLUE}📁 Files:${NC}"
echo -e "  Upload: uploads/"
echo -e "  Results: results/"
echo ""

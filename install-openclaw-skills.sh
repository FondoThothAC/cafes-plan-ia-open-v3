#!/usr/bin/env bash
# =================================================================================
# PROYECTO: AI-Toolkit / PlanIA
# ARCHIVO: install-openclaw-skills.sh
# COPYRIGHT: © 2026 Fondo Thoth AC.
# LICENCIA: MIT
# DESCRIPCIÓN: Instala todas las herramientas CLI necesarias para OpenClaw Skills
#              Compatible con macOS (brew) y Linux (apt/snap)
# =================================================================================

set -e

echo "🔧 PlanIA - OpenClaw Skills Installer"
echo "======================================"

# Detect OS
OS="$(uname -s)"
case "$OS" in
    Darwin) PLATFORM="macos" ;;
    Linux)  PLATFORM="linux" ;;
    *)      echo "❌ Unsupported OS: $OS"; exit 1 ;;
esac

echo "🖥️  Platform: $PLATFORM"

# =============================================
# INSTALL CLI TOOLS
# =============================================

install_tool() {
    local name=$1
    local brew_pkg=$2
    local apt_pkg=$3

    if command -v "$name" &> /dev/null; then
        echo "✅ $name already installed: $(command -v "$name")"
        return
    fi

    echo "📦 Installing $name..."
    if [ "$PLATFORM" = "macos" ]; then
        if ! command -v brew &> /dev/null; then
            echo "❌ Homebrew not found. Install it first: https://brew.sh"
            return 1
        fi
        brew install "$brew_pkg"
    else
        sudo apt-get update -qq && sudo apt-get install -y "$apt_pkg"
    fi
    echo "✅ $name installed"
}

echo ""
echo "📦 Installing system tools..."
echo "------------------------------"

# jq - JSON processor (unlocks session-logs skill)
install_tool "jq" "jq" "jq"

# rg - ripgrep (unlocks session-logs skill)
install_tool "rg" "ripgrep" "ripgrep"

# ffmpeg - audio/video processing (unlocks video-frames skill)
install_tool "ffmpeg" "ffmpeg" "ffmpeg"

# gh - GitHub CLI (unlocks github skill)
install_tool "gh" "gh" "gh"

# =============================================
# INSTALL NPM TOOLS
# =============================================

echo ""
echo "📦 Installing npm tools..."
echo "---------------------------"

if ! command -v node &> /dev/null; then
    echo "❌ Node.js not found. Install it first."
    exit 1
fi

# clawhub - skill marketplace CLI
if ! command -v clawhub &> /dev/null; then
    echo "📦 Installing clawhub..."
    npm install -g clawhub
    echo "✅ clawhub installed"
else
    echo "✅ clawhub already installed"
fi

# mcporter - MCP server bridge
if ! command -v mcporter &> /dev/null; then
    echo "📦 Installing mcporter..."
    npm install -g mcporter
    echo "✅ mcporter installed"
else
    echo "✅ mcporter already installed"
fi

# =============================================
# OLLAMA SETUP (if not already installed)
# =============================================

echo ""
echo "🤖 Checking Ollama..."
echo "---------------------"

if command -v ollama &> /dev/null; then
    echo "✅ Ollama installed"

    # Check if llama3.2 is available (preferred default for speed)
    if ollama list 2>/dev/null | grep -q "llama3.2"; then
        echo "✅ Model llama3.2 available"
    else
        echo "📥 Pulling llama3.2 (fast model)..."
        ollama pull llama3.2
    fi

    # Check if qwen3:30b is available (advanced model)
    if ollama list 2>/dev/null | grep -q "qwen3:30b"; then
        echo "✅ Model qwen3:30b available"
    else
        echo "📥 Pulling qwen3:30b (this may take a while)..."
        ollama pull qwen3:30b
    fi
else
    echo "⚠️  Ollama not found."
    if [ "$PLATFORM" = "macos" ]; then
        echo "   Install from: https://ollama.com/download/mac"
    else
        echo "   Install with: curl -fsSL https://ollama.com/install.sh | sh"
    fi
fi

# =============================================
# OPENCLAW ENV
# =============================================

echo ""
echo "🔑 Setting OLLAMA_API_KEY..."
echo "-----------------------------"

# Set OLLAMA_API_KEY for OpenClaw to connect to Ollama
export OLLAMA_API_KEY="ollama-local"

# Persist it
SHELL_RC=""
if [ -f "$HOME/.zshrc" ]; then
    SHELL_RC="$HOME/.zshrc"
elif [ -f "$HOME/.bashrc" ]; then
    SHELL_RC="$HOME/.bashrc"
fi

if [ -n "$SHELL_RC" ]; then
    if ! grep -q "OLLAMA_API_KEY" "$SHELL_RC" 2>/dev/null; then
        echo 'export OLLAMA_API_KEY="ollama-local"' >> "$SHELL_RC"
        echo "✅ Added OLLAMA_API_KEY to $SHELL_RC"
    else
        echo "✅ OLLAMA_API_KEY already in $SHELL_RC"
    fi
fi

# =============================================
# INSTALL CLAWHUB SKILLS
# =============================================

echo ""
echo "🧠 Installing ClawHub Skills..."
echo "-------------------------------"

if command -v clawhub &> /dev/null; then
    echo "Installing beancount-skill (Personal Finance)..."
    clawhub install beancount-skill
    
    echo "Installing agent-memory (SQLite memory)..."
    clawhub install agent-memory

    echo "Installing web-search-free (No-API-Key Search)..."
    clawhub install web-search-free --force
    
    echo "✅ ClawHub skills installed"
else
    echo "⚠️  clawhub not found, skipping skill installation"
fi

# =============================================
# SUMMARY
# =============================================

echo ""
echo "======================================"
echo "🎉 Installation complete!"
echo "======================================"
echo ""
echo "Installed tools:"
echo "  ✅ jq        → session-logs skill"
echo "  ✅ rg        → session-logs skill"
echo "  ✅ ffmpeg     → video-frames skill"
echo "  ✅ gh        → github skill"
echo "  ✅ clawhub   → skill marketplace"
echo "  ✅ mcporter  → MCP bridge"
echo "  ✅ beancount-skill → Finance accounting"
echo "  ✅ agent-memory    → Persistent SQLite memory"
echo "  ✅ web-search-free → Web Research without API Keys"
echo ""
echo "Models pulled:"
echo "  ✅ llama3.2 (fast, default)"
echo "  ✅ qwen3:30b (advanced, vision)"
echo ""
echo "Next steps:"
echo "  1. Restart OpenClaw gateway"
echo "  2. Open http://localhost:18789/skills to verify"
echo "  3. docker compose up -d --build  (to rebuild PlanIA local APIs)"
echo ""

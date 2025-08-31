#!/bin/bash

# Darwin v1.0 Installer
# "The command line assistant for developers who forget commands"

set -e

echo "🧬 Darwin v1.0 Installer"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check Python version
echo "📦 Checking dependencies..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed"
    echo "   Install it with: brew install python3 (macOS) or apt install python3 (Linux)"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "✅ Python $PYTHON_VERSION found"

# Check if psutil is installed
if ! python3 -c "import psutil" &> /dev/null; then
    echo "📦 Installing psutil..."
    pip3 install psutil --user || {
        echo "⚠️  Could not install psutil automatically"
        echo "   Please run: pip3 install psutil"
        echo "   Then re-run this installer"
        exit 1
    }
fi
echo "✅ psutil installed"

# Create directory
INSTALL_DIR="$HOME/.darwin"
echo ""
echo "📁 Installing Darwin to $INSTALL_DIR..."
mkdir -p "$INSTALL_DIR"

# Download or copy Darwin
if [ -f "darwin_v1.py" ]; then
    # Local install
    cp darwin_v1.py "$INSTALL_DIR/darwin.py"
    echo "✅ Darwin copied from local file"
else
    # Remote install from GitHub
    echo "📥 Downloading Darwin from GitHub..."
    curl -sSL "https://raw.githubusercontent.com/rohanbsher/darwin-cli/main/darwin_v1.py" -o "$INSTALL_DIR/darwin.py" || {
        echo "❌ Failed to download Darwin"
        exit 1
    }
    echo "✅ Darwin downloaded"
fi

# Create executable wrapper
cat > "$INSTALL_DIR/darwin" << 'EOF'
#!/bin/bash
# Darwin launcher
python3 "$HOME/.darwin/darwin.py" "$@"
EOF

chmod +x "$INSTALL_DIR/darwin"
echo "✅ Executable created"

# Add to PATH if not already there
if [[ ":$PATH:" != *":$HOME/.darwin:"* ]]; then
    echo ""
    echo "📝 Adding Darwin to PATH..."
    
    # Detect shell
    if [ -n "$ZSH_VERSION" ]; then
        SHELL_RC="$HOME/.zshrc"
    elif [ -n "$BASH_VERSION" ]; then
        SHELL_RC="$HOME/.bashrc"
    else
        SHELL_RC="$HOME/.profile"
    fi
    
    echo '' >> "$SHELL_RC"
    echo '# Darwin - Command line assistant' >> "$SHELL_RC"
    echo 'export PATH="$HOME/.darwin:$PATH"' >> "$SHELL_RC"
    
    echo "✅ Added to $SHELL_RC"
    echo ""
    echo "⚠️  To use Darwin now, run:"
    echo "   source $SHELL_RC"
    echo ""
    export PATH="$HOME/.darwin:$PATH"
else
    echo "✅ Darwin already in PATH"
fi

# Test installation
echo ""
echo "🧪 Testing Darwin..."
if python3 "$INSTALL_DIR/darwin.py" "help" > /dev/null 2>&1; then
    echo "✅ Darwin is working!"
else
    echo "⚠️  Darwin test failed. Please check the installation."
    exit 1
fi

# Success message
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🎉 Darwin v1.0 installed successfully!"
echo ""
echo "📚 Quick Start:"
echo "   darwin help                  - Show commands"
echo "   darwin 'my server is down'   - Emergency diagnosis"
echo "   darwin 'clean my system'     - Free up disk space"
echo "   darwin 'check port 3000'     - Check what's using a port"
echo "   darwin 'git status'          - Full git status"
echo ""
echo "💡 Pro tip: You don't need to memorize commands anymore!"
echo "   Just describe what you want in plain English."
echo ""
echo "🚀 Start using Darwin:"
echo "   darwin help"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
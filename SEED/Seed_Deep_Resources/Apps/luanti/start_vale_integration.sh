#!/bin/bash

# The Vale - Luanti Integration Launcher
# Connects Ollama → Ralph-Broccoli → The Vale → Luanti

echo "=========================================="
echo "  The Vale - Multi-Agent Orchestration"
echo "  Ralph-Broccoli Mayor Integration"
echo "=========================================="
echo ""

# Configuration
LUANTI_DIR="C:/Users/Greg/Documents/work/Projects/Seed™/Apps/luanti-5.14.0-win64"
VALE_MAIN_DIR="C:/Users/Greg/Documents/work/Projects/Seed™/The_Vale/The_Vale_Main"
WORLD_NAME="the_vale_world"

# Check if Ollama is running
check_ollama() {
    echo "Checking Ollama..."
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo "✓ Ollama is running"
        return 0
    else
        echo "✗ Ollama is not running"
        return 1
    fi
}

# Start Ollama if not running
start_ollama() {
    echo "Starting Ollama..."
    ollama serve &
    OLLAMA_PID=$!
    sleep 3
    
    # Pull gemma:1b if not available
    if ! ollama list | grep -q "gemma:1b"; then
        echo "Pulling gemma:1b model..."
        ollama pull gemma:1b
    fi
    
    echo "✓ Ollama ready with gemma:1b"
}

# Check Vale main system
check_vale_main() {
    echo "Checking Vale main system..."
    if [ -f "$VALE_MAIN_DIR/gt" ] || [ -f "$VALE_MAIN_DIR/gt.exe" ]; then
        echo "✓ Vale main system found"
        return 0
    else
        echo "✗ Vale main system not found at $VALE_MAIN_DIR"
        return 1
    fi
}

# Start the integration
start_integration() {
    echo ""
    echo "Starting The Vale integration..."
    echo ""
    
    # 1. Start Ollama if needed
    if ! check_ollama; then
        start_ollama
    fi
    
    # 2. Check Vale main
    check_vale_main
    
    # 3. Create world directory if it doesn't exist
    WORLD_DIR="$LUANTI_DIR/worlds/$WORLD_NAME"
    mkdir -p "$WORLD_DIR"
    
    # 4. Copy Ralph's initial PROMPT.md
    cat > "$WORLD_DIR/PROMPT.md" << 'EOF'
You are Ralph, Mayor of The Vale, building our new home in Luanti.

CURRENT TASK: Build The_Vale world using minetest_game

RULES:
- Start with spawn area and city hall
- Build infrastructure before districts  
- Document everything you create
- If something doesn't work, try simpler approach
- Ask for help when stuck

LUANTI BASICS:
- Use /give to get building materials
- Use /teleport to move around quickly
- Use /time to control day/night cycle
- Save frequently with /save-all

BUILDING PRIORITY:
1. Spawn area (coalition meeting point)
2. Ralph's city hall (mayor's office)
3. Basic roads and paths
4. Power grid foundation
5. District markers

CURRENT STATE: ⟦Σ: BUILDING | Δ: FOUNDATION | R: MAYOR | K: LUANTI⟧

YOUR JOB: Build The Vale as our virtual home.

STATUS: I'm learning ^_^ (and building!)
EOF
    
    echo "✓ Created initial PROMPT.md"
    
    # 5. Start the bridge in background (if Python is available)
    if command -v python3 > /dev/null; then
        echo "Starting Vale-Luanti bridge..."
        python3 "$LUANTI_DIR/vale_bridge.py" \
            --world "$WORLD_DIR" \
            --vale "$VALE_MAIN_DIR" \
            --interval 30 &
        BRIDGE_PID=$!
        echo "✓ Bridge running (PID: $BRIDGE_PID)"
    fi
    
    # 6. Show instructions
    echo ""
    echo "🏛️  The Vale is ready!"
    echo ""
    echo "Next steps:"
    echo "1. Start Luanti: $LUANTI_DIR/start_vale.bat"
    echo "2. Create world named '$WORLD_NAME'"
    echo "3. Enable 'the_vale' mod"
    echo "4. Join world - Ralph will be waiting!"
    echo ""
    echo "Commands in Luanti:"
    echo "  /vale          - Vale information"
    echo "  /ralph         - Ralph's status"
    echo "  /ralph_ai on   - Enable AI (requires server privileges)"
    echo "  /ralph_think   - Make Ralph think"
    echo "  /ralph_do      - Execute Ralph's suggestion"
    echo ""
    echo "Ralph says: I'm learning ^_^"
    echo ""
}

# Cleanup function
cleanup() {
    echo ""
    echo "Shutting down The Vale integration..."
    
    if [ ! -z "$OLLAMA_PID" ]; then
        kill $OLLAMA_PID 2>/dev/null
        echo "✓ Stopped Ollama"
    fi
    
    if [ ! -z "$BRIDGE_PID" ]; then
        kill $BRIDGE_PID 2>/dev/null
        echo "✓ Stopped bridge"
    fi
    
    echo "Goodbye from Mayor Ralph!"
}

# Set up signal handlers
trap cleanup EXIT INT TERM

# Main execution
case "${1:-start}" in
    "start")
        start_integration
        echo "Press Ctrl+C to stop the integration"
        wait
        ;;
    "check")
        check_ollama
        check_vale_main
        ;;
    "ollama")
        start_ollama
        wait
        ;;
    *)
        echo "Usage: $0 [start|check|ollama]"
        echo ""
        echo "Commands:"
        echo "  start  - Start full Vale integration (default)"
        echo "  check  - Check system requirements"
        echo "  ollama - Start only Ollama service"
        ;;
esac
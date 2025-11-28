#!/bin/bash

# Resume Changer - Simple Run Script
# Usage: ./run.sh [start|stop|restart|status|logs]

PROJECT_DIR="/home/suregowtham/Documents/demo/resume-changer"
VENV_PYTHON="$PROJECT_DIR/venv/bin/python"
PID_FILE="$PROJECT_DIR/server.pid"
LOG_FILE="$PROJECT_DIR/server.log"
PORT=8000

cd "$PROJECT_DIR"

case "$1" in
    start)
        if [ -f "$PID_FILE" ] && kill -0 $(cat "$PID_FILE") 2>/dev/null; then
            echo "❌ Server is already running (PID: $(cat $PID_FILE))"
            echo "   Access at: http://localhost:$PORT"
            exit 1
        fi
        
        echo "🚀 Starting Resume Changer server..."
        nohup "$VENV_PYTHON" -m uvicorn main:app --host 0.0.0.0 --port $PORT --reload > "$LOG_FILE" 2>&1 &
        echo $! > "$PID_FILE"
        sleep 2
        
        if [ -f "$PID_FILE" ] && kill -0 $(cat "$PID_FILE") 2>/dev/null; then
            echo "✅ Server started successfully!"
            echo "   PID: $(cat $PID_FILE)"
            echo "   URL: http://localhost:$PORT"
            echo "   Logs: tail -f $LOG_FILE"
        else
            echo "❌ Failed to start server. Check logs:"
            tail -20 "$LOG_FILE"
            exit 1
        fi
        ;;
        
    stop)
        if [ ! -f "$PID_FILE" ]; then
            echo "⚠️  No PID file found. Trying to kill all uvicorn processes..."
            pkill -f "uvicorn.*main:app" && echo "✅ Stopped" || echo "❌ No process found"
            exit 0
        fi
        
        PID=$(cat "$PID_FILE")
        echo "🛑 Stopping server (PID: $PID)..."
        
        if kill -0 "$PID" 2>/dev/null; then
            kill "$PID"
            sleep 2
            
            if kill -0 "$PID" 2>/dev/null; then
                echo "   Force killing..."
                kill -9 "$PID"
            fi
            
            rm -f "$PID_FILE"
            echo "✅ Server stopped"
        else
            echo "⚠️  Process not running"
            rm -f "$PID_FILE"
        fi
        ;;
        
    restart)
        echo "🔄 Restarting server..."
        $0 stop
        sleep 2
        $0 start
        ;;
        
    status)
        if [ -f "$PID_FILE" ]; then
            PID=$(cat "$PID_FILE")
            if kill -0 "$PID" 2>/dev/null; then
                echo "✅ Server is RUNNING"
                echo "   PID: $PID"
                echo "   URL: http://localhost:$PORT"
                echo "   Uptime: $(ps -p $PID -o etime= | tr -d ' ')"
                echo ""
                echo "Recent logs:"
                tail -10 "$LOG_FILE"
            else
                echo "❌ Server is NOT running (stale PID file)"
                rm -f "$PID_FILE"
            fi
        else
            echo "❌ Server is NOT running"
            echo "   Start with: ./run.sh start"
        fi
        ;;
        
    logs)
        if [ -f "$LOG_FILE" ]; then
            echo "📋 Showing logs (Ctrl+C to exit)..."
            tail -f "$LOG_FILE"
        else
            echo "❌ No log file found at $LOG_FILE"
        fi
        ;;
        
    *)
        echo "Resume Changer - Local Deployment"
        echo ""
        echo "Usage: $0 {start|stop|restart|status|logs}"
        echo ""
        echo "Commands:"
        echo "  start    - Start the server"
        echo "  stop     - Stop the server"
        echo "  restart  - Restart the server"
        echo "  status   - Check server status"
        echo "  logs     - View server logs (real-time)"
        echo ""
        echo "Examples:"
        echo "  $0 start"
        echo "  $0 status"
        echo "  $0 logs"
        exit 1
        ;;
esac

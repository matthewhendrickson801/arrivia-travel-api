#!/bin/bash

# Test script to verify everything works before submission
# Run this before zipping and submitting

echo "🚀 Arrivia Project - Pre-Submission Tests"
echo "=========================================="
echo ""

# Check if we're in the right directory
if [ ! -f "main.py" ]; then
    echo "❌ Error: Run this script from the arrivia-travel-api directory"
    exit 1
fi

echo "✅ In correct directory"
echo ""

# Check Python version
echo "📋 Checking Python version..."
python --version
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "⚠️  Virtual environment not found. Creating one..."
    python -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment exists"
fi
echo ""

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
pip install -q -r requirements.txt
if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi
echo ""

# Check imports
echo "🔍 Checking imports..."
python -c "import fastapi; import mcp; import httpx; import pytest; import rich" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✅ All imports successful"
else
    echo "❌ Import errors detected"
    exit 1
fi
echo ""

# Run syntax check on all Python files
echo "🔍 Checking Python syntax..."
for file in *.py models/*.py services/*.py tests/*.py; do
    python -m py_compile "$file" 2>/dev/null
    if [ $? -ne 0 ]; then
        echo "❌ Syntax error in $file"
        exit 1
    fi
done
echo "✅ No syntax errors"
echo ""

# Run tests
echo "🧪 Running tests..."
pytest tests/ -v --tb=short
if [ $? -eq 0 ]; then
    echo "✅ All tests passed"
else
    echo "❌ Some tests failed"
    exit 1
fi
echo ""

# Check README sections
echo "📄 Checking README sections..."
if grep -q "Section A — Architecture & Trade-offs" README.md && \
   grep -q "Section B — Production Readiness" README.md && \
   grep -q "Section C — AI Usage Log" README.md; then
    echo "✅ All README sections present"
else
    echo "❌ Missing README sections"
    exit 1
fi
echo ""

# Check file sizes
echo "📊 Checking file sizes..."
echo "main.py: $(wc -l < main.py) lines"
echo "mcp_server.py: $(wc -l < mcp_server.py) lines"
echo "recommendation_engine.py: $(wc -l < services/recommendation_engine.py) lines"
echo "README.md: $(wc -w < README.md) words"
echo ""

# Check for common issues
echo "🔍 Checking for common issues..."

# Check for hardcoded secrets
if grep -r "password\|secret\|api_key" --include="*.py" . 2>/dev/null | grep -v "# " | grep -v "test_" > /dev/null; then
    echo "⚠️  Warning: Possible hardcoded secrets found"
else
    echo "✅ No hardcoded secrets detected"
fi

# Check for print statements (should use logging)
if grep -r "print(" --include="*.py" . 2>/dev/null | grep -v "cli_demo.py" | grep -v "test_" > /dev/null; then
    echo "⚠️  Warning: print() statements found (should use logging)"
else
    echo "✅ No print() statements in production code"
fi

# Check for TODO comments
todo_count=$(grep -r "TODO\|FIXME" --include="*.py" . 2>/dev/null | wc -l)
if [ $todo_count -gt 0 ]; then
    echo "⚠️  Warning: $todo_count TODO/FIXME comments found"
else
    echo "✅ No TODO/FIXME comments"
fi
echo ""

# Summary
echo "=========================================="
echo "✅ Pre-submission tests complete!"
echo ""
echo "Next steps:"
echo "1. Start API: python main.py"
echo "2. Test demo: python cli_demo.py (in new terminal)"
echo "3. Record video walkthrough (8-10 minutes)"
echo "4. Zip project: zip -r arrivia-travel-api.zip . -x '*.pyc' -x '__pycache__/*' -x 'venv/*' -x '.pytest_cache/*'"
echo "5. Submit on Provn platform"
echo ""
echo "🚀 Good luck!"

#!/bin/bash

# GitHub Upload Preparation Script
# Run this before uploading to GitHub

echo "🚀 Preparing project for GitHub upload..."

# 1. Remove sensitive files
echo "🔒 Removing sensitive files..."
rm -f token.json
rm -f credentials.json
rm -f *.key
rm -f service-account*.json

# 2. Create necessary directories
echo "📁 Creating directories..."
mkdir -p docs
mkdir -p slides
mkdir -p deployment

# 3. Copy template files
echo "📋 Setting up template files..."
if [ ! -f credentials.json ]; then
    cp credentials.json.template credentials.json
    echo "⚠️  Please update credentials.json with your actual values"
fi

if [ ! -f token.json ]; then
    cp token.json.template token.json
    echo "⚠️  Please update token.json with your actual values"
fi

if [ ! -f .env ]; then
    cp env.template .env
    echo "⚠️  Please update .env with your actual values"
fi

# 4. Verify .gitignore
echo "🔍 Checking .gitignore..."
if grep -q "token.json" .gitignore; then
    echo "✅ token.json is properly ignored"
else
    echo "❌ token.json not in .gitignore - adding it"
    echo "token.json" >> .gitignore
fi

# 5. Create GitHub-specific files
echo "📝 Creating GitHub-specific files..."

# Create CONTRIBUTING.md
cat > CONTRIBUTING.md << 'EOF'
# Contributing to DevFest Email AI Demo

Thank you for your interest in contributing! Here's how you can help:

## 🚀 Quick Start

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Commit: `git commit -m 'Add amazing feature'`
5. Push: `git push origin feature/amazing-feature`
6. Open a Pull Request

## 📋 Development Setup

```bash
git clone https://github.com/yourusername/devfest-email-ai-demo.git
cd devfest-email-ai-demo
pip install -r requirements.txt
```

## 🧪 Testing

```bash
pytest test/
```

## 📝 Code Style

- Follow PEP 8
- Add docstrings to functions
- Include type hints
- Write tests for new features

## 🐛 Reporting Issues

Use GitHub Issues with:
- Clear description
- Steps to reproduce
- Expected vs actual behavior
- Environment details

## 💡 Feature Requests

We welcome feature requests! Please:
- Check existing issues first
- Provide clear use case
- Consider implementation complexity
- Think about backward compatibility

## 📄 License

By contributing, you agree your contributions will be licensed under the MIT License.
EOF

# Create LICENSE file
cat > LICENSE << 'EOF'
MIT License

Copyright (c) 2025 Universal Email AI Platform

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
EOF

echo "✅ GitHub preparation complete!"
echo ""
echo "📋 Next steps:"
echo "1. Update credentials.json with your actual values"
echo "2. Update token.json with your actual values" 
echo "3. Update .env with your actual values"
echo "4. Test the setup: python run_demo.py"
echo "5. Create GitHub repository and push:"
echo "   git init"
echo "   git add ."
echo "   git commit -m 'Initial commit'"
echo "   git remote add origin https://github.com/yourusername/devfest-email-ai-demo.git"
echo "   git push -u origin main"
echo ""
echo "🎉 Ready for DevFest 2025!"

# Contributing to PyMeshLab Server

Thank you for considering contributing to PyMeshLab Server! This document provides guidelines for contributing to the project.

## 🤝 How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:
- Clear description of the bug
- Steps to reproduce
- Expected vs actual behavior
- Your environment (OS, Python version, etc.)
- Relevant logs or error messages

### Suggesting Features

Feature suggestions are welcome! Please create an issue with:
- Clear description of the feature
- Use case / why it would be useful
- Proposed implementation (if you have ideas)

### Pull Requests

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Test your changes thoroughly
5. Commit with clear messages (`git commit -m 'Add amazing feature'`)
6. Push to your branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## 💻 Development Setup

### Prerequisites
- Python 3.11+
- Git

### Setup
```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/pymeshlab-server.git
cd pymeshlab-server

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the server
python app.py
```

### Testing
```bash
# Generate test data
python generate_sample.py test.ply 5000

# Test the server
python test_server.py http://localhost:5000 test.ply medium
```

## 📝 Code Style

- Follow PEP 8 guidelines
- Use meaningful variable names
- Add docstrings to functions
- Comment complex logic
- Keep functions focused and small

## 🧪 Testing Guidelines

- Test your changes with various quality levels
- Test with different PLY file sizes
- Ensure error handling works correctly
- Verify logs are informative

## 🔄 Pull Request Process

1. Update README.md if you change functionality
2. Update DEPLOYMENT.md if you change deployment process
3. Add/update tests as needed
4. Ensure all tests pass
5. Update version number if applicable
6. Your PR will be reviewed by maintainers

## 📦 Commit Message Guidelines

Use clear, descriptive commit messages:

```
feat: Add support for OBJ file format
fix: Resolve memory leak in reconstruction
docs: Update API documentation
test: Add tests for color transfer
refactor: Simplify normal computation logic
```

Prefixes:
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `test:` Test additions/changes
- `refactor:` Code refactoring
- `perf:` Performance improvements
- `chore:` Maintenance tasks

## 🎯 Areas for Contribution

Current areas where contributions are especially welcome:

### Features
- [ ] Support for additional file formats (OBJ, STL)
- [ ] Batch processing multiple files
- [ ] WebSocket support for real-time progress
- [ ] Texture preservation
- [ ] Advanced mesh cleanup options

### Improvements
- [ ] Better error messages
- [ ] Performance optimizations
- [ ] Memory usage improvements
- [ ] Enhanced logging
- [ ] Rate limiting

### Documentation
- [ ] Video tutorials
- [ ] More code examples
- [ ] API client libraries (Python, JavaScript)
- [ ] Deployment to other platforms (AWS, GCP, Azure)

### Testing
- [ ] Unit tests
- [ ] Integration tests
- [ ] Performance benchmarks
- [ ] Load testing

## 🐛 Known Issues

Check the [Issues](https://github.com/YOUR_USERNAME/pymeshlab-server/issues) page for current known issues.

## 📧 Questions?

If you have questions:
1. Check existing issues
2. Read the documentation
3. Open a new issue with the "question" label

## 📜 License

By contributing, you agree that your contributions will be licensed under the MIT License.

## 🙏 Thank You!

Every contribution helps make this project better. Thank you for your time and effort!

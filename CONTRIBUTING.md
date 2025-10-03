# Contributing to git-crypt-guardian

Thank you for your interest in contributing to git-crypt-guardian! We welcome contributions from the community.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR-USERNAME/git-crypt-guardian.git
   cd git-crypt-guardian
   ```

3. **Set up development environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -e ".[dev]"
   ```

4. **Create a branch** for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Development Workflow

### Running Tests

```bash
pytest
```

### Code Formatting

We use `black` for code formatting:

```bash
black src/ tests/
```

### Linting

We use `ruff` for linting:

```bash
ruff check src/ tests/
```

### Type Checking

We use `mypy` for type checking:

```bash
mypy src/
```

## Code Style Guidelines

- Follow PEP 8 style guidelines
- Use type hints for all function signatures
- Write docstrings for all public functions and classes
- Keep line length to 100 characters
- Use meaningful variable and function names

## Commit Guidelines

- Write clear, descriptive commit messages
- Use present tense ("Add feature" not "Added feature")
- Reference issues in commit messages when applicable
- Keep commits focused and atomic

### Commit Message Format

```
<type>: <subject>

<body>

<footer>
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

## Pull Request Process

1. **Update documentation** if needed
2. **Add tests** for new features
3. **Ensure all tests pass**
4. **Update CHANGELOG.md** (if applicable)
5. **Submit pull request** with clear description:
   - What changes were made
   - Why the changes were needed
   - How to test the changes

### Pull Request Checklist

- [ ] Code follows project style guidelines
- [ ] Tests added/updated and passing
- [ ] Documentation updated
- [ ] Commit messages are clear and descriptive
- [ ] Branch is up to date with main

## What to Contribute

### Good First Issues

Look for issues labeled `good-first-issue` for beginner-friendly tasks.

### Feature Ideas

- Background file watcher daemon
- System service installation (systemd/launchd/Windows Service)
- Advanced reporting and analytics
- Performance optimizations
- Additional encryption modes
- Integration with CI/CD platforms

### Bug Reports

When reporting bugs, please include:
- Operating system and version
- Python version
- git-crypt version
- Steps to reproduce
- Expected behavior
- Actual behavior
- Error messages and stack traces

### Feature Requests

When requesting features, please include:
- Clear description of the feature
- Use case and motivation
- Expected behavior
- Any implementation ideas

## Code of Conduct

### Our Standards

- Be respectful and inclusive
- Welcome newcomers and help them learn
- Focus on constructive feedback
- Assume good intentions
- Be patient and understanding

### Unacceptable Behavior

- Harassment or discriminatory language
- Personal attacks
- Trolling or inflammatory comments
- Publishing private information
- Other conduct inappropriate in a professional setting

## Questions?

- Open an issue for questions about contributing
- Check existing issues and pull requests first
- Be patient waiting for responses

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

## Recognition

Contributors will be recognized in:
- README.md
- Release notes
- Git commit history

Thank you for contributing to git-crypt-guardian!

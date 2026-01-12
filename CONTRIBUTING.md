# Contributing to CLM Restart Redistribution

Thank you for your interest in contributing to the CLM Restart Redistribution tool! This project is part of the ParFlow ecosystem and welcomes contributions from the community.

## Table of Contents

1. [Code of Conduct](#code-of-conduct)
2. [How to Contribute](#how-to-contribute)
3. [Development Setup](#development-setup)
4. [Coding Standards](#coding-standards)
5. [Testing](#testing)
6. [Documentation](#documentation)
7. [Pull Request Process](#pull-request-process)
8. [Reporting Issues](#reporting-issues)

## Code of Conduct

This project follows the [ParFlow Code of Conduct](https://github.com/parflow/parflow/blob/master/CODE_OF_CONDUCT.md). By participating, you are expected to uphold this code.

## How to Contribute

There are many ways to contribute:

- **Report bugs**: Open an issue describing the bug and how to reproduce it
- **Suggest features**: Open an issue describing the feature and its use case
- **Improve documentation**: Fix typos, clarify instructions, add examples
- **Write code**: Fix bugs, implement features, optimize performance
- **Add tests**: Increase test coverage, add validation cases
- **Review pull requests**: Help review and test contributions from others

## Development Setup

### Prerequisites

- Python 3.6 or higher
- Git
- NumPy
- Matplotlib (optional, for visualization)

### Getting Started

1. **Fork the repository** on GitHub

2. **Clone your fork**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/clm-restart-redistribution.git
   cd clm-restart-redistribution
   ```

3. **Add upstream remote**:
   ```bash
   git remote add upstream https://github.com/parflow/clm-restart-redistribution.git
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install pytest pytest-cov  # for testing
   ```

5. **Create a branch** for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Coding Standards

### Python Style

- Follow [PEP 8](https://pep8.org/) style guide
- Use 4 spaces for indentation (no tabs)
- Maximum line length: 100 characters
- Use descriptive variable names

### Code Organization

- Keep functions focused and single-purpose
- Document all public functions with docstrings
- Use type hints where appropriate (Python 3.6+ compatible)
- Add comments for complex logic

### Example Docstring Format

```python
def redistribute_clm_restart(nx, ny, old_P, old_Q, new_P, new_Q,
                              old_restart_dir, new_restart_dir, **kwargs):
    """
    Redistribute CLM restart files from old to new processor topology.

    Parameters
    ----------
    nx : int
        Number of grid cells in x-direction
    ny : int
        Number of grid cells in y-direction
    old_P : int
        Number of processors in x-direction (old topology)
    old_Q : int
        Number of processors in y-direction (old topology)
    new_P : int
        Number of processors in x-direction (new topology)
    new_Q : int
        Number of processors in y-direction (new topology)
    old_restart_dir : str
        Directory containing old restart files
    new_restart_dir : str
        Directory where new restart files will be written
    **kwargs : optional
        Additional keyword arguments (see documentation)

    Returns
    -------
    None
        Writes new restart files to new_restart_dir

    Examples
    --------
    >>> redistribute_clm_restart(41, 41, 4, 4, 6, 6,
    ...                          'old_restart', 'new_restart',
    ...                          col_row_file=('col_new.txt', 'row_new.txt'))
    """
```

## Testing

### Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage report
pytest --cov=src --cov-report=html tests/

# Run specific test
pytest tests/test_topology.py
```

### Writing Tests

- Add tests for all new functionality
- Aim for >80% code coverage
- Use descriptive test names
- Include edge cases and error conditions

Example test structure:

```python
def test_topology_calculation():
    """Test processor topology calculation."""
    topo = calculate_processor_topology(nx=41, ny=41, P=6, Q=6)

    # Check dimensions
    assert len(topo['nc']) == 6
    assert len(topo['nr']) == 6

    # Check distribution
    assert sum(topo['nc']) == 41
    assert sum(topo['nr']) == 41
```

### Validation

Always validate against the Fortran reference implementation:

```bash
# Run redistribution
python3 src/clm_restart.py

# Compare outputs
python3 tests/compare_outputs.py
```

All output files should match bit-for-bit.

## Documentation

### Documentation Requirements

- Update relevant documentation when making changes
- Add docstrings to all new functions and classes
- Update the User Guide for user-facing changes
- Update examples if API changes

### Building Documentation

Documentation is in Markdown format:
- `README.md`: Project overview and quick start
- `docs/USER_GUIDE.md`: Detailed usage instructions
- `docs/IMPLEMENTATION.md`: Technical implementation details

## Pull Request Process

### Before Submitting

1. **Sync with upstream**:
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

2. **Run tests**:
   ```bash
   pytest tests/
   ```

3. **Check code style**:
   ```bash
   # Install flake8 if needed
   pip install flake8
   flake8 src/ tests/ --max-line-length=100
   ```

4. **Update documentation** as needed

5. **Update CHANGELOG.md** with your changes

### Submitting the Pull Request

1. Push your branch to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

2. Go to GitHub and create a Pull Request from your branch to `main`

3. Fill out the PR template with:
   - Clear description of changes
   - Motivation and context
   - Testing performed
   - Related issues

4. Wait for review and address feedback

### PR Review Process

- At least one maintainer approval required
- All tests must pass
- Code coverage should not decrease
- Documentation must be updated
- Changes should maintain compatibility with Fortran reference

## Reporting Issues

### Bug Reports

When reporting bugs, please include:

1. **System information**:
   - OS and version
   - Python version
   - NumPy version

2. **Description**:
   - What you expected to happen
   - What actually happened
   - Steps to reproduce

3. **Error messages**: Full error output and traceback

4. **Sample data**: If possible, minimal example that reproduces the issue

### Feature Requests

When suggesting features, please include:

1. **Use case**: Why is this feature needed?
2. **Proposed solution**: How should it work?
3. **Alternatives**: What other approaches have you considered?
4. **Impact**: Who would benefit from this feature?

## Development Guidelines

### Branching Strategy

- `main`: Stable release branch
- `develop`: Integration branch for features
- `feature/*`: Feature development branches
- `bugfix/*`: Bug fix branches
- `hotfix/*`: Urgent fixes for production

### Commit Messages

Use clear, descriptive commit messages:

```
Add support for big-endian binary files

- Detect byte order from file header
- Add automatic conversion for big-endian systems
- Update tests with big-endian sample files

Fixes #123
```

### Version Numbers

Follow [Semantic Versioning](https://semver.org/):
- MAJOR: Incompatible API changes
- MINOR: New functionality (backward compatible)
- PATCH: Bug fixes (backward compatible)

## Credits

### Original Implementation

The original Fortran implementation was developed by **Chen Yang** (https://github.com/aureliayang) in 2019 as part of her ParFlow-CLM research.

### Python Implementation

The Python port was developed by the ParFlow Community in 2025, maintaining full compatibility with the original Fortran version.

### Contributors

Thank you to all contributors! See the [GitHub contributors page](https://github.com/parflow/clm-restart-redistribution/graphs/contributors) for a complete list.

## Questions?

- Open an issue for bugs or feature requests
- Check existing issues and documentation first
- Join the [ParFlow community](https://github.com/parflow/parflow) for discussions

## License

By contributing, you agree that your contributions will be licensed under the LGPL-2.1-or-later license.

---

Thank you for contributing to CLM Restart Redistribution! 🎉

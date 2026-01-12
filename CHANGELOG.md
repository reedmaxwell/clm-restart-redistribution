# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-01-12

### Added
- Initial release of Python implementation
- Complete redistribution functionality matching Fortran reference
- Support for arbitrary processor topology changes (e.g., 4×4 → 6×6)
- Automatic ParFlow domain decomposition calculation
- Tile ordering support via col_new.txt/row_new.txt files
- Binary I/O for Fortran unformatted CLM restart files
- Comprehensive test suite and validation tools
- Visualization utilities for debugging and comparison
- Complete documentation (User Guide, Implementation Details)
- Example scripts demonstrating common use cases
- Package configuration (setup.py, pyproject.toml)

### Implementation Details
- `CLMRestartReader`: Reads Fortran unformatted binary restart files
- `CLMRestartWriter`: Writes Fortran unformatted binary restart files
- `redistribute_clm_restart()`: Main redistribution function
- `calculate_processor_topology()`: ParFlow distribution algorithm
- `get_rank_subdomain()`: Subdomain boundary calculation

### Validation
- ✅ All output files match Fortran reference bit-for-bit
- ✅ Validated against Little Washita test case (41×41 domain)
- ✅ Tested with 4×4 → 6×6 topology change (16 → 36 files)
- ✅ Round-trip read/write tests pass
- ✅ Topology calculation validated against ParFlow source

### Documentation
- User Guide with step-by-step instructions
- Implementation documentation with technical details
- Complete API documentation in docstrings
- README with quick start guide
- Working example scripts
- Troubleshooting guide

### Credits
- Original Fortran implementation by Chen Yang (https://github.com/aureliayang), 2019
- Python implementation by ParFlow Community, 2025
- Based on ParFlow-CLM coupled modeling framework

## [Unreleased]

### Planned Features
- CLI tool for command-line usage
- Automatic tile ordering generation from PFIDB files
- Integration with ParFlow PFTools package
- Support for big-endian systems
- Parallel processing for large datasets
- Additional validation tests with more domain sizes
- Performance optimizations
- PyPI package distribution

### Known Issues
- Tile ordering files (col_new.txt/row_new.txt) must be provided manually
- Currently assumes little-endian byte order
- No automatic validation of input file integrity

## Version History

### [1.0.0] - 2025-01-12
First public release with complete functionality and validation.

---

## Notes

### Original Fortran Version (2019)
The original Fortran implementation was created by Chen Yang to address the need for
redistributing CLM restart files when changing processor topologies in long ParFlow-CLM
simulations. The Fortran code served as the reference implementation for validation.

### Python Port (2025)
The Python implementation maintains 100% compatibility with the Fortran version while
providing a more accessible and maintainable codebase. All outputs are validated to
match the Fortran reference bit-for-bit.

### Future Development
This tool is designed for integration into the ParFlow ecosystem. Future versions may
be incorporated into the ParFlow PFTools package for seamless workflow integration.

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on how to contribute to this project.

## License

This project is licensed under the GNU Lesser General Public License v2.1 or later (LGPL-2.1+).
See [LICENSE](LICENSE) for details.

# CLM Restart Redistribution Tool

A Python tool for redistributing CLM (Community Land Model) restart files between different processor topologies in ParFlow simulations.

## Overview

When running long ParFlow-CLM coupled simulations, you may need to change the processor topology (e.g., from 4×4 to 6×6 processors) to continue a run. This tool redistributes CLM restart files to match the new domain decomposition, enabling seamless continuation of simulations with different parallel configurations.

## Credits

**Original Fortran Implementation**: [Chen Yang](https://github.com/aureliayang) (2019)

**Python Implementation**: ParFlow Community (2025)

This Python version maintains 100% compatibility with the original Fortran implementation, producing bit-for-bit identical outputs.

## Features

- ✅ **Accurate**: Produces bit-for-bit identical output to the original Fortran implementation
- ✅ **Robust**: Handles Fortran unformatted binary format correctly
- ✅ **Flexible**: Works with any domain size and processor topology
- ✅ **Validated**: Uses ParFlow's distribution algorithm
- ✅ **Fast**: Processes typical restart files in seconds

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/clm-restart-redistribution.git
cd clm-restart-redistribution

# No installation required - pure Python implementation
```

### Basic Usage

```python
from src.clm_restart import redistribute_clm_restart

# Redistribute CLM restart files from 4×4 to 6×6 processor topology
redistribute_clm_restart(
    nx=41, ny=41,                              # Domain size
    old_P=4, old_Q=4,                          # Old processor topology
    new_P=6, new_Q=6,                          # New processor topology
    old_restart_dir='./old_restart',           # Input directory
    new_restart_dir='./new_restart_output',    # Output directory
    col_row_file=('col_new.txt', 'row_new.txt'),  # Tile ordering (REQUIRED)
    restart_prefix='clm.rst.',                 # File prefix
    tstamp=0                                   # Timestamp
)
```

### Command Line Usage

```bash
# Run redistribution with the example data
python3 src/clm_restart.py

# Validate outputs
python3 tests/compare_outputs.py

# Visualize results
python3 src/visualize_restart.py --mode compare --dir1 output1 --dir2 output2
```

## Requirements

- Python 3.6+
- NumPy
- Matplotlib (for visualization)

```bash
pip install numpy matplotlib
```

## How It Works

### ParFlow's Domain Decomposition

ParFlow distributes a computational domain across processors using a specific algorithm:

```python
# For domain size nx and P processors in x-direction:
cells_per_proc = nx // P
remainder = nx % P

# First 'remainder' processors get one extra cell
for p in range(P):
    num_cells[p] = cells_per_proc + 1 if p < remainder else cells_per_proc
```

### Tile Ordering

**Critical discovery**: ParFlow uses **non-sequential tile ordering** in restart files based on its internal iteration pattern. This ordering is captured in `col_new.txt` and `row_new.txt` files, which must be provided for correct redistribution.

- Only ~20% of ranks use simple sequential (column-major) ordering
- The remaining ranks use irregular patterns specific to ParFlow's iteration
- These files can be generated from a reference restart or a short dummy run

### Generating col_new.txt / row_new.txt

Run a short ParFlow-CLM simulation with the **new** topology, then extract the tile ordering:

```python
from src.clm_restart import CLMRestartReader

reader = CLMRestartReader(10, 5)  # nsoil, nlevsno
nranks = 36  # For 6×6 topology

with open('col_new.txt', 'w') as cf, open('row_new.txt', 'w') as rf:
    for rank in range(nranks):
        data = reader.read(f'sample_restart/clm.rst.00000.{rank}')
        cf.write(' '.join(map(str, data['col'])) + '\n')
        rf.write(' '.join(map(str, data['row'])) + '\n')
```

## File Format

CLM restart files are Fortran unformatted binary files with the following structure:

- **Header**: timestamp, vegetation class, grid dimensions (nc, nr, nch)
- **Tile indices**: col[], row[] arrays defining which global cells belong to this rank
- **Scalar fields**: 14 fields (vegetation type, temperature, snow variables, etc.)
- **Layer fields**: 5 fields × 15 layers (soil temperature, moisture, ice content, etc.)

## Documentation

- **[User Guide](docs/USER_GUIDE.md)**: Detailed usage instructions
- **[Implementation Details](docs/IMPLEMENTATION.md)**: Technical documentation
- **[Examples](examples/)**: Sample data and configuration files

## Testing

The tool has been validated against the original Fortran implementation:

```bash
cd tests
python3 compare_outputs.py
```

Expected output:
```
======================================================================
✓ All files match perfectly!
  Python redistribution produces identical results to Fortran
======================================================================
```

## Performance

**Benchmark** (41×41 domain, 4×4 → 6×6):
- Read 16 input files: ~1 second
- Write 36 output files: ~2 seconds
- **Total**: ~3 seconds

Memory efficient - processes data rank-by-rank and scales to large domains.

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on how to contribute to this project.

## License

This project is licensed under the GNU Lesser General Public License v2.1 or later (LGPL-2.1+), consistent with ParFlow's licensing.

## Citation

If you use this tool in your research, please cite:

```bibtex
@software{clm_restart_redistribution,
  title = {CLM Restart Redistribution Tool},
  author = {Yang, Chen and ParFlow Community},
  year = {2025},
  url = {https://github.com/parflow/clm-restart-redistribution},
  note = {Python implementation of the original Fortran code by Chen Yang (2019)}
}
```

## Acknowledgments

- **Chen Yang** (https://github.com/aureliayang) - Original Fortran implementation (2019)
- **ParFlow Community** - Python implementation and ongoing development (2025)
- Designed for integration with [ParFlow](https://github.com/parflow/parflow)
- Validated against the original Fortran reference implementation

## Support

For questions, issues, or feature requests, please open an issue on GitHub.

## Related Projects

- [ParFlow](https://github.com/parflow/parflow) - Integrated hydrologic model
- [ParFlow PFTools](https://github.com/parflow/parflow/tree/master/pftools) - ParFlow Python tools
- [CLM](https://www.cesm.ucar.edu/models/clm/) - Community Land Model

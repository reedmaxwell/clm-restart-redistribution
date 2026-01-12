# User Guide

## Table of Contents

1. [Installation](#installation)
2. [Basic Usage](#basic-usage)
3. [Advanced Usage](#advanced-usage)
4. [Generating Tile Ordering Files](#generating-tile-ordering-files)
5. [Troubleshooting](#troubleshooting)

## Installation

### Requirements

- Python 3.6 or higher
- NumPy
- Matplotlib (optional, for visualization)

### Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/clm-restart-redistribution.git
cd clm-restart-redistribution

# Install dependencies
pip install numpy matplotlib
```

No installation is required - the tool can be used directly from the source directory.

## Basic Usage

### Scenario: Changing Processor Topology

You have completed a 100-year ParFlow-CLM simulation using a 4×4 processor topology and want to continue for another 100 years using a 6×6 topology.

#### Step 1: Prepare Tile Ordering Files

You need `col_new.txt` and `row_new.txt` for the **new** topology (6×6). Generate these by running a short dummy simulation with the new topology (see [Generating Tile Ordering Files](#generating-tile-ordering-files)).

#### Step 2: Run Redistribution

```python
from src.clm_restart import redistribute_clm_restart

redistribute_clm_restart(
    nx=41, ny=41,                              # Your domain size
    old_P=4, old_Q=4,                          # Old topology
    new_P=6, new_Q=6,                          # New topology
    old_restart_dir='./run1_restart',          # Directory with old restart files
    new_restart_dir='./run2_restart',          # Output directory
    col_row_file=('col_new.txt', 'row_new.txt'),  # Tile ordering files
    restart_prefix='clm.rst.',                 # Default prefix
    tstamp=876000                              # Your timestamp
)
```

#### Step 3: Validate (Optional)

```bash
python3 tests/compare_outputs.py --dir1 ./run2_restart --reference-dir ./known_good_restart
```

## Advanced Usage

### Using Different File Prefixes

If your restart files use a different prefix:

```python
redistribute_clm_restart(
    # ... other parameters ...
    restart_prefix='custom_clm_restart.',
    tstamp=0
)
```

### Processing Multiple Timestamps

```python
timestamps = [0, 1000, 2000, 3000]

for ts in timestamps:
    redistribute_clm_restart(
        nx=41, ny=41,
        old_P=4, old_Q=4,
        new_P=6, new_Q=6,
        old_restart_dir=f'./restart_ts{ts}',
        new_restart_dir=f'./restart_ts{ts}_redistributed',
        col_row_file=('col_new.txt', 'row_new.txt'),
        tstamp=ts
    )
```

### Reading Individual Restart Files

```python
from src.clm_restart import CLMRestartReader

# Initialize reader with soil layers info
reader = CLMRestartReader(nsoil=10, nlevsno=5)

# Read a restart file
data = reader.read('old_restart/clm.rst.00000.0')

# Access data
print(f"Grid size: {data['nc']} x {data['nr']}")
print(f"Number of cells: {data['nch']}")
print(f"Timestamp: {data['yr']}-{data['mo']}-{data['da']}")
print(f"Ground temperature: {data['t_grnd']}")
```

### Writing Custom Restart Files

```python
from src.clm_restart import CLMRestartWriter

writer = CLMRestartWriter(nsoil=10, nlevsno=5)

# Prepare your data dictionary
data = {
    'yr': 2000, 'mo': 1, 'da': 1,
    'hr': 0, 'mn': 0, 'ss': 0,
    'vclass': 1,
    'nc': 7, 'nr': 7, 'nch': 49,
    'col': col_array,
    'row': row_array,
    't_grnd': temperature_array,
    # ... other fields ...
}

writer.write('output/clm.rst.00000.0', data)
```

## Generating Tile Ordering Files

The `col_new.txt` and `row_new.txt` files define ParFlow's tile ordering for the **new** topology. Here are two methods to generate them:

### Method 1: From Existing Restart Files (Recommended)

If you have restart files from a previous run with the new topology:

```python
from src.clm_restart import CLMRestartReader

reader = CLMRestartReader(nsoil=10, nlevsno=5)
new_P, new_Q = 6, 6
nranks = new_P * new_Q

with open('col_new.txt', 'w') as cf, open('row_new.txt', 'w') as rf:
    for rank in range(nranks):
        data = reader.read(f'reference_restart/clm.rst.00000.{rank}')
        cf.write(' '.join(map(str, data['col'])) + '\n')
        rf.write(' '.join(map(str, data['row'])) + '\n')
```

### Method 2: From Dummy ParFlow Run

1. Set up a ParFlow-CLM run with the **new** topology (6×6)
2. Run for just 1 timestep (can use dummy/minimal forcing)
3. Extract tile ordering from the generated restart files using Method 1

Example ParFlow configuration:

```python
from parflow import Run

run = Run("dummy", __file__)

# Set the new topology
run.Process.Topology.P = 6
run.Process.Topology.Q = 6
run.Process.Topology.R = 1

# Set domain (same as your production run)
run.ComputationalGrid.NX = 41
run.ComputationalGrid.NY = 41
run.ComputationalGrid.NZ = 50

# Run for minimal time
run.TimingInfo.StopTime = 1.0
run.TimeStep.Type = 'Constant'
run.TimeStep.Value = 1.0

# Enable CLM to generate restart files
run.Solver.PrintCLM = True

# Run and generate restarts
run.write()
run.run()
```

Then extract tile ordering as shown in Method 1.

## Troubleshooting

### Issue: "FileNotFoundError: col_new.txt"

**Solution**: You must provide tile ordering files for the new topology. See [Generating Tile Ordering Files](#generating-tile-ordering-files).

### Issue: "Mismatch in number of ranks"

**Error message**: `"Col/row files have X ranks, expected Y"`

**Solution**: Ensure `col_new.txt` and `row_new.txt` have exactly `new_P × new_Q` lines (one per rank).

```bash
# Check line count
wc -l col_new.txt row_new.txt

# Should output: new_P * new_Q lines for each file
```

### Issue: Output files don't match expected values

**Possible causes**:
1. Wrong tile ordering files (must be for the **new** topology, not old)
2. Incorrect domain parameters (nx, ny)
3. Wrong old/new processor counts

**Debug steps**:
```python
# 1. Validate topology calculation
from src.clm_restart import calculate_processor_topology

old_topo = calculate_processor_topology(nx=41, ny=41, P=4, Q=4)
new_topo = calculate_processor_topology(nx=41, ny=41, P=6, Q=6)

print(f"Old topology: {old_topo}")
print(f"New topology: {new_topo}")

# 2. Visualize redistribution
python3 src/visualize_restart.py --mode compare --dir1 old_restart --dir2 new_restart
```

### Issue: "struct.error: unpack requires a buffer of X bytes"

**Solution**: This indicates a file format mismatch. Ensure:
1. Files are CLM restart files (not ParFlow .pfb files)
2. Files are not corrupted
3. Correct endianness (code assumes little-endian)

### Issue: Performance is slow

**Solutions**:
- Use PyPy instead of CPython for faster execution
- Process files in parallel (modify code to use multiprocessing)
- Ensure filesystem is fast (avoid network mounts for I/O-intensive operations)

## Best Practices

1. **Always validate**: Run comparison checks after redistribution
2. **Keep backups**: Never overwrite original restart files
3. **Document parameters**: Keep a record of nx, ny, P, Q for each run
4. **Test first**: Try redistribution on a single timestamp before batch processing
5. **Version control**: Track col_new.txt and row_new.txt with your simulation setup

## Examples

See the `examples/` directory for:
- Sample configuration files
- Example restart files
- Complete workflow scripts

## Getting Help

- Check [Implementation Details](IMPLEMENTATION.md) for technical information
- Review [examples/](../examples/) for working code
- Open an issue on GitHub for bugs or feature requests

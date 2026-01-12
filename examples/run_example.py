#!/usr/bin/env python3
"""
Complete Example: CLM Restart Redistribution

This script demonstrates how to redistribute CLM restart files from one
processor topology to another (e.g., 4×4 → 6×6).

Original Fortran implementation by Chen Yang (https://github.com/aureliayang)
Python implementation by ParFlow Community

Usage:
    python3 run_example.py
"""

import os
import sys

# Add src to path if running from examples directory
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.clm_restart import (
    redistribute_clm_restart,
    calculate_processor_topology,
    CLMRestartReader
)


def example_basic_redistribution():
    """
    Example 1: Basic redistribution from 4×4 to 6×6 topology
    """
    print("=" * 70)
    print("Example 1: Basic Redistribution (4×4 → 6×6)")
    print("=" * 70)

    # Define domain parameters
    nx, ny = 41, 41              # Domain size
    old_P, old_Q = 4, 4          # Old processor topology
    new_P, new_Q = 6, 6          # New processor topology

    # File paths
    old_restart_dir = 'sample_data/old_restart'
    new_restart_dir = 'output/new_restart'
    col_row_file = ('col_new.txt', 'row_new.txt')

    # Create output directory
    os.makedirs(new_restart_dir, exist_ok=True)

    print(f"\nDomain: {nx} × {ny}")
    print(f"Old topology: {old_P} × {old_Q} = {old_P * old_Q} processors")
    print(f"New topology: {new_P} × {new_Q} = {new_P * new_Q} processors")
    print(f"\nInput directory: {old_restart_dir}")
    print(f"Output directory: {new_restart_dir}")
    print(f"Tile ordering files: {col_row_file}")

    # Check if required files exist
    if not os.path.exists(old_restart_dir):
        print(f"\n⚠️  Error: Input directory '{old_restart_dir}' not found!")
        print("Please ensure you're running this script from the examples/ directory.")
        return False

    if not os.path.exists(col_row_file[0]) or not os.path.exists(col_row_file[1]):
        print(f"\n⚠️  Warning: Tile ordering files not found!")
        print("The redistribution will use sequential ordering (may not match ParFlow).")
        col_row_file = None

    print("\n" + "-" * 70)
    print("Starting redistribution...")
    print("-" * 70)

    try:
        # Run redistribution
        redistribute_clm_restart(
            nx=nx, ny=ny,
            old_P=old_P, old_Q=old_Q,
            new_P=new_P, new_Q=new_Q,
            old_restart_dir=old_restart_dir,
            new_restart_dir=new_restart_dir,
            col_row_file=col_row_file,
            restart_prefix='clm.rst.',
            tstamp=0
        )

        print("\n✓ Redistribution completed successfully!")
        print(f"Output files written to: {new_restart_dir}/")

        # Count output files
        output_files = [f for f in os.listdir(new_restart_dir) if f.startswith('clm.rst.')]
        print(f"Generated {len(output_files)} restart files")

        return True

    except Exception as e:
        print(f"\n✗ Error during redistribution: {e}")
        import traceback
        traceback.print_exc()
        return False


def example_topology_calculation():
    """
    Example 2: Understanding processor topology
    """
    print("\n" + "=" * 70)
    print("Example 2: Understanding Processor Topology")
    print("=" * 70)

    nx, ny = 41, 41

    # Calculate topology for different processor counts
    topologies = [
        (4, 4, "Old configuration"),
        (6, 6, "New configuration"),
        (8, 8, "Larger scale"),
    ]

    for P, Q, description in topologies:
        topo = calculate_processor_topology(nx, ny, P, Q)

        print(f"\n{description}: {P} × {Q} = {P * Q} processors")
        print(f"  X-direction: {topo['nc']} cells per processor")
        print(f"  Y-direction: {topo['nr']} cells per processor")
        print(f"  Total subdomains: {len(topo['nc'])} × {len(topo['nr'])} = {len(topo['nc']) * len(topo['nr'])}")


def example_read_restart_file():
    """
    Example 3: Reading and inspecting a restart file
    """
    print("\n" + "=" * 70)
    print("Example 3: Reading and Inspecting Restart Files")
    print("=" * 70)

    # Path to a sample restart file
    restart_file = 'sample_data/old_restart/clm.rst.00000.0'

    if not os.path.exists(restart_file):
        print(f"\n⚠️  Sample file not found: {restart_file}")
        return

    print(f"\nReading: {restart_file}")

    # Initialize reader (10 soil layers, 5 snow layers is common for CLM)
    reader = CLMRestartReader(nsoil=10, nlevsno=5)

    try:
        # Read the file
        data = reader.read(restart_file)

        # Display metadata
        print("\n--- Metadata ---")
        print(f"Date/Time: {data['yr']}/{data['mo']:02d}/{data['da']:02d} "
              f"{data['hr']:02d}:{data['mn']:02d}:{data['ss']:02d}")
        print(f"Vegetation class: {data['vclass']}")
        print(f"Grid dimensions: {data['nc']} × {data['nr']}")
        print(f"Number of cells: {data['nch']}")

        # Display grid coverage
        print("\n--- Grid Coverage ---")
        print(f"Column range: {data['col'].min()} to {data['col'].max()}")
        print(f"Row range: {data['row'].min()} to {data['row'].max()}")

        # Display some field statistics
        print("\n--- Field Statistics ---")
        print(f"Ground temperature (t_grnd):")
        print(f"  Min: {data['t_grnd'].min():.2f} K")
        print(f"  Max: {data['t_grnd'].max():.2f} K")
        print(f"  Mean: {data['t_grnd'].mean():.2f} K")

        if 'h2osoi_liq' in data:
            print(f"\nSoil liquid water (h2osoi_liq):")
            print(f"  Shape: {data['h2osoi_liq'].shape} (cells × layers)")
            print(f"  Min: {data['h2osoi_liq'].min():.4f}")
            print(f"  Max: {data['h2osoi_liq'].max():.4f}")

        print("\n✓ File read successfully!")

    except Exception as e:
        print(f"\n✗ Error reading file: {e}")
        import traceback
        traceback.print_exc()


def example_generate_tile_ordering():
    """
    Example 4: Generating tile ordering files from existing restarts
    """
    print("\n" + "=" * 70)
    print("Example 4: Generating Tile Ordering Files")
    print("=" * 70)

    print("\nThis example shows how to extract tile ordering from existing restart files.")
    print("These col_new.txt and row_new.txt files are essential for correct redistribution.")

    # Example restart directory (would be from a run with NEW topology)
    reference_dir = 'sample_data/reference_restart_6x6'
    new_P, new_Q = 6, 6
    nranks = new_P * new_Q

    print(f"\nTo generate tile ordering for {new_P}×{new_Q} topology:")
    print(f"1. Run a short ParFlow-CLM simulation with the NEW topology")
    print(f"2. Use the restart files from that run to extract ordering")

    print("\nExample code:")
    print("-" * 70)
    code_example = '''
from src.clm_restart import CLMRestartReader

reader = CLMRestartReader(nsoil=10, nlevsno=5)
new_P, new_Q = 6, 6
nranks = new_P * new_Q

with open('col_new.txt', 'w') as cf, open('row_new.txt', 'w') as rf:
    for rank in range(nranks):
        data = reader.read(f'reference_restart/clm.rst.00000.{rank}')
        cf.write(' '.join(map(str, data['col'])) + '\\n')
        rf.write(' '.join(map(str, data['row'])) + '\\n')

print("Tile ordering files generated!")
'''
    print(code_example)
    print("-" * 70)


def main():
    """
    Run all examples
    """
    print("\n")
    print("*" * 70)
    print("CLM Restart Redistribution - Complete Examples")
    print("*" * 70)
    print("\nOriginal Fortran: Chen Yang (https://github.com/aureliayang)")
    print("Python Version: ParFlow Community")
    print("*" * 70)

    # Change to examples directory if needed
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)

    # Run examples
    example_topology_calculation()
    example_read_restart_file()
    example_generate_tile_ordering()

    # Run redistribution (may not work without proper tile ordering files)
    print("\n")
    success = example_basic_redistribution()

    # Summary
    print("\n" + "=" * 70)
    print("Examples Complete!")
    print("=" * 70)

    if success:
        print("\n✓ All examples ran successfully!")
        print("\nNext steps:")
        print("  1. Check the output in examples/output/new_restart/")
        print("  2. Run validation: python3 ../tests/compare_outputs.py")
        print("  3. Visualize results: python3 ../src/visualize_restart.py")
    else:
        print("\n⚠️  Some examples encountered issues.")
        print("This is expected if running without the full dataset.")
        print("\nTo run successfully, ensure you have:")
        print("  - Sample restart files in sample_data/old_restart/")
        print("  - Tile ordering files: col_new.txt and row_new.txt")

    print("\nFor more information, see:")
    print("  - docs/USER_GUIDE.md")
    print("  - docs/IMPLEMENTATION.md")
    print("  - README.md")
    print("\n")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Validate ParFlow topology distribution algorithm.

This script demonstrates that we can calculate the processor topology
directly from nx, ny, P, Q without needing to run pfdist or inspect files.
"""

import numpy as np


def calculate_processor_topology(nx, ny, P, Q):
    """
    Calculate processor topology using ParFlow's distribution algorithm.

    Args:
        nx: Total domain cells in x-direction
        ny: Total domain cells in y-direction
        P: Number of processors in x-direction
        Q: Number of processors in y-direction

    Returns:
        nc0: Array of cell counts per processor in x-direction
        nr0: Array of cell counts per processor in y-direction
    """
    # Base subgrid size (floor division)
    mg_nx = nx // P
    mg_ny = ny // Q

    # Remainder cells
    rm_nx = nx % P
    rm_ny = ny % Q

    # Distribution: first rm_nx processors get mg_nx+1 cells, rest get mg_nx
    nc0 = np.array([mg_nx + 1 if p < rm_nx else mg_nx for p in range(P)])
    nr0 = np.array([mg_ny + 1 if q < rm_ny else mg_ny for q in range(Q)])

    return nc0, nr0


def calculate_rank_info(rank, P, Q, nc0, nr0):
    """
    Calculate subdomain information for a specific rank.

    Args:
        rank: MPI rank number
        P: Number of processors in x-direction
        Q: Number of processors in y-direction
        nc0: Array of cell counts per processor in x
        nr0: Array of cell counts per processor in y

    Returns:
        Dictionary with rank subdomain information
    """
    # Convert rank to grid position (matches Fortran: conc = mod(rank,P)+1)
    conc = rank % P  # 0-based
    conr = rank // P  # 0-based (note: Fortran uses rank/Q which truncates)

    # Get cell counts for this processor
    nc = nc0[conc]
    nr = nr0[conr]
    nch = nc * nr

    # Calculate starting indices
    nx = np.sum(nc0)
    ny = np.sum(nr0)
    mg_nx = nx // P
    mg_ny = ny // Q
    rm_nx = nx % P
    rm_ny = ny % Q

    ix_start = conc * mg_nx + min(conc, rm_nx)
    iy_start = conr * mg_ny + min(conr, rm_ny)

    return {
        'rank': rank,
        'conc': conc,
        'conr': conr,
        'nc': nc,
        'nr': nr,
        'nch': nch,
        'ix_start': ix_start,
        'iy_start': iy_start,
        'ix_end': ix_start + nc,
        'iy_end': iy_start + nr
    }


def print_topology(nx, ny, P, Q):
    """Print topology information."""
    nc0, nr0 = calculate_processor_topology(nx, ny, P, Q)

    print(f"\n{'='*70}")
    print(f"Domain: {nx} × {ny}")
    print(f"Processors: {P} × {Q} = {P*Q} ranks")
    print(f"{'='*70}")

    print(f"\nX-direction topology (P={P}):")
    print(f"  Base cells per processor: {nx // P}")
    print(f"  Remainder: {nx % P}")
    print(f"  Distribution: {list(nc0)}")
    print(f"  Verification: sum = {np.sum(nc0)} (should be {nx})")

    print(f"\nY-direction topology (Q={Q}):")
    print(f"  Base cells per processor: {ny // Q}")
    print(f"  Remainder: {ny % Q}")
    print(f"  Distribution: {list(nr0)}")
    print(f"  Verification: sum = {np.sum(nr0)} (should be {ny})")

    # Show a few example ranks
    print(f"\nExample rank subdomains:")
    print(f"{'Rank':<6} {'conc':<6} {'conr':<6} {'nc':<6} {'nr':<6} {'nch':<8} {'X range':<15} {'Y range':<15}")
    print("-" * 70)

    example_ranks = [0, 1, P, P*Q-1]
    for rank in example_ranks:
        if rank < P * Q:
            info = calculate_rank_info(rank, P, Q, nc0, nr0)
            x_range = f"{info['ix_start']:3d}-{info['ix_end']:3d}"
            y_range = f"{info['iy_start']:3d}-{info['iy_end']:3d}"
            print(f"{info['rank']:<6} {info['conc']:<6} {info['conr']:<6} "
                  f"{info['nc']:<6} {info['nr']:<6} {info['nch']:<8} "
                  f"{x_range:<15} {y_range:<15}")


def validate_against_input_txt():
    """Validate against the example in input.txt."""
    print("\n" + "="*70)
    print("VALIDATION: Little Washita Example (from input.txt)")
    print("="*70)

    # From input.txt:
    # 41 41   nx and ny
    # 4 4     old P and Q
    # 6 6     new P and Q
    # 7 7 7 7 7 6   new topology in x direction
    # 7 7 7 7 7 6   new topology in y direction

    nx, ny = 41, 41

    # Test old topology (4x4)
    print("\nOLD TOPOLOGY (4 × 4):")
    nc0_old, nr0_old = calculate_processor_topology(nx, ny, 4, 4)
    print(f"  X: {list(nc0_old)}")
    print(f"  Y: {list(nr0_old)}")

    # Test new topology (6x6)
    print("\nNEW TOPOLOGY (6 × 6):")
    nc0_new, nr0_new = calculate_processor_topology(nx, ny, 6, 6)
    expected_x = [7, 7, 7, 7, 7, 6]
    expected_y = [7, 7, 7, 7, 7, 6]

    print(f"  X calculated: {list(nc0_new)}")
    print(f"  X expected:   {expected_x}")
    print(f"  ✓ MATCH!" if list(nc0_new) == expected_x else "  ✗ MISMATCH!")

    print(f"  Y calculated: {list(nr0_new)}")
    print(f"  Y expected:   {expected_y}")
    print(f"  ✓ MATCH!" if list(nr0_new) == expected_y else "  ✗ MISMATCH!")

    return list(nc0_new) == expected_x and list(nr0_new) == expected_y


if __name__ == "__main__":
    print("\n" + "="*70)
    print("ParFlow Processor Topology Calculator")
    print("="*70)

    # Validate against known example
    success = validate_against_input_txt()

    # Show detailed topology for various cases
    test_cases = [
        (40, 40, 4, 4, "Even distribution"),
        (41, 41, 4, 4, "Uneven - 1 remainder"),
        (41, 41, 6, 6, "Little Washita new topology"),
        (100, 50, 8, 4, "Rectangular domain"),
    ]

    for nx, ny, P, Q, description in test_cases:
        print(f"\n\nCase: {description}")
        print_topology(nx, ny, P, Q)

    # Summary
    print("\n" + "="*70)
    if success:
        print("✓ VALIDATION SUCCESSFUL!")
        print("  The calculated topology matches the input.txt example.")
        print("  The ParFlow distribution formula is correct!")
    else:
        print("✗ VALIDATION FAILED!")
        print("  The calculated topology does not match input.txt")
    print("="*70 + "\n")

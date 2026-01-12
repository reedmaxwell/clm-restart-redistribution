#!/usr/bin/env python3
"""
Compare Python-generated restart files with Fortran-generated ones.
"""

import numpy as np
from pathlib import Path
from clm_restart import CLMRestartReader

def compare_restart_files(file1: Path, file2: Path, nlevsoi=10, nlevsno=5):
    """Compare two restart files and report differences."""
    reader = CLMRestartReader(nlevsoi, nlevsno)

    print(f"\nComparing:")
    print(f"  File 1: {file1}")
    print(f"  File 2: {file2}")

    # Read both files
    data1 = reader.read(file1)
    data2 = reader.read(file2)

    errors = []
    warnings = []

    # Check metadata
    for key in ['yr', 'mo', 'da', 'hr', 'mn', 'ss', 'vclass', 'nc', 'nr', 'nch', 'istep']:
        if data1[key] != data2[key]:
            errors.append(f"  {key}: {data1[key]} != {data2[key]}")

    # Check integer arrays
    for key in ['col', 'row', 'vegt', 'snl']:
        if not np.array_equal(data1[key], data2[key]):
            diff_count = np.sum(data1[key] != data2[key])
            errors.append(f"  {key}: {diff_count} differences")

    # Check float arrays
    float_keys = ['fgrd', 't_grnd', 't_veg', 'h2osno', 'snowage', 'snowdp',
                  'h2ocan', 'frac_sno', 'elai', 'esai', 'xerr', 'zerr',
                  'dz', 'z', 'zi', 't_soisno', 'h2osoi_liq', 'h2osoi_ice']

    for key in float_keys:
        if not np.allclose(data1[key], data2[key], rtol=1e-14, atol=1e-14):
            max_diff = np.abs(data1[key] - data2[key]).max()
            max_rel_diff = np.abs((data1[key] - data2[key]) / (data1[key] + 1e-30)).max()

            if max_diff < 1e-10:
                warnings.append(f"  {key}: max diff = {max_diff:.2e} (acceptable)")
            else:
                errors.append(f"  {key}: max diff = {max_diff:.2e}, max rel diff = {max_rel_diff:.2e}")

    # Print results
    if errors:
        print("\n  Errors found:")
        for err in errors:
            print(err)

    if warnings:
        print("\n  Warnings (minor differences):")
        for warn in warnings:
            print(warn)

    if not errors and not warnings:
        print("  ✓ Files match perfectly!")
        return True
    elif not errors:
        print("  ✓ Files match (with minor acceptable differences)")
        return True
    else:
        print("  ✗ Files differ significantly")
        return False


def main():
    """Compare all Python-generated files with Fortran-generated ones."""
    python_dir = Path('new_restart_python')
    fortran_dir = Path('new_restart')

    print("="*70)
    print("Comparing Python vs Fortran Generated Restart Files")
    print("="*70)

    # Get list of files
    python_files = sorted(python_dir.glob('clm.rst.00000.*'))
    fortran_files = sorted(fortran_dir.glob('clm.rst.00000.*'))

    print(f"\nPython files: {len(python_files)}")
    print(f"Fortran files: {len(fortran_files)}")

    if len(python_files) != len(fortran_files):
        print(f"\n✗ Different number of files!")
        return False

    # Compare each pair
    all_match = True
    for py_file, f_file in zip(python_files, fortran_files):
        match = compare_restart_files(py_file, f_file)
        if not match:
            all_match = False

    # Summary
    print("\n" + "="*70)
    if all_match:
        print("✓ All files match!")
        print("  Python redistribution produces identical results to Fortran")
    else:
        print("✗ Some files differ")
        print("  There may be issues with the redistribution logic")
    print("="*70 + "\n")

    return all_match


if __name__ == '__main__':
    import sys
    success = main()
    sys.exit(0 if success else 1)

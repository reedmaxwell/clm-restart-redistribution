#!/usr/bin/env python3
"""
Visualize CLM restart file data.

This script helps visualize and compare restart files to understand
the data distribution and identify differences.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from pathlib import Path
from clm_restart import CLMRestartReader, calculate_processor_topology, get_rank_subdomain


def read_and_assemble_domain(restart_dir: str,
                             restart_prefix: str = 'clm.rst.',
                             tstamp: int = 0,
                             nx: int = 41,
                             ny: int = 41,
                             P: int = 6,
                             Q: int = 6,
                             nlevsoi: int = 10,
                             nlevsno: int = 5):
    """
    Read all restart files and assemble into global 2D arrays.

    Returns a dictionary with 2D arrays for each variable.
    """
    reader = CLMRestartReader(nlevsoi, nlevsno)
    topology = calculate_processor_topology(nx, ny, P, Q)
    nranks = P * Q

    # Initialize global arrays
    global_data = {}

    scalar_fields = ['vegt', 'fgrd', 't_grnd', 't_veg', 'h2osno',
                    'snowage', 'snowdp', 'h2ocan', 'frac_sno',
                    'elai', 'esai', 'snl', 'xerr', 'zerr']

    for field in scalar_fields:
        global_data[field] = np.zeros((nx, ny))

    # Also create arrays for soil layer data (just top layer for visualization)
    layer_fields = ['t_soisno', 'h2osoi_liq', 'h2osoi_ice']
    for field in layer_fields:
        global_data[field + '_top'] = np.zeros((nx, ny))

    print(f"Reading {nranks} restart files from {restart_dir}...")

    # Read each rank's file
    for rank in range(nranks):
        filepath = Path(restart_dir) / f"{restart_prefix}{tstamp:05d}.{rank}"

        if not filepath.exists():
            print(f"Warning: {filepath} not found")
            continue

        data = reader.read(filepath)
        subdomain = get_rank_subdomain(rank, topology)

        # Map tiles to global grid
        for i in range(data['nch']):
            col_local = data['col'][i] - 1  # Convert to 0-based
            row_local = data['row'][i] - 1

            col_global = subdomain['ix_start'] + col_local
            row_global = subdomain['iy_start'] + row_local

            # Scalar fields
            for field in scalar_fields:
                global_data[field][col_global, row_global] = data[field][i]

            # Top soil layer
            for field in layer_fields:
                # Get top active soil layer (skip snow layers)
                global_data[field + '_top'][col_global, row_global] = data[field][i, nlevsno]

    print(f"✓ Assembled {nx}×{ny} domain")
    return global_data


def plot_field(ax, data, title, cmap='viridis', vmin=None, vmax=None):
    """Plot a 2D field with colorbar."""
    im = ax.imshow(data.T, origin='lower', cmap=cmap,
                   aspect='equal', vmin=vmin, vmax=vmax)
    ax.set_title(title)
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    plt.colorbar(im, ax=ax)
    return im


def visualize_single_restart(restart_dir: str,
                             output_file: str = 'restart_visualization.png',
                             **kwargs):
    """
    Create a comprehensive visualization of a single restart dataset.
    """
    # Read and assemble data
    data = read_and_assemble_domain(restart_dir, **kwargs)

    # Create figure with multiple subplots
    fig = plt.figure(figsize=(20, 12))
    gs = GridSpec(3, 4, figure=fig, hspace=0.3, wspace=0.3)

    # Plot various fields
    plots = [
        ('t_grnd', 'Ground Temperature [K]', 'RdYlBu_r'),
        ('t_veg', 'Vegetation Temperature [K]', 'RdYlBu_r'),
        ('h2osno', 'Snow Water Equivalent [mm]', 'Blues'),
        ('snowdp', 'Snow Depth [m]', 'Blues'),
        ('h2ocan', 'Canopy Water [mm]', 'Greens'),
        ('elai', 'Leaf Area Index', 'YlGn'),
        ('esai', 'Stem Area Index', 'YlGn'),
        ('frac_sno', 'Snow Fraction', 'Blues'),
        ('t_soisno_top', 'Top Soil Temperature [K]', 'RdYlBu_r'),
        ('h2osoi_liq_top', 'Top Soil Liquid Water [kg/m²]', 'Blues'),
        ('h2osoi_ice_top', 'Top Soil Ice [kg/m²]', 'Purples'),
        ('vegt', 'Vegetation Type', 'tab20'),
    ]

    for idx, (field, title, cmap) in enumerate(plots):
        row = idx // 4
        col = idx % 4
        ax = fig.add_subplot(gs[row, col])

        if field in data:
            plot_field(ax, data[field], title, cmap)
        else:
            ax.text(0.5, 0.5, f'{field}\nnot found',
                   ha='center', va='center', transform=ax.transAxes)

    plt.suptitle(f'CLM Restart File Visualization: {restart_dir}',
                fontsize=16, y=0.995)

    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"\n✓ Saved visualization to: {output_file}")
    plt.close()


def compare_two_restarts(dir1: str, dir2: str,
                        label1: str = "Dataset 1",
                        label2: str = "Dataset 2",
                        output_file: str = 'restart_comparison.png',
                        **kwargs):
    """
    Compare two restart datasets side-by-side with difference plots.
    """
    print(f"\nComparing:")
    print(f"  {label1}: {dir1}")
    print(f"  {label2}: {dir2}")

    # Read both datasets
    data1 = read_and_assemble_domain(dir1, **kwargs)
    data2 = read_and_assemble_domain(dir2, **kwargs)

    # Fields to compare
    fields = [
        ('t_grnd', 'Ground Temperature [K]', 'RdYlBu_r'),
        ('h2osno', 'Snow Water Equivalent [mm]', 'Blues'),
        ('elai', 'Leaf Area Index', 'YlGn'),
        ('t_soisno_top', 'Top Soil Temperature [K]', 'RdYlBu_r'),
    ]

    # Create figure
    fig = plt.figure(figsize=(20, 4 * len(fields)))
    gs = GridSpec(len(fields), 3, figure=fig, hspace=0.3, wspace=0.3)

    for idx, (field, title, cmap) in enumerate(fields):
        if field not in data1 or field not in data2:
            continue

        # Get data
        d1 = data1[field]
        d2 = data2[field]
        diff = d2 - d1

        # Use same color scale for both datasets
        vmin = min(d1.min(), d2.min())
        vmax = max(d1.max(), d2.max())

        # Plot dataset 1
        ax1 = fig.add_subplot(gs[idx, 0])
        plot_field(ax1, d1, f'{label1}\n{title}', cmap, vmin, vmax)

        # Plot dataset 2
        ax2 = fig.add_subplot(gs[idx, 1])
        plot_field(ax2, d2, f'{label2}\n{title}', cmap, vmin, vmax)

        # Plot difference
        ax3 = fig.add_subplot(gs[idx, 2])
        diff_max = max(abs(diff.min()), abs(diff.max()))
        plot_field(ax3, diff, f'Difference ({label2} - {label1})\n{title}',
                  'RdBu_r', -diff_max, diff_max)

        # Add statistics
        stats_text = (f'Max diff: {diff.max():.3e}\n'
                     f'Min diff: {diff.min():.3e}\n'
                     f'RMSE: {np.sqrt(np.mean(diff**2)):.3e}')
        ax3.text(1.05, 0.5, stats_text, transform=ax3.transAxes,
                verticalalignment='center', fontsize=9,
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    plt.suptitle(f'Restart Comparison: {label1} vs {label2}',
                fontsize=16, y=0.995)

    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"\n✓ Saved comparison to: {output_file}")
    plt.close()


def plot_rank_coverage(restart_dir: str,
                       output_file: str = 'rank_coverage.png',
                       nx: int = 41,
                       ny: int = 41,
                       P: int = 6,
                       Q: int = 6,
                       **kwargs):
    """
    Visualize which rank owns each grid cell (helpful for debugging).
    """
    topology = calculate_processor_topology(nx, ny, P, Q)
    nranks = P * Q

    # Create array showing rank ownership
    rank_map = np.zeros((nx, ny), dtype=int)

    for rank in range(nranks):
        subdomain = get_rank_subdomain(rank, topology)
        ix_start = subdomain['ix_start']
        iy_start = subdomain['iy_start']
        nc = subdomain['nc']
        nr = subdomain['nr']

        rank_map[ix_start:ix_start+nc, iy_start:iy_start+nr] = rank

    # Plot
    fig, ax = plt.subplots(figsize=(10, 10))
    im = ax.imshow(rank_map.T, origin='lower', cmap='tab20',
                   aspect='equal', vmin=0, vmax=nranks-1)

    # Add grid lines at rank boundaries
    for rank in range(nranks):
        subdomain = get_rank_subdomain(rank, topology)
        ix = subdomain['ix_start']
        iy = subdomain['iy_start']
        nc = subdomain['nc']
        nr = subdomain['nr']

        # Draw rectangle
        from matplotlib.patches import Rectangle
        rect = Rectangle((ix-0.5, iy-0.5), nc, nr,
                        linewidth=2, edgecolor='black', facecolor='none')
        ax.add_patch(rect)

        # Add rank label in center
        ax.text(ix + nc/2, iy + nr/2, str(rank),
               ha='center', va='center', fontsize=10,
               bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    ax.set_title(f'Processor Rank Coverage ({P}×{Q} = {nranks} ranks)\n'
                f'Domain: {nx}×{ny}', fontsize=14)
    ax.set_xlabel('X')
    ax.set_ylabel('Y')

    plt.colorbar(im, ax=ax, label='Rank ID')
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"\n✓ Saved rank coverage map to: {output_file}")
    plt.close()


def visualize_single_rank(filepath: str,
                         output_file: str = 'single_rank.png',
                         nlevsoi: int = 10,
                         nlevsno: int = 5):
    """
    Visualize data from a single restart file (one rank).
    """
    reader = CLMRestartReader(nlevsoi, nlevsno)
    data = reader.read(filepath)

    nc, nr = data['nc'], data['nr']

    # Reshape tile data to 2D grid
    def reshape_to_grid(tile_data):
        grid = np.zeros((nc, nr))
        for i in range(data['nch']):
            col = data['col'][i] - 1
            row = data['row'][i] - 1
            grid[col, row] = tile_data[i]
        return grid

    # Create figure
    fig = plt.figure(figsize=(20, 12))
    gs = GridSpec(3, 4, figure=fig, hspace=0.3, wspace=0.3)

    plots = [
        ('t_grnd', 'Ground Temperature [K]', 'RdYlBu_r'),
        ('t_veg', 'Vegetation Temperature [K]', 'RdYlBu_r'),
        ('h2osno', 'Snow Water Equivalent [mm]', 'Blues'),
        ('snowdp', 'Snow Depth [m]', 'Blues'),
        ('h2ocan', 'Canopy Water [mm]', 'Greens'),
        ('elai', 'Leaf Area Index', 'YlGn'),
        ('esai', 'Stem Area Index', 'YlGn'),
        ('frac_sno', 'Snow Fraction', 'Blues'),
        ('vegt', 'Vegetation Type', 'tab20'),
    ]

    for idx, (field, title, cmap) in enumerate(plots):
        if idx >= 12:
            break
        row = idx // 4
        col = idx % 4
        ax = fig.add_subplot(gs[row, col])

        if field in data:
            grid_data = reshape_to_grid(data[field])
            plot_field(ax, grid_data, title, cmap)

    # Add col/row indices as text
    ax = fig.add_subplot(gs[2, 3])
    ax.text(0.1, 0.9, 'Col indices (first 20):', transform=ax.transAxes, fontsize=10)
    ax.text(0.1, 0.8, str(list(data['col'][:20])), transform=ax.transAxes, fontsize=8, family='monospace')
    ax.text(0.1, 0.6, 'Row indices (first 20):', transform=ax.transAxes, fontsize=10)
    ax.text(0.1, 0.5, str(list(data['row'][:20])), transform=ax.transAxes, fontsize=8, family='monospace')
    ax.text(0.1, 0.3, f'Grid: {nc}×{nr} = {data["nch"]} cells', transform=ax.transAxes, fontsize=10)
    ax.text(0.1, 0.2, f'Date: {data["yr"]}-{data["mo"]:02d}-{data["da"]:02d}', transform=ax.transAxes, fontsize=10)
    ax.axis('off')

    plt.suptitle(f'Single Rank Visualization: {Path(filepath).name}', fontsize=16)
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"\n✓ Saved visualization to: {output_file}")
    plt.close()


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Visualize CLM restart files')
    parser.add_argument('--mode', choices=['single', 'compare', 'rank', 'coverage'],
                       default='compare',
                       help='Visualization mode')
    parser.add_argument('--dir1', default='new_restart_python',
                       help='First restart directory (or only directory for single mode)')
    parser.add_argument('--dir2', default='new_restart',
                       help='Second restart directory (for compare mode)')
    parser.add_argument('--label1', default='Python',
                       help='Label for first dataset')
    parser.add_argument('--label2', default='Fortran',
                       help='Label for second dataset')
    parser.add_argument('--rank-file',
                       help='Path to single rank file (for rank mode)')
    parser.add_argument('--output', default='visualization.png',
                       help='Output filename')
    parser.add_argument('--nx', type=int, default=41, help='Domain size X')
    parser.add_argument('--ny', type=int, default=41, help='Domain size Y')
    parser.add_argument('--P', type=int, default=6, help='Processors in X')
    parser.add_argument('--Q', type=int, default=6, help='Processors in Y')

    args = parser.parse_args()

    kwargs = {
        'nx': args.nx,
        'ny': args.ny,
        'P': args.P,
        'Q': args.Q,
        'nlevsoi': 10,
        'nlevsno': 5
    }

    print("\n" + "="*70)
    print("CLM Restart File Visualization Tool")
    print("="*70)

    if args.mode == 'single':
        visualize_single_restart(args.dir1, args.output, **kwargs)

    elif args.mode == 'compare':
        compare_two_restarts(args.dir1, args.dir2,
                           args.label1, args.label2,
                           args.output, **kwargs)

    elif args.mode == 'rank':
        if not args.rank_file:
            print("Error: --rank-file required for rank mode")
        else:
            visualize_single_rank(args.rank_file, args.output)

    elif args.mode == 'coverage':
        plot_rank_coverage(args.dir1, args.output, **kwargs)

    print("\n" + "="*70)
    print("Done!")
    print("="*70 + "\n")

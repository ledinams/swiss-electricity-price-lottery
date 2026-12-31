"""Functions which are used in several notebooks of the project 'The Electricity Price Lottery'.

The functions for the maps are developed and explained step by step in notebook 4
(04_exploratory_data_analysis.ipynb). They are stored here so that notebooks 6 and 7
can use them without repeating the code.
"""
import json

import numpy as np
from matplotlib.collections import PatchCollection
from matplotlib.patches import Patch, PathPatch
from matplotlib.path import Path as MplPath

# Colour classes of the maps: deviation in Rp./kWh (blue = cheaper, red = more expensive)
CLASS_BOUNDS = [-5, -2.5, -1, 1, 2.5, 5]
CLASS_COLORS = ['#1757ac', '#4a94e8', '#a9cdf5', '#dedee3', '#f2aeae', '#e86566', '#b3282a']


def format_p(p):
    """Return a p-value as text. Very small p-values are reported as '< 0.001'."""
    return '< 0.001' if p < 0.001 else f'{p:.3f}'


def stars(p):
    """Return the usual symbols for the level of significance."""
    return '***' if p < 0.001 else '**' if p < 0.01 else '*' if p < 0.05 else ''


def wgs84_to_lv95(lon, lat):
    """Convert WGS84 coordinates (degrees) to the Swiss coordinate system LV95 (metres).

    Approximation formulas of swisstopo (accuracy about 1 metre).
    """
    lon, lat = np.asarray(lon, dtype=float), np.asarray(lat, dtype=float)
    phi = (lat * 3600 - 169028.66) / 10000
    lam = (lon * 3600 - 26782.5) / 10000
    east = (2600072.37 + 211455.93 * lam - 10938.51 * lam * phi
            - 0.36 * lam * phi**2 - 44.54 * lam**3)
    north = (1200147.07 + 308807.95 * phi + 3745.25 * lam**2 + 76.63 * phi**2
             - 194.56 * lam**2 * phi + 119.79 * phi**3)
    return east, north


def load_municipality_paths(geojson_file):
    """Read the municipality boundaries (GeoJSON, WGS84) and return matplotlib paths in LV95.

    Returns a dictionary {municipality number: matplotlib path}.
    """
    with open(geojson_file, encoding='utf-8') as f:
        geojson = json.load(f)

    paths = {}
    for feature in geojson['features']:
        geometry = feature['geometry']
        parts = geometry['coordinates'] if geometry['type'] == 'MultiPolygon' else [geometry['coordinates']]
        vertices, codes = [], []
        for part in parts:
            for ring in part:
                ring = np.array(ring)
                east, north = wgs84_to_lv95(ring[:, 0], ring[:, 1])
                vertices.extend(np.column_stack([east, north]).tolist())
                codes.extend([MplPath.MOVETO] + [MplPath.LINETO] * (len(ring) - 2) + [MplPath.CLOSEPOLY])
        paths[feature['properties']['bfs']] = MplPath(vertices, codes)
    return paths


def draw_map(ax, paths, values, colors=CLASS_COLORS, bounds=CLASS_BOUNDS, edge_width=0.15,
             missing_color='#f4f4f6'):
    """Draw all municipalities, coloured by the class of their numerical value.

    values: dictionary {municipality number: value}. The value is assigned to a colour class
    with the class bounds. Municipalities without a value are drawn in a very light grey.
    """
    patches, facecolors = [], []
    for bfs, path in paths.items():
        patches.append(PathPatch(path))
        value = values.get(bfs, np.nan)
        facecolors.append(missing_color if np.isnan(value)
                          else colors[int(np.searchsorted(bounds, value, side='right'))])
    ax.add_collection(PatchCollection(patches, facecolor=facecolors, edgecolor='white', linewidth=edge_width))
    ax.set_xlim(2480000, 2840000)
    ax.set_ylim(1070000, 1300000)
    ax.set_aspect('equal')
    ax.axis('off')


def draw_category_map(ax, paths, categories, colors, edge_width=0.15, missing_color='#f4f4f6'):
    """Draw all municipalities, coloured by a category.

    categories: dictionary {municipality number: category}, colors: dictionary {category: colour}.
    """
    patches, facecolors = [], []
    for bfs, path in paths.items():
        patches.append(PathPatch(path))
        facecolors.append(colors.get(categories.get(bfs), missing_color))
    ax.add_collection(PatchCollection(patches, facecolor=facecolors, edgecolor='white', linewidth=edge_width))
    ax.set_xlim(2480000, 2840000)
    ax.set_ylim(1070000, 1300000)
    ax.set_aspect('equal')
    ax.axis('off')


def legend_handles(colors, labels):
    """Return coloured patches for the legend of a map."""
    return [Patch(facecolor=color, label=label) for color, label in zip(colors, labels)]

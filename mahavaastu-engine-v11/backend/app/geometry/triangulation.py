"""Polygon triangulation using Shapely."""
from typing import List, Tuple
from shapely.geometry import Polygon
from shapely.ops import triangulate

Point2D = Tuple[float, float]

def triangulate_polygon(points: List[Point2D]) -> List[List[Point2D]]:
    poly = Polygon(points)
    tris = []
    for t in triangulate(poly):
        if poly.contains(t.representative_point()):
            tris.append([(round(x, 2), round(y, 2)) for x, y in list(t.exterior.coords)[:-1]])
    return tris

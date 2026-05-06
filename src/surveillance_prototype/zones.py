from __future__ import annotations

from surveillance_prototype.schemas import Zone


def bbox_center(bbox: tuple[float, float, float, float]) -> tuple[float, float]:
    x1, y1, x2, y2 = bbox
    return ((x1 + x2) / 2.0, (y1 + y2) / 2.0)


def point_in_polygon(point: tuple[float, float], polygon: list[tuple[float, float]]) -> bool:
    x, y = point
    inside = False
    j = len(polygon) - 1

    for i, (xi, yi) in enumerate(polygon):
        xj, yj = polygon[j]
        intersects = (yi > y) != (yj > y)
        if intersects:
            slope_x = (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi
            if x < slope_x:
                inside = not inside
        j = i

    return inside


def resolve_zone(bbox: tuple[float, float, float, float], zones: list[Zone]) -> str | None:
    center = bbox_center(bbox)
    for zone in zones:
        if point_in_polygon(center, zone.polygon):
            return zone.id
    return None


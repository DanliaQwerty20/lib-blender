"""Rebuild the editorial silhouette from Natural Earth 5.1.1 without bpy.

Download https://naturalearth.s3.amazonaws.com/10m_cultural/ne_10m_admin_1_states_provinces.zip
then pass the local archive as the only argument. Requires pyshp 3 and shapely 2.
"""

import hashlib
import json
import math
import sys
from pathlib import Path


def project(lon, lat):
    return round((lon - 31.4) * 0.1 * math.cos(math.radians(49)), 5), round(
        (lat - 48.4) * 0.1, 5
    )


def extract(path):
    import shapefile
    from shapely import unary_union
    from shapely.geometry import shape

    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != "efc59726337323058f9446210adc96673179cd344e053666ee3d28cb58ba2b05"
    ):
        raise ValueError(
            "Check dataset version, resolution and boundaries before updating"
        )
    parts = {}
    with shapefile.Reader(str(path)) as records:
        for record in records.iterRecords():
            code = record["iso_3166_2"]
            if code.startswith("UA-"):
                parts[code] = shape(records.shape(record.oid).__geo_interface__).buffer(
                    0
                )
    if len(parts) != 27 or not {"UA-43", "UA-40", "UA-09", "UA-14"} <= parts.keys():
        raise ValueError(sorted(parts))
    result = {}
    for name, codes in [("outline", sorted(parts)), ("peninsula", ["UA-43", "UA-40"])]:
        region = unary_union([parts[code] for code in codes]).simplify(0.026)
        mainland = max(getattr(region, "geoms", [region]), key=lambda item: item.area)
        result[name] = [project(lon, lat) for lon, lat in mainland.exterior.coords]
    file = Path(__file__).resolve().parents[1] / "assets/series/ukraine.json"
    file.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print({name: len(points) for name, points in result.items()})


if __name__ == "__main__":
    extract(Path(sys.argv[1]))

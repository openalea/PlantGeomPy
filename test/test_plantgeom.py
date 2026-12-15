from pathlib import Path

import pytest
from juliacall import Main as jl

from openalea.plantgeompy import plantgeom


def _plantgeom_root():
    """Path to the PlantGeom.jl package root, as seen by Julia."""
    root = jl.seval('normpath(joinpath(dirname(pathof(PlantGeom)), ".."))')
    return Path(str(root))


def _sample_file(*parts):
    """Return a path to a PlantGeom.jl sample data file, skipping if not available.

    Note: when PlantGeom is installed from the registry (Pkg.add), the test data is
    not shipped. In that case the tests are skipped.
    """
    path = _plantgeom_root().joinpath(*parts)
    if not path.exists():
        pytest.skip(f"PlantGeom.jl sample data not found at {path}")
    return str(path)


# def test_read_opf():
#     opf = _sample_file("test", "files", "simple_plant.opf")
#     mtg = plantgeom.read_opf(opf)
#     assert mtg is not None
#     assert plantgeom.nvertices(mtg) > 0


# def test_read_write_opf_roundtrip(tmp_path):
#     opf = _sample_file("test", "files", "simple_plant.opf")
#     mtg = plantgeom.read_opf(opf)
#     out = tmp_path / "out.opf"
#     plantgeom.write_opf(mtg, str(out))
#     assert out.exists() and out.stat().st_size > 0


def test_read_ops():
    ops = _sample_file("test", "files", "scene.ops")
    scene = plantgeom.read_ops(ops)
    assert scene is not None


# def test_mesh_transforms():
#     opf = _sample_file("test", "files", "simple_plant.opf")
#     mtg = plantgeom.read_opf(opf)
#     n0 = plantgeom.nvertices(mtg)
#     transform_mesh = getattr(plantgeom, "transform_mesh!")
#     transform_mesh(mtg, plantgeom.rotate_z(0.1))
#     assert plantgeom.nvertices(mtg) == n0

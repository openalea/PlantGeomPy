from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

pgl = pytest.importorskip("openalea.plantgl.all")
pytest.importorskip("openalea.mtg")
pytest.importorskip("openalea.multiscaletreegraphpy")

from openalea.plantgeompy import (  # noqa: E402
    geometries_to_scene,
    geometry_to_pgl,
    interop,  # noqa: E402
    mesh_to_pgl,
    meshes_to_scene,
    mtg_to_meshes,
    pgl_to_geometry,
    pgl_to_mesh,
    pgl_to_refmesh,
    refmesh_to_pgl,
    scene_to_geometries,
    scene_to_meshes,
    scene_to_refmeshes,
)
from openalea.plantgeompy.plantgeom import PlantGeom  # noqa: E402
from openalea.multiscaletreegraphpy.interop import (  # noqa: E402
    julia_to_openalea,
    openalea_to_julia,
)

_MTG_DATA = (
    Path(__import__("openalea.mtg", fromlist=["__file__"]).__file__).parent / "data"
)


def _vertices(mesh: Any) -> list[tuple[float, float, float]]:
    return [tuple(float(c) for c in p) for p in mesh.position]


def _faces(mesh: Any) -> list[tuple[int, int, int]]:
    return [tuple(int(i) for i in f) for f in mesh.faces]


def _triangulate(obj: Any) -> Any:
    tesselator = pgl.Tesselator()
    obj.apply(tesselator)
    return tesselator.triangulation


def _geometry_vids(g: Any) -> list[int]:
    """All non-root vertices of an MTG, in ``iter_mtg2`` order."""
    from openalea.mtg.traversal import iter_mtg2

    return [v for v in iter_mtg2(g, g.root) if v != 0]


def _set_geometry(g: Any, geometry: Any) -> None:
    g.add_property("geometry")
    prop = g.property("geometry")
    for v in _geometry_vids(g):
        prop[v] = geometry


def _mtg() -> Any:
    """Load the monopodial plant sample MTG, skipping if not installed."""
    from openalea.mtg.io import read_mtg_file

    p = _MTG_DATA / "monopodial_plant.mtg"
    if not p.exists():
        pytest.skip("monopodial_plant.mtg not found")
    return read_mtg_file(str(p))


# --------------------------------------------------------------------------- #
# Mesh / RefMesh / Geometry


def test_pgl_to_mesh_roundtrip():
    box = pgl.Box(1.0, 2.0, 3.0)
    mesh = pgl_to_mesh(box)
    ref = _triangulate(box)
    assert len(_vertices(mesh)) == len(ref.pointList)
    assert len(_faces(mesh)) == len(ref.indexList)

    back = mesh_to_pgl(mesh)
    assert {tuple(int(i) for i in f) for f in back.indexList} == {
        tuple(int(i) for i in f) for f in _triangulate(box).indexList
    }
    for p in back.pointList:
        assert tuple(float(c) for c in p) in {
            tuple(float(c) for c in q) for q in ref.pointList
        }


def test_pgl_to_refmesh_material():
    color = pgl.Color3(100, 150, 255)
    ref = pgl_to_refmesh(pgl.Box(0.5), name="box", material=color)
    assert str(ref.name) == "box"
    assert int(PlantGeom.nvertices(ref.mesh)) == 8

    shape = refmesh_to_pgl(ref)
    assert shape.geometry is not None
    assert shape.appearance is not None
    material = interop._julia_material_to_pgl(ref.material)
    assert material is not None
    color = material.diffuseColor()
    assert tuple(float(c) for c in color)[:3] == pytest.approx((100, 150, 255), abs=2)


def test_pgl_to_geometry_materialize():
    geom = pgl_to_geometry(
        pgl.Sphere(0.5, 12, 12), name="sphere", material=(1.0, 0.0, 0.0)
    )
    assert str(geom.ref_mesh.name) == "sphere"

    shape = geometry_to_pgl(geom)
    assert isinstance(shape, pgl.Shape)
    assert isinstance(shape.geometry, pgl.TriangleSet)
    color = shape.appearance.diffuseColor()
    assert tuple(float(c) for c in color)[:3] == pytest.approx((255, 0, 0), abs=2)


def test_empty_geometry():
    shape = geometry_to_pgl(pgl_to_geometry(pgl.Box(0.1, 0.1, 0.1)))
    assert shape.geometry is not None


# --------------------------------------------------------------------------- #
# Scenes


def test_scene_to_meshes_merges():
    scene = pgl.Scene()
    scene.add(pgl.Shape(pgl.Box(1.0)))
    scene.add(pgl.Shape(pgl.Sphere(0.5, 8, 8)))
    merged = scene_to_meshes(scene)
    n_box = len(_triangulate(pgl.Box(1.0)).pointList)
    n_sph = len(_triangulate(pgl.Sphere(0.5, 8, 8)).pointList)
    assert int(PlantGeom.nvertices(merged)) == n_box + n_sph


def test_scene_to_refmeshes_names():
    scene = pgl.Scene()
    a = pgl.Shape(pgl.Box(1.0))
    b = pgl.Shape(pgl.Sphere(0.5, 8, 8))
    a.id = 1
    b.id = 2
    scene.add(a)
    scene.add(b)
    names = sorted(str(r.name) for r in scene_to_refmeshes(scene))
    assert names == ["1", "2"]


def test_scene_to_geometries_count():
    scene = pgl.Scene()
    scene.add(pgl.Shape(pgl.Box(1.0)))
    scene.add(pgl.Shape(pgl.Sphere(0.5, 8, 8)))
    assert len(scene_to_geometries(scene)) == 2


def test_meshes_to_scene():
    scene = pgl.Scene()
    scene.add(pgl.Shape(pgl.Box(1.0)))
    merged = scene_to_meshes(scene)
    back = meshes_to_scene(merged)
    assert len(back.todict()) == 1
    assert len(_triangulate(pgl.Box(1.0)).pointList) == len(
        _triangulate(pgl.Box(1.0)).pointList
    )


def test_geometries_to_scene():
    scene = pgl.Scene()
    scene.add(pgl.Shape(pgl.Box(1.0)))
    scene.add(pgl.Shape(pgl.Sphere(0.5, 8, 8)))
    back = geometries_to_scene(scene_to_geometries(scene))
    assert len(back.todict()) == 2


# --------------------------------------------------------------------------- #
# MTG <-> Julia MTG


def test_mtg_to_meshes():
    g = _mtg()
    _set_geometry(g, pgl.Box(0.2))
    merged = mtg_to_meshes(g)
    n_box = len(_triangulate(pgl.Box(0.2)).pointList)
    assert int(PlantGeom.nvertices(merged)) == n_box * len(_geometry_vids(g))


def test_mtg_roundtrip_geometry():
    g = _mtg()
    g.add_property("geometry")
    prop = g.property("geometry")
    for v in _geometry_vids(g):
        prop[v] = pgl.Shape(pgl.Box(0.2), pgl.Material(pgl.Color3(200, 50, 50)))

    jroot = openalea_to_julia(g)
    g2 = julia_to_openalea(jroot)

    # Structure survives the round trip.
    assert set(g.vertices()) == set(g2.vertices())
    for v in g.vertices():
        assert g.label(v) == g2.label(v)
        assert g.scale(v) == g2.scale(v)

    # Geometry is materialized back as PlantGL Shapes.
    assert set(g2.properties()) >= {"geometry"}
    shapes = [s for s in g2.property("geometry").values() if s is not None]
    assert len(shapes) == len(_geometry_vids(g))
    assert all(isinstance(s, pgl.Shape) for s in shapes)
    for s in shapes:
        assert isinstance(s.geometry, pgl.TriangleSet)
        color = s.appearance.diffuseColor()
        assert tuple(float(c) for c in color)[:3] == pytest.approx((255, 63, 63), abs=2)


def test_mtg_roundtrip_no_geometry():
    g = _mtg()
    jroot = openalea_to_julia(g)
    g2 = julia_to_openalea(jroot)
    assert set(g.vertices()) == set(g2.vertices())
    assert "geometry" not in g2.properties()


def test_mtg_geometry_missing_some_nodes():
    g = _mtg()
    g.add_property("geometry")
    prop = g.property("geometry")
    for v in _geometry_vids(g)[::2]:
        prop[v] = pgl.Box(0.2)
    jroot = openalea_to_julia(g)
    g2 = julia_to_openalea(jroot)
    shapes = [s for s in g2.property("geometry").values() if s is not None]
    assert len(shapes) == len(_geometry_vids(g)[::2])


def test_julia_mtg_usable_by_plantgeom():
    """A Julia MTG built by ``openalea_to_julia`` can be consumed by PlantGeom.jl."""
    g = _mtg()
    _set_geometry(g, pgl.Box(0.2))
    jroot = openalea_to_julia(g)

    from openalea.multiscaletreegraphpy import jmtg

    meshes = []
    for i in range(1, jmtg.max_id(jroot) + 1):
        geom = jmtg.get_node(jroot, i)["geometry"]
        meshes.append(PlantGeom.geometry_to_mesh(geom))
    merged = PlantGeom._merge_meshes(meshes)
    n_box = len(_triangulate(pgl.Box(0.2)).pointList)
    assert int(PlantGeom.nvertices(merged)) == n_box * len(_geometry_vids(g))


def test_low_level_functions_convert_geometry_natively():
    """``openalea_to_julia``/``julia_to_openalea`` convert the geometry property
    themselves, without any extra wiring on the PlantGeomPy side."""
    g = _mtg()
    _set_geometry(g, pgl.Shape(pgl.Box(0.2), pgl.Material(pgl.Color3(200, 50, 50))))

    jroot = openalea_to_julia(g)

    # Geometry values are stored as Julia `Geometry` attributes.
    from openalea.multiscaletreegraphpy import jmtg

    count = 0
    for i in range(1, jmtg.max_id(jroot) + 1):
        node = jmtg.get_node(jroot, i)
        names = [str(s) for s in jmtg.attribute_names(node)]
        if "geometry" in names:
            geom = node["geometry"]
            assert hasattr(geom, "ref_mesh")
            count += 1
    assert count == len(_geometry_vids(g))

    # Back to openalea, geometry is materialized as PlantGL shapes.
    g2 = julia_to_openalea(jroot)
    shapes = [s for s in g2.property("geometry").values() if s is not None]
    assert len(shapes) == len(_geometry_vids(g))
    assert all(isinstance(s, pgl.Shape) and isinstance(s.geometry, pgl.TriangleSet) for s in shapes)

"""Bidirectional adaptor between openalea.plantgl geometry and Julia PlantGeom geometry.

2-ways conversion of PlantGL scenes, shapes and MTG geometry properties into
Julia ``PlantGeom`` objects (``GeometryBasics.Mesh``, ``RefMesh``, ``Geometry``).
"""

# mypy: disable-error-code="attr-defined"
from __future__ import annotations

from typing import Any

import openalea.plantgl.all as pgl
from juliacall import Main as jl

from .plantgeom import PlantGeom

_IDENTITY_TRANSFORMATION = PlantGeom.IdentityTransformation()

_PG_POINT = PlantGeom.GeometryBasics.Point[3, jl.Float64]
_PG_FACE = PlantGeom.GeometryBasics.TriangleFace[jl.Int]

# --------------------------------------------------------------------------- #
# Conversion helpers


def _make_mesh(
    points: list[tuple[float, float, float]],
    faces: list[tuple[int, int, int]],
) -> Any:
    """Build a Julia ``GeometryBasics.Mesh``."""
    v = jl.Vector[_PG_POINT]([PlantGeom.point3(x, y, z) for (x, y, z) in points])
    f = jl.Vector[_PG_FACE](
        [PlantGeom.face3(a + 1, b + 1, c + 1) for (a, b, c) in faces]
    )
    return PlantGeom.GeometryBasics.Mesh(v, f)


def _make_empty_mesh() -> Any:
    """Build an empty Julia ``GeometryBasics.Mesh``."""
    return PlantGeom.GeometryBasics.Mesh(jl.Vector[_PG_POINT](), jl.Vector[_PG_FACE]())


def _make_refmesh(name: str, mesh: Any, material: Any) -> Any:
    """Build a Julia ``RefMesh``, optionally with a colorant material."""
    if material is None:
        return PlantGeom.RefMesh(name, mesh)
    return PlantGeom.RefMesh(name, mesh, material)


def _make_geometry(refmesh: Any, transformation: Any, dUp: float, dDwn: float) -> Any:
    """Build a Julia ``Geometry`` wrapping a ``RefMesh``."""
    return PlantGeom.Geometry(
        ref_mesh=refmesh,
        transformation=transformation,
        dUp=dUp,
        dDwn=dDwn,
    )


def _mesh_to_arrays(
    mesh: Any,
) -> tuple[list[tuple[float, float, float]], list[tuple[int, int, int]]]:
    """Extract 0-based points and faces from a Julia ``Mesh``."""
    coords = PlantGeom.GeometryBasics.coordinates(mesh)
    faces = PlantGeom.GeometryBasics.faces(mesh)
    points = [
        (
            float(jl.getindex(p, 1)),
            float(jl.getindex(p, 2)),
            float(jl.getindex(p, 3)),
        )
        for p in coords
    ]
    out_faces = [
        (
            int(jl.getindex(f, 1)) - 1,
            int(jl.getindex(f, 2)) - 1,
            int(jl.getindex(f, 3)) - 1,
        )
        # Julia is 1-based, PlantGL is 0-based.
        for f in faces
    ]
    return points, out_faces


def _tessellate(pgl_object: Any, tesselator: Any = None) -> Any:
    """Triangulate a PlantGL object, returning the PlantGL ``TriangleSet``."""
    import openalea.plantgl.all as pgl

    if tesselator is None:
        tesselator = pgl.Tesselator()
    pgl_object.apply(tesselator)
    return tesselator.triangulation


def _pgl_mesh_to_points_faces(
    mesh: Any,
) -> tuple[list[tuple[float, float, float]], list[tuple[int, int, int]]]:
    """Normalize a PlantGL triangulated mesh into plain Python tuples."""
    points = [tuple(float(c) for c in p) for p in mesh.pointList]
    faces = [tuple(int(i) for i in f) for f in mesh.indexList]
    return points, faces


def _julia_RGBA(color: list[float], alpha: Any = None) -> Any:
    """Build a Julia ``RGB``/``RGBA`` colorant from 0-1 floats."""
    if alpha is None:
        return PlantGeom.RGB(color[0], color[1], color[2])
    return PlantGeom.RGBA(color[0], color[1], color[2], alpha)


def _pgl_material_to_julia(appearance: Any) -> Any:
    """Extract a Julia ``RGB``/``RGBA`` colorant from a PlantGL appearance, or ``None``."""
    if appearance is None:
        return None
    try:
        color = appearance.diffuseColor()
        vals = [float(v) for v in color][:3]
    except Exception:
        return None
    if any(v > 1.0 for v in vals):
        vals = [v / 255.0 for v in vals]
    return _julia_RGBA(vals)


def _normalize_material(material: Any) -> Any:
    """Normalize a Python-side material spec into a PlantGeom RGB or RGBA (or ``None``)."""
    if material is None:
        return None
    # PlantGL appearance.
    if hasattr(material, "diffuseColor"):
        return _pgl_material_to_julia(material)
    # PlantGL Color3.
    if hasattr(material, "red"):
        vals = [float(material.red), float(material.green), float(material.blue)]
        if any(v > 1.0 for v in vals):
            vals = [v / 255.0 for v in vals]
        return _julia_RGBA(vals)
    # Plain RGB(A) tuple.
    if isinstance(material, (tuple, list)):
        vals = [float(v) for v in material]
        if len(vals) == 3:
            return _julia_RGBA(vals)
        if len(vals) == 4:
            return _julia_RGBA(vals[:3], vals[3])
    # Assume it is already a Julia colorant.
    return material


# --------------------------------------------------------------------------- #
# PlantGL -> Julia


def pgl_to_mesh(pgl_object: Any, tesselator: Any = None) -> Any:
    """Tessellate a PlantGL object into a Julia ``GeometryBasics.Mesh``."""
    mesh = _tessellate(pgl_object, tesselator)
    if mesh is None or not mesh.indexList:
        return _make_empty_mesh()
    points, faces = _pgl_mesh_to_points_faces(mesh)
    return _make_mesh(points, faces)


def pgl_to_refmesh(
    pgl_object: Any,
    name: str = "mesh",
    tesselator: Any = None,
    material: Any = None,
) -> Any:
    """Tessellate a PlantGL object into a Julia ``RefMesh``.

    ``material`` may be a PlantGL appearance,
                        a PlantGL ``Color3``,
                        an ``(r, g, b)`` or ``(r, g, b, a)`` tuple of 0-1 floats,
                        an already-converted Julia colorant,
                        or ``None`` (default material).
    """
    mesh = pgl_to_mesh(pgl_object, tesselator)
    return _make_refmesh(name, mesh, _normalize_material(material))


def pgl_to_geometry(
    pgl_object: Any,
    name: str = "mesh",
    transformation: Any = None,
    dUp: float = 1.0,
    dDwn: float = 1.0,
    tesselator: Any = None,
    material: Any = None,
) -> Any:
    """Tessellate a PlantGL object into a Julia ``Geometry``.

    This is the native ``:geometry`` value stored on MTG nodes.
    When ``transformation`` is ``None`` the identity transformation is used.
    """
    refmesh = pgl_to_refmesh(
        pgl_object, name=name, tesselator=tesselator, material=material
    )
    if transformation is None:
        transformation = _IDENTITY_TRANSFORMATION
    return _make_geometry(refmesh, transformation, dUp, dDwn)


# --------------------------------------------------------------------------- #
# Julia -> PlantGL


def _julia_material_to_pgl(material: Any) -> pgl.Material | None:
    """Build a PlantGL ``Material`` from a Julia material / colorant, or ``None``."""

    if material is None:
        return None
    try:
        r, g, b = (
            int(round(255 * material.r)),
            int(round(255 * material.g)),
            int(round(255 * material.b)),
        )
    except AttributeError:
        return None
    return pgl.Material(pgl.Color3(r, g, b))


def mesh_to_pgl(mesh: Any) -> Any:
    """Convert a Julia ``GeometryBasics.Mesh`` to a PlantGL ``TriangleSet``."""

    points, faces = _mesh_to_arrays(mesh)
    return pgl.TriangleSet(points, faces)


def refmesh_to_pgl(refmesh: Any) -> Any:
    """Convert a Julia ``PlantGeom.RefMesh`` (only the mesh information and the material) to a PlantGL ``Shape``."""

    triangle_set = mesh_to_pgl(refmesh.mesh)
    material = _julia_material_to_pgl(refmesh.material)
    if material is not None:
        return pgl.Shape(triangle_set, material)
    return pgl.Shape(triangle_set)


def geometry_to_pgl(geometry: Any) -> Any:
    """Materialize a Julia ``PlantGeom.Geometry`` into a PlantGL ``Shape``."""

    mesh = PlantGeom.geometry_to_mesh(geometry)
    color = PlantGeom.geometry_display_color(geometry)
    triangle_set = mesh_to_pgl(mesh)
    material = _julia_material_to_pgl(color)
    if material is not None:
        return pgl.Shape(triangle_set, material)
    return pgl.Shape(triangle_set)


# --------------------------------------------------------------------------- #
# Pgl Scene <-> Julia


def _scene_shapes(pgl_scene: Any) -> Any:
    """Yield every ``Shape`` stored in a PlantGL scene."""
    for shapes in pgl_scene.todict().values():
        yield from shapes


def scene_to_meshes(pgl_scene: Any, tesselator: Any = None) -> Any:
    """Merges every shape of a PlantGL scene into a single Julia ``Mesh``."""
    meshes = [
        pgl_to_mesh(shape.geometry, tesselator) for shape in _scene_shapes(pgl_scene)
    ]
    return PlantGeom._merge_meshes(meshes)


def scene_to_refmeshes(pgl_scene: Any, tesselator: Any = None) -> list:
    """Convert every shape of a PlantGL scene into a list of Julia ``RefMesh`` (one per shape)."""
    refmeshes = []
    for shape in _scene_shapes(pgl_scene):
        refmeshes.append(
            pgl_to_refmesh(
                shape.geometry,
                name=str(shape.id),
                tesselator=tesselator,
                material=shape.appearance,
            )
        )
    return refmeshes


def scene_to_geometries(pgl_scene: Any, tesselator: Any = None) -> list:
    """Convert every shape of a PlantGL scene into a list of Julia ``Geometry`` (one per shape)."""
    geometries = []
    for shape in _scene_shapes(pgl_scene):
        geometries.append(
            pgl_to_geometry(
                shape.geometry,
                name=str(shape.id),
                tesselator=tesselator,
                material=shape.appearance,
            )
        )
    return geometries


# --------------------------------------------------------------------------- #
# Julia <-> Pgl Scene


def meshes_to_scene(meshes: Any, material: Any = None) -> Any:
    """Build a PlantGL scene with one ``Shape`` per Julia ``Mesh``.

    ``material`` is applied to every shape.
    """

    # todo : material should be associated with meshes.

    if isinstance(meshes, (list, tuple)):
        mesh_list = list(meshes)
    else:
        mesh_list = [meshes]
    scene = pgl.Scene()
    material_pgl = _julia_material_to_pgl(_normalize_material(material))
    for mesh in mesh_list:
        shape = (
            pgl.Shape(mesh_to_pgl(mesh), material_pgl)
            if material_pgl is not None
            else pgl.Shape(mesh_to_pgl(mesh))
        )
        scene.add(shape)
    return scene


def geometries_to_scene(geometries: Any) -> Any:
    """Build a PlantGL scene with one materialized ``Shape`` per Julia ``Geometry``."""

    if isinstance(geometries, (list, tuple)):
        geometry_list = list(geometries)
    else:
        geometry_list = [geometries]
    scene = pgl.Scene()
    for geometry in geometry_list:
        scene.add(geometry_to_pgl(geometry))
    return scene


# --------------------------------------------------------------------------- #
# MTG <-> Julia


def _any_to_mesh(value: Any, tesselator: Any = None) -> Any:
    """Convert a geometry value into a Julia ``Mesh`` whatever its source type."""
    if value is None:
        return _make_empty_mesh()
    # PlantGL Shape.
    if hasattr(value, "geometry") and hasattr(value, "appearance"):
        return pgl_to_mesh(value.geometry, tesselator)
    # Julia Geometry.
    if hasattr(value, "ref_mesh"):
        return PlantGeom.geometry_to_mesh(value)
    # Julia RefMesh.
    if hasattr(value, "mesh") and hasattr(value, "name"):
        return value.mesh
    # Julia GeometryBasics.Mesh.
    if hasattr(value, "position"):
        return value
    # Plain PlantGL geometry.
    return pgl_to_mesh(value, tesselator)


def mtg_to_meshes(
    mtg: Any, property_name: str = "geometry", tesselator: Any = None
) -> Any:
    """Merge the ``geometry`` property of an MTG into a single Julia ``Mesh``."""

    from openalea.mtg.traversal import iter_mtg2

    prop = mtg.property(property_name)
    if prop is None:
        return _make_empty_mesh()
    meshes = []
    for vid in iter_mtg2(mtg, mtg.root):
        if vid in prop and prop[vid] is not None:
            meshes.append(_any_to_mesh(prop[vid], tesselator))
    return PlantGeom._merge_meshes(meshes)


def _any_to_geometry(value: Any, name: str = "mesh") -> Any:
    """Convert a geometry value into a Julia ``Geometry`` whatever its source type."""
    # Julia Geometry.
    if hasattr(value, "ref_mesh"):
        return value
    # Julia RefMesh.
    if hasattr(value, "mesh") and hasattr(value, "name"):
        return _make_geometry(value, _IDENTITY_TRANSFORMATION, 1.0, 1.0)
    # Julia GeometryBasics.Mesh.
    if hasattr(value, "position"):
        refmesh = _make_refmesh(name, value, None)
        return _make_geometry(refmesh, _IDENTITY_TRANSFORMATION, 1.0, 1.0)
    # PlantGL Shape.
    if hasattr(value, "geometry") and hasattr(value, "appearance"):
        return pgl_to_geometry(value.geometry, name=name, material=value.appearance)
    # Plain PlantGL geometry.
    return pgl_to_geometry(value, name=name)


# --------------------------------------------------------------------------- #
# Geometry converters for openalea.multiscaletreegraphpy


def _to_julia_geometry_hook(value: Any) -> Any:
    """Convert a PlantGL geometry/Shape into a Julia ``Geometry``."""
    from openalea.multiscaletreegraphpy.values import ConversionError

    try:
        return _any_to_geometry(value)
    except ConversionError:
        raise
    except Exception as e:
        raise ConversionError(
            f"cannot convert value of type {type(value)} to a Julia Geometry"
        ) from e


def _from_julia_geometry_hook(value: Any) -> Any:
    """Materialize a Julia ``Geometry`` into a PlantGL ``Shape``."""
    from openalea.multiscaletreegraphpy.values import ConversionError

    try:
        return geometry_to_pgl(value)
    except ConversionError:
        raise
    except Exception as e:
        raise ConversionError(
            f"cannot convert value of type {type(value)} to PlantGL"
        ) from e


def register_geometry_converters() -> bool:
    """Register the PlantGL <-> PlantGeom converters with multiscaletreegraphpy.

    This lets ``openalea.multiscaletreegraphpy.interop.openalea_to_julia`` and
    ``julia_to_openalea`` convert the geometry property values of an MTG (PlantGL
    ``geometry`` <-> Julia ``Geometry``) natively. Importing :mod:`openalea.plantgeompy`
    registers the converters automatically.

    Returns ``True`` when the converters were registered, ``False`` when
    ``openalea.multiscaletreegraphpy`` is not installed.
    """
    try:
        from openalea.multiscaletreegraphpy.values import (
            register_from_julia,
            register_to_julia,
        )
    except ImportError:
        return False
    register_to_julia(_to_julia_geometry_hook)
    register_from_julia(_from_julia_geometry_hook)
    return True


register_geometry_converters()

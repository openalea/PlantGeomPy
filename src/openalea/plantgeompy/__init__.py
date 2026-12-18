"""
Copyright (c) 2026 Thomas Arsouze. All rights reserved.

openalea.plantgeom: Python wrapper around the Julia package PlantGeom.jl
"""

from __future__ import annotations

__all__ = [
    "pgl_to_mesh",
    "pgl_to_refmesh",
    "pgl_to_geometry",
    "mesh_to_pgl",
    "refmesh_to_pgl",
    "geometry_to_pgl",
    "scene_to_meshes",
    "scene_to_refmeshes",
    "scene_to_geometries",
    "meshes_to_scene",
    "geometries_to_scene",
    "mtg_to_meshes",
    "register_geometry_converters",
]


# TODO: upstream this function or an alternative into juliacall
def load_julia_packages(*names):
    """
    Load Julia packages and return references to them, automatically installing julia and
    the packages as necessary.
    """

    script = """import Pkg
    try
        import {0}
    catch e
        e isa ArgumentError || throw(e)
        Pkg.add([{1}])
        import {0}
    end
    {0}""".format(", ".join(names), ", ".join(f'"{name}"' for name in names))

    # Unfortunately, `seval` doesn't support multi-line strings
    # https://github.com/JuliaPy/PythonCall.jl/issues/433
    script = script.replace("\n", ";")

    from juliacall import Main

    return Main.seval(script)


# Lazy loading to avoid importing juliacall
_LAZY_INTEROP = (
    "geometries_to_scene",
    "geometry_to_pgl",
    "mesh_to_pgl",
    "meshes_to_scene",
    "mtg_to_meshes",
    "pgl_to_geometry",
    "pgl_to_mesh",
    "pgl_to_refmesh",
    "refmesh_to_pgl",
    "register_geometry_converters",
    "scene_to_geometries",
    "scene_to_meshes",
    "scene_to_refmeshes",
)


def __getattr__(name):
    if name in _LAZY_INTEROP:
        from . import interop

        return getattr(interop, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

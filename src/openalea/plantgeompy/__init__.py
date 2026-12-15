"""
Copyright (c) 2026 Thomas Arsouze. All rights reserved.

openalea.plantgeom: Python wrapper around the Julia package PlantGeom.jl
"""

from __future__ import annotations

import shutil
from importlib.metadata import PackageNotFoundError, version

__all__ = [
    "__version__",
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

try:
    __version__ = version("openalea.plantgeompy")
except PackageNotFoundError:
    # package is not installed
    pass

# juliacall must be loaded after `_ensure_julia_installed()` is run,
# so this import is in `load_julia_packages()`
# from juliacall import Main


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


from .interop import (  # noqa: E402
    geometries_to_scene,
    geometry_to_pgl,
    mesh_to_pgl,
    meshes_to_scene,
    mtg_to_meshes,
    pgl_to_geometry,
    pgl_to_mesh,
    pgl_to_refmesh,
    refmesh_to_pgl,
    register_geometry_converters,
    scene_to_geometries,
    scene_to_meshes,
    scene_to_refmeshes,
)

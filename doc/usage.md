# Usage

## Use PlantGeom.jl package

`openalea.plantgeompy` wraps the Julia package `PlantGeom.jl`. Import the `plantgeom`
module to access the Julia's PlantGeom API:

```python
from openalea.plantgeompy import plantgeom

# plantgeom exposes the PlantGeom.jl API, for instance:
# mtg = plantgeom.read_opf("path/to/file.opf")
# transform_mesh = getattr(plantgeom, "transform_mesh!")
# transform_mesh(mtg, plantgeom.rotate_z(0.1))
```

## Geometry interop with PlantGL

`openalea.plantgeompy.interop` converts `OpenAlea PlantGL` geometries/scenes to / from Julia
`PlantGeom` objects (`GeometryBasics.Mesh`, `RefMesh`, `Geometry`).

```python
import openalea.plantgl.all as pgl
from openalea.plantgeompy import pgl_to_mesh, mesh_to_pgl, pgl_to_geometry, geometry_to_pgl

# PlantGL -> Julia
mesh = pgl_to_mesh(pgl.Box(1.0))
geometry = pgl_to_geometry(pgl.Sphere(0.5), name="sphere", material=(1.0, 0.0, 0.0))

# Julia -> PlantGL
triangle_set = mesh_to_pgl(mesh)
shape = geometry_to_pgl(geometry)  # materialized Shape
```

Scenes convert in bulk: `scene_to_meshes` (single merged mesh), `scene_to_refmeshes`,
`scene_to_geometries`, and back with `meshes_to_scene` / `geometries_to_scene`.

## MTG integration

Importing `openalea.plantgeompy` registers PlantGL <-> PlantGeom geometry converters
within `openalea.multiscaletreegraphpy`. This means that `openalea_to_julia` / `julia_to_openalea`
convert the `geometry` property of the `mtg` natively: PlantGL geometry becomes a PlantGeom
`Geometry` attribute on each node, and PlantGeom `Geometry` attributes are materialized
back into PlantGL shapes.

```python
from openalea.multiscaletreegraphpy.interop import openalea_to_julia, julia_to_openalea
from openalea.plantgeompy import mtg_to_meshes  # importing plantgeompy registers the converters

# Attach PlantGL geometry to the openalea MTG
g.add_property("geometry")
for vid in g.vertices():
    if vid:
        g.property("geometry")[vid] = pgl.Box(0.2)

# openalea MTG -> Julia MTG (with :geometry node attributes)
jroot = openalea_to_julia(g)

# The Julia MTG can now be processed by PlantGeom.jl
# ref_meshes = plantgeom.get_ref_meshes(jroot)

# Julia MTG -> openalea MTG (geometry materialized as PlantGL shapes)
g2 = julia_to_openalea(jroot)

# Or merge all geometries into a single Julia mesh
merged = mtg_to_meshes(g)
```

`register_geometry_converters()` (exported by `openalea.plantgeompy`) performs the
registration manually and returns whether `openalea.multiscaletreegraphpy` was found;
it is called automatically on import.

See the [example notebook](examples/notebooks/example.ipynb) for a complete minimal run.

# Usage

`openalea.plantgeom` wraps the Julia package `PlantGeom.jl`. Import the `plantgeom`
module to access the PlantGeom API:

```python
from openalea.plantgeom import plantgeom

# plantgeom exposes the PlantGeom.jl API, for instance:
# mtg = plantgeom.read_opf("path/to/file.opf")
# plantgeom.transform_mesh!(mtg)
```

See the [example notebook](examples/notebooks/example.ipynb) for a complete minimal run.

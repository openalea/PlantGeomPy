# openalea.plantgeom

[![Docs](https://readthedocs.org/projects/openalea.plantgeom/badge/?version=latest)](https://openalea.plantgeom.readthedocs.io/)
[![Build Status](https://github.com/openalea/PlantGeom/actions/workflows/openalea_ci.yml/badge.svg)](https://github.com/openalea/PlantGeom/actions/workflows/openalea_ci.yml)
[![License](https://img.shields.io/badge/License--CeCILL-C-blue)](https://www.cecill.info/licences/Licence_CeCILL-C_V1-en.html)
[![Anaconda-Server Badge](https://anaconda.org/openalea3/openalea.plantgeom/badges/version.svg)](https://anaconda.org/openalea3/openalea.plantgeom)

## Description

`openalea.plantgeom` is a `Python` wrapper around the `Julia` package
`PlantGeom.jl`, available [here](https://github.com/VEZY/PlantGeom.jl)
(documentation [here](https://VEZY.github.io/PlantGeom.jl/stable/)). It provides tools
for everything 3D in plants, built on top of `MultiScaleTreeGraph.jl`: IO for the OPF,
GWA and OPS file formats, mesh transformations, and scene building.

> **Note**
>
> This package is based on the implementation of the `diffeqpy` package available
> [here](https://github.com/SciML/diffeqpy/tree/master).

## Installation

Although it relies on `Julia`, it is not mandatory to have `Julia` installed on your
machine. The package will download the `Julia` binaries for you if it can't find it.

```bash
mamba create -n plantgeom -c openalea3 -c conda-forge openalea.plantgeom
mamba activate plantgeom
```

The `Julia` binaries and the `PlantGeom.jl` dependancy are managed with
[`juliapkg`](https://github.com/JuliaPy/juliapkg). By default they are downloaded and
installed automatically the first time the package is used, which can take a while
(download + pre-compilation).

Alternatively, you can install them in advance at package-install time:

- with `conda`/`mamba`, they are installed automatically when the package is installed
  (a post-link script runs `plantgeompy-install`),
- with `pip`, run the `plantgeompy-install` command (or
  `python -m openalea.plantgeompy.install`) after installing the package:

```bash
pip install .
plantgeompy-install
```

This downloads `Julia` and the `PlantGeom.jl` dependancy into the current project (in
the `pyjuliapkg/` folder) so that later imports are fast.

## Usage

A minimal example:

```python
from openalea.plantgeompy import plantgeom

# plantgeom exposes the PlantGeom.jl API, e.g.:
# mtg = plantgeom.read_opf("path/to/file.opf")
# transform_mesh = getattr(plantgeom, "transform_mesh!")
# transform_mesh(mtg, plantgeom.rotate_z(0.1))
```

See the [documentation](https://openalea.plantgeom.readthedocs.io/) for more examples.

## Documentation

- [Latest documentation](https://openalea.plantgeom.readthedocs.io/)
- [API reference](https://openalea.plantgeom.readthedocs.io/en/latest/api.html)

## License

This project is released under the [CeCILL-C](https://www.cecill.info/licences/Licence_CeCILL-C_V1-en.html)
license.

## Contributing

Please read the [Contributing](CONTRIBUTING.md) guidelines and the
[Code of Conduct](CODE_OF_CONDUCT.md).

## Changelog

See the [Changelog](CHANGELOG.md).

## Citation

If you use this package in a scientific publication, please cite it using the information
in the [CITATION.cff](CITATION.cff) file.

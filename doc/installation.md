# Installation

## For users (conda / mamba)

Although it relies on `Julia`, it is not mandatory to have `Julia` installed on your
machine. The package will download the `Julia` binaries for you if it can't find it.

```bash
mamba create -n plantgeom -c openalea3 -c conda-forge openalea.plantgeompy
mamba activate plantgeom
```

## For developers (conda / mamba)

Create a dedicated environment from the `conda/environment.yml` file (which installs the
package in editable mode with the `test`, `dev` and `doc` dependencies):

```bash
git clone https://github.com/openalea/PlantGeomPy.git
cd PlantGeomPy
mamba env create -f conda/environment.yml
mamba activate plantgeom_dev
```

The first time you run the package, it will download the `Julia` binaries and
dependencies, and pre-compile the packages, so it might take a while.

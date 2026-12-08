# Contributing to openalea.plantgeom

First of all, thanks for taking the time to contribute ! All types of contributions are
welcome, from reporting bugs to improving the documentation and the code.

## Code of conduct

Please note that this project is released with a [Contributor Code of Conduct](CODE_OF_CONDUCT.md).
By participating in this project you agree to abide by its terms.

## How to report a bug

Open an issue on the [GitHub repository](https://github.com/openalea/PlantGeom/issues)
describing the bug, the environment (operating system, Python version, package version)
and a minimal script that reproduces the problem.

## How to request a new feature

Open an issue on the [GitHub repository](https://github.com/openalea/PlantGeom/issues)
describing the feature you would like to see and a possible use case.

## How to ask a question

Use the [GitHub Discussions](https://github.com/openalea/PlantGeom/discussions)
to ask questions about the package.

## How to submit code changes

1. Fork the repository and create a dedicated branch from `main`.
2. Install the package in development mode from the `conda/environment.yml` file:
   ```bash
   mamba env create -f conda/environment.yml
   mamba activate plantgeom_dev
   ```
3. Add tests for your changes and make sure they pass: `pytest`.
4. Commit your changes with a clear message and open a pull request.

## Release

This project follows [Semantic Versioning](https://semver.org/). To create a new release,
create a tag starting with `v` (e.g. `v0.1.0`) on the `main` branch. The version is
computed automatically from the git tag by `setuptools_scm`.

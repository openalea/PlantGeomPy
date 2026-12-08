from __future__ import annotations

import sys

from juliacall import Main

from . import load_julia_packages

load_julia_packages("PlantGeom")

plantgeom = Main.seval("""
    module _plantgeom
      using PlantGeom
    end
    _plantgeom
                 """)
sys.modules[__name__] = plantgeom  # mutate myself

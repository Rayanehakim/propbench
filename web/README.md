# PropBench browser lab

[Live lab](https://raw.githack.com/Rayanehakim/propbench/gh-pages/index.html)

From this web folder, use Python 3.12 and run the following to generate both STEP solids and their display meshes before starting the local server.

```sh
python -m pip install cadquery==2.7.0
python geometry.py
python -m http.server 8000 --directory dist
```

Open http://localhost:8000 in a browser. The generator validates both solids and imports the STEP exports for a second validity check. The generated meshes and CAD binaries are served on the live site.

The [APC](https://m-selig.ae.illinois.edu/props/volume-1/data/apcsf_10x4.7_geom.txt) and [GWS](https://m-selig.ae.illinois.edu/props/volume-1/data/gwssf_10x4.7_geom.txt) station tables come from the University of Illinois Propeller Database, volume 1. The study uses an assumed cambered section with 12% thickness, an illustrative root and a 24 mm hub. There is no CFD or manufacturing validation. The aerodynamic data in data.js are a browser snapshot of the 13 source tables in the parent repository.
# PropBench
### Comparing two 10 × 4.7 inch propellers under matched loading

## [Open the interactive 3D lab](https://raw.githack.com/Rayanehakim/propbench/gh-pages/index.html)

Rotate both propellers, inspect a blade section, compare operating points and solve five practice problems. No Python installation required.

**CAD practice** · [APC STEP](https://raw.githack.com/Rayanehakim/propbench/gh-pages/APC.step) · [GWS STEP](https://raw.githack.com/Rayanehakim/propbench/gh-pages/GWS.step) · [Rebuild the models](web/README.md)

The solids approximate the blade sections and hub. Use them for CAD exercises only. All performance curves come from published runs, independently of the 3D geometry.

## Run the Python demo

[Open the notebook in Colab](https://colab.research.google.com/github/Rayanehakim/propbench/blob/main/PropBench.ipynb) or [preview the notebook here](PropBench.ipynb). Run all cells at **4 N**, change `target_N` to **6**, then rerun. Compare the power difference with the interpolation errors before choosing a propeller.

**Rayane Hakim · Aerospace engineering student portfolio · December 2026**

Would you choose a propeller by comparing thrust at the same rpm? That comparison gives the motor two different jobs. PropBench changes the constraint to the same required force and calculates how much power each shaft needs.

[Two-page engineering note](PropBench.pdf) · [Interactive Python notebook](PropBench.ipynb) · [Numerical results](comparison.csv) · [Summer test protocol](BENCH.md)

| Operating point | APC Slow Fly | GWS Slow Fly |
|---|---:|---:|
| 4,000 rpm, static thrust | 2.622 N | 2.968 N |
| 4,000 rpm, shaft power | 17.88 W | 21.18 W |
| 4 N, required speed | 4,813 rpm | 4,606 rpm |
| 4 N, shaft power | 32.96 W | 32.74 W |
| J = 0.40, forward efficiency | 63.25% at 5,018 rpm | 60.00% at 5,015 rpm |

**Decision.** At 4 N the estimated gap is 0.22 W. Decreasing the APC estimate alone by 1% would reverse the ranking. That sensitivity example is hypothetical. No experimental uncertainty interval is available here. Compare both designs on a calibrated bench before choosing hardware. Forward-flow results require a separate facility.

![Static reference curves](static.png)

## Reproduce the comparison

Open the standalone notebook in Jupyter or upload it to Colab. All 13 data tables are embedded. Edit the target force and run the cells in order. Alternatively, from this folder use Python 3.11 or 3.12 with pip and run

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python propbench.py --thrust 4 --density 1.225
python report.py
```

The CLI rejects force requests outside measured support. The common static interval at the reference density is approximately 0.85 to 7.71 N. This interval describes historical data coverage only. It is not a safe operating envelope.

## From observations to estimates

The [University of Illinois Urbana-Champaign database, volume 1](https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html) provides two static tables with 32 observations and 11 forward-flow sweeps with 166 observations. See [direct source links](SOURCES.md). The measured coefficients belong to the UIUC investigators. No UIR tests have been conducted. This software and analysis were developed with AI assistance.

- Convert rpm to revolutions per second n. Using nominal diameter D = 0.254 m and assumed density ρ = 1.225 kg/m³, compute T = CT ρ n² D⁴ and P = CP ρ n³ D⁵. These dimensional values are estimates. Electrical input also includes drive losses.
- At matched force, independently interpolate rpm and shaft watts against the reconstructed thrust grid. At fixed speed, interpolate thrust and watts against rpm. Use adjacent observations only.
- In forward flow, J = V/(nD). Select runs within 25 rpm of 5,000, interpolate CT and CP at J, then evaluate η = J CT / CP. Keep overlapping runs separate. The graph shows the source's rounded η values. Static η is zero, so it cannot rank static thrust performance.
- For a numerical check, withhold each interior point and reconstruct its power from the adjacent force samples. Mean absolute errors are 0.76% for APC and 0.83% for GWS across 14 points each. This tests interpolation across larger gaps. It does not quantify rig accuracy, manufacturing variation or uncertainty at 4 N.

![Forward efficiency and holdout checks](wind.png)

## Scope

The reference curves assume unchanged coefficients at the chosen density. Temperature, actual diameter, blade deformation, Reynolds number, wear, tunnel corrections and specimen variation can affect results. No motor, battery, endurance, flight safety or certification claims follow. The notebook, CLI and plots use the same source snapshot. Rebuild the report only with the verified snapshot because its narrative is specific to these runs.

Reference: J. B. Brandt and M. S. Selig, [Propeller Performance Data at Low Reynolds Numbers](https://m-selig.ae.illinois.edu/pubs/BrandtSelig-2011-AIAA-2011-1255-LRN-Propellers.pdf), AIAA 2011-1255. Source data retain their original attribution.

# Summer 2027 | Proposed validation at UIR

**Scope:** static thrust versus rotational speed. A separate torque transducer is needed for shaft power. A static rig cannot validate forward efficiency.

1. Request access to a supervised university propulsion lab. Confirm exact product variants, condition, actual diameter and each manufacturer's current operating limits with the lab. Use a rated enclosed stand, remote shutdown and lab procedures. Do not operate an exposed rotor or copy historical rpm values into a controller. If either limit is unknown, postpone powered testing.
2. Start with the motor disconnected. Verify force calibration with traceable reference loads spanning the intended range, record zero before and after, and check tachometer readings against a reference. Retain sensor resolution, calibration errors, air pressure and temperature. Establish an uncertainty budget with the supervisor before comparing models.
3. Have the supervisor select at least three approved speeds inside the common measured domain. Alternate propeller order across five independent repeats per point. Keep mounting, clearances, instruments and ambient conditions consistent. Record stable-window averages, spread and anomalies. Never discard an unfavorable result.
4. Copy bench_template.csv to trials.csv. Record APC or GWS, measured rpm, thrust in newtons, local density in kg/m³, a unique trial ID and notes. Run the command below. Positive residual means measured force exceeded the model.

```sh
python propbench.py --bench trials.csv > residuals.csv
```

5. Plot residuals by propeller and speed. Report repeatability separately from calibration and air-density uncertainty. A consistent bias larger than the combined uncertainty warrants checking geometry, mount interference and sensor zero. An overlapping interval leaves the ranking unresolved.
6. If an independently calibrated torque channel exists, calculate shaft watts as 2π × rpm/60 × torque in N·m. Compare power at equal thrust only inside the overlap of measured forces. Voltage × current gives electrical input. Never substitute it for shaft power.

Deliver the unedited logs, calibration record, photos approved by the lab, analysis script and a short note on discrepancies. The included template contains no fabricated trials.

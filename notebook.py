"""Build a self-contained notebook so the study works without local files."""
import json
from pathlib import Path
from textwrap import dedent

cells = []
def add(kind, source):
    cell = dict(cell_type=kind, id=f'pb-{len(cells):02}', metadata={},
                source=dedent(source).strip().splitlines(True))
    if kind=='code':
        cell.update(execution_count=None,outputs=[])
    cells.append(cell)

add('markdown','''# PropBench / Matched thrust study
Rayane Hakim • December 2026

Run all cells in order. Edit the three parameters below, then rerun the analysis. The force and efficiency calculations use separate experiments. Inputs below describe analytical cases only.

[UIUC Propeller Database, Volume 1](https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html) • Brandt and Selig, AIAA 2011-1255. AI-assisted software. No local flight or bench measurements.''')
add('code','''target_N = 4.0  # try 2 or 6
density = 1.225
advance_ratio = 0.40  # try 0.50 to compare overlapping sweeps''')
files = {str(p):p.read_bytes().decode() for p in sorted(Path('data').glob('*.txt'))}
files['SHA256SUMS']=Path('SHA256SUMS').read_text()
code=Path('propbench.py').read_text().split('def main()')[0].replace('ROOT = Path(__file__).resolve().parent','ROOT = folder')
add('markdown','## Source snapshot and computational model\nThe cell below writes the embedded files to a new temporary folder and verifies their checksums.')
add('code',"from tempfile import TemporaryDirectory\nfrom pathlib import Path\nwork=TemporaryDirectory()\nfolder=Path(work.name)\n(folder/'data').mkdir()\nfiles="+repr(files)+"\nfor name, body in files.items():\n    (folder/name).write_bytes(body.encode())\n"+code+"\nverify()")
add('code','''import matplotlib.pyplot as plt
fig, axes = plt.subplots(1,2,figsize=(12,4),layout='constrained')
for name,color in [('APC','#205b71'),('GWS','#b23b21')]:
    rpm,t,p=static_map(name,density)
    speed,power=at_thrust(name,target_N,density)
    print(f'{name}: {speed:.0f} rpm at {target_N} N, {power:.3f} W shaft power')
    axes[0].plot(t,p,'o-',color=color,label=name,ms=4)
    axes[0].scatter([target_N],[power],s=150,edgecolor=color,facecolor='none')
    for rate,eta in efficiency(name,advance_ratio):
        print(f'  J={advance_ratio} at {rate} rpm: {eta:.2%} efficiency')
    axes[1].plot(t[1:-1],cross_validate(name),'o',color=color,label=name,fillstyle='none')
axes[0].set(xlabel='Static thrust (N)',ylabel='Shaft power (W)')
axes[1].set(xlabel='Withheld thrust (N)',ylabel='Power error (%)')
for ax in axes:
    ax.legend()
    ax.grid(alpha=.2)
plt.show()''')
add('markdown','''## Interpreting the result
The right panel tests linear interpolation by removing one interior force sample at a time. The relative error is unchanged by uniform density scaling. Interpolation errors are not measurement confidence intervals. At 4 N the difference is under 1%. Do not infer motor efficiency, battery life or hardware limits from these curves.''')
book=dict(nbformat=4,nbformat_minor=5,metadata={'kernelspec':{'name':'python3','display_name':'Python 3','language':'python'}},cells=cells)
Path('PropBench.ipynb').write_text(json.dumps(book,indent=1))

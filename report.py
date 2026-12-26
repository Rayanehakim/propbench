"""Rebuild the illustrated engineering note and numerical comparison tables."""
import csv

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D

from propbench import (ROOT, NAMES, at_thrust, at_rpm, static_map,
                       runs, cross_validate, efficiency, verify)

INK, PAPER, RED, BLUE = '#232522', '#f7f5ee', '#b23b21', '#205b71'
COLORS = dict(APC=BLUE, GWS=RED)
plt.rcParams.update({'font.size': 10, 'text.color': INK, 'axes.labelcolor': INK,
                     'axes.facecolor': PAPER, 'figure.facecolor': PAPER,
                     'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.spines.left': False, 'axes.edgecolor':'#898981',
                     'xtick.color':INK, 'ytick.color':INK, 'pdf.fonttype':42})


def page(num, title, subtitle):
    fig = plt.figure(figsize=(10, 12))
    fig.text(.07,.953,'RAYANE HAKIM     /     PROPULSION STUDY     01',family='monospace',weight='bold')
    fig.text(.93,.953,f'PROPBENCH     {num} / 2',ha='right',family='monospace')
    for y in [.937,.065]:
        fig.add_artist(Line2D([.07,.93],[y,y],color=INK,lw=.9))
    fig.text(.068,.874,title,size=30,family='serif')
    fig.text(.07,.839,subtitle,size=12)
    fig.text(.07,.034,'Source   UIUC Propeller Database, Vol. 1     /     Brandt & Selig, AIAA 2011-1255',size=9)
    fig.text(.93,.034,'26 DEC 2026',ha='right',family='monospace',size=9)
    return fig


def panel(fig, y, title, xlab, ylab):
    ax = fig.add_axes([.14,y,.775,.198])
    ax.set_title(title,loc='left',fontweight='bold',pad=13)
    ax.grid(axis='y',color='#d8d6ce',lw=.7)
    ax.set_axisbelow(True)
    ax.set(xlabel=xlab,ylabel=ylab)
    return ax


def finish(fig, pdf, name):
    pdf.savefig(fig)
    fig.savefig(ROOT / (name+'.png'),dpi=155)
    plt.close(fig)


def draw():
    verify()
    with PdfPages(ROOT/'PropBench.pdf') as pdf:
        f = page(1,'Same size. Different load.','APC and GWS Slow Fly     /     10 × 4.7 in     /     Static reference density 1.225 kg/m³')
        a=panel(f,.55,'01    Holding rotational speed fixed','Rotational speed (rpm)','Thrust (N)')
        b=panel(f,.238,'02    Holding thrust fixed','Static thrust (N)','Shaft power (W)')
        for name,color in COLORS.items():
            rpm,t,p=static_map(name)
            a.plot(rpm,t,'o-',color=color,label=name,ms=4,lw=1.8)
            b.plot(t,p,'o-',color=color,label=name,ms=4,lw=1.8)
        for ax,x in [(a,4000),(b,4)]:
            ax.axvline(x,ls=':',color=INK)
            ax.legend(frameon=False,loc='upper left',ncol=2)
        f.text(.07,.137,'At 4 N, the apparent advantage is only 0.22 W.',size=19,family='serif',color=RED)
        f.text(.07,.089,'At 4,000 rpm GWS produces 13.2% more thrust and absorbs 18.5% more shaft power. At equal thrust,\nthe curves nearly coincide. The 0.68% power gap is too small to justify a hardware choice on its own.',size=11,linespacing=1.55)
        finish(f,pdf,'static')
        f=page(2,'What changes in forward flow?','Near 5,000 rpm     /     Points show published runs. Overlapping sweeps stay separate.')
        a=panel(f,.55,'03    Propulsive efficiency in positive thrust','Advance ratio J','Efficiency (%)')
        b=panel(f,.238,'04    Static interpolation check, interior samples only','Withheld thrust (N)','Power error (%)')
        for name,color in COLORS.items():
            for path,(j,ct,cp,eta) in runs(name):
                rpm=int(path.stem.split('_')[-1])
                if abs(rpm-5000)>25:
                    continue
                mask=(ct>0)&(cp>0)
                a.plot(j[mask],100*eta[mask],marker='o' if rpm>=5000 else 'x',color=color,
                       ms=4,lw=1.4,label=f'{name} {rpm}')
            b.plot(static_map(name)[1][1:-1],cross_validate(name),'o',ms=6,label=name,
                   markerfacecolor='none' if name=='GWS' else color,color=color)
        a.legend(frameon=False,loc='lower left',fontsize=9,ncol=2)
        a.axvline(.4,ls=':',color=INK)
        b.axhline(0,lw=.9,color=INK)
        b.legend(frameon=False,ncol=2)
        f.text(.07,.137,'The operating point matters.',size=19,family='serif',color=RED)
        f.text(.07,.089,'At J = 0.40, APC reaches 63.25% versus 60.00% for GWS at slightly different speeds. The lower plot\nchecks interpolation, not experimental uncertainty. A static bench cannot validate this forward-flow result.',size=11,linespacing=1.55)
        finish(f,pdf,'wind')
    with (ROOT/'comparison.csv').open('w',newline='') as out:
        w=csv.writer(out)
        w.writerow(['target_N','APC_rpm','APC_W','GWS_rpm','GWS_W','GWS_vs_APC_pct'])
        for target in np.arange(1,7.51,.25):
            r,p=at_thrust('APC',target)
            s,q=at_thrust('GWS',target)
            w.writerow([target,r,p,s,q,100*(q/p-1)])


if __name__=='__main__':
    draw()

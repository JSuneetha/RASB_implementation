"""Regenerate the block diagrams of the RASB paper (Figs. 1-5).

One accent colour (navy) with a light tint; everything else neutral.
Usage:  python make_diagrams.py   -> PNG files in ./figures
"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle, FancyBboxPatch
plt.rcParams['font.family']='DejaVu Sans'; plt.rcParams['mathtext.fontset']='dejavusans'; plt.rcParams['text.color']='#1A1A1A'
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'figures'); os.makedirs(OUT,exist_ok=True)
K='#1F4E79'      # accent: navy (borders and arrows)
G='#DCE6F1'      # light tint: header bands and terminals
DG='#7F9DBF'     # dashed group frames
TXT='#1A1A1A'
def setup(w,h,xl,yl):
    fig,ax=plt.subplots(figsize=(w,h)); ax.set_xlim(0,xl); ax.set_ylim(0,yl); ax.axis('off'); return fig,ax
def box(ax,x,y,w,h,text,fs=7.8,bold=False,fill='white',ls='-',lw=0.9,rounded=False):
    if rounded:
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0,rounding_size=0.35',fc=fill,ec=K,lw=lw,ls=ls,zorder=3))
    else:
        ax.add_patch(Rectangle((x,y),w,h,fc=fill,ec=K,lw=lw,ls=ls,zorder=3))
    ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=fs,weight='bold' if bold else 'normal',zorder=4,linespacing=1.35)
def tbox(ax,x,y,w,h,title,lines,fs=7.6,tfs=7.6,th=0.55):
    ax.add_patch(Rectangle((x,y),w,h,fc='white',ec=K,lw=0.9,zorder=3))
    ax.add_patch(Rectangle((x,y+h-th),w,th,fc=G,ec=K,lw=0.9,zorder=3))
    ax.text(x+w/2,y+h-th/2,title,ha='center',va='center',fontsize=tfs,weight='bold',zorder=4)
    n=len(lines); top=y+h-th
    for i,l in enumerate(lines):
        ax.text(x+w/2,top-(i+0.5)*(h-th)/n,l,ha='center',va='center',fontsize=fs,zorder=4)
def arrow(ax,x0,y0,x1,y1,style='-|>',ls='-',lw=0.9):
    ax.annotate('',xy=(x1,y1),xytext=(x0,y0),arrowprops=dict(arrowstyle=style,color=K,lw=lw,ls=ls,mutation_scale=9,shrinkA=0,shrinkB=0),zorder=5)
def line(ax,xs,ys,ls='-',lw=0.9,color=K): ax.plot(xs,ys,color=color,lw=lw,ls=ls,zorder=2)
def diamond(ax,cx,cy,dw,dh,text,fs=7.6):
    ax.add_patch(Polygon([[cx-dw,cy],[cx,cy+dh],[cx+dw,cy],[cx,cy-dh]],closed=True,fc='white',ec=K,lw=0.9,zorder=3))
    ax.text(cx,cy,text,ha='center',va='center',fontsize=fs,zorder=4,linespacing=1.25)
def lab(ax,x,y,t,fs=7.2,**k): ax.text(x,y,t,fontsize=fs,style='italic',zorder=6,**k)
def frame(ax,x,y,w,h,title=None):
    ax.add_patch(Rectangle((x,y),w,h,fc='none',ec=DG,lw=0.8,ls=(0,(4,3)),zorder=1))
    if title: lab(ax,x+0.2,y+h-0.3,title,va='center')
def save(fig,name):
    fig.savefig(os.path.join(OUT, f'{name}.png'),dpi=300,bbox_inches='tight',pad_inches=0.03,facecolor='white')


def fig1_block_diagram():
    fig,ax=plt.subplots(figsize=(7.4,4.9))
    ax.set_xlim(0,15.0); ax.set_ylim(0,9.8); ax.axis('off')
    FS=7.7; TFS=7.4
    def box(x,y,w,h,title,lines,fs=FS):
        ax.add_patch(Rectangle((x,y),w,h,fc='white',ec=K,lw=0.9,zorder=3))
        th=0.6
        ax.add_patch(Rectangle((x,y+h-th),w,th,fc=G,ec=K,lw=0.9,zorder=3))
        ax.text(x+w/2,y+h-th/2,title,ha='center',va='center',fontsize=TFS,weight='bold',zorder=4)
        n=len(lines); top=y+h-th
        for i,l in enumerate(lines):
            ax.text(x+w/2,top-(i+0.5)*(h-th)/n,l,ha='center',va='center',fontsize=fs,zorder=4)
    def arrow(x0,y0,x1,y1):
        ax.annotate('',xy=(x1,y1),xytext=(x0,y0),arrowprops=dict(arrowstyle='-|>',color=K,lw=0.9,mutation_scale=9,shrinkA=0,shrinkB=0),zorder=5)
    def lab(x,y,t,**k): ax.text(x,y,t,fontsize=7.8,style='italic',zorder=6,**k)

    ax.add_patch(Rectangle((0.1,5.0),14.85,4.7,fc='none',ec=DG,lw=0.8,ls=(0,(4,3))))
    lab(0.3,9.42,'Public stages: computed identically by Alice and Bob, no messages',va='center')
    ax.add_patch(Rectangle((0.1,0.1),14.85,4.6,fc='none',ec=DG,lw=0.8,ls=(0,(4,3))))
    lab(0.3,0.42,'Interactive stages: authenticated classical channel',va='center')

    w=3.3; h=3.6; y=5.35; xs=[0.35,4.05,7.75,11.45]
    box(xs[0],y,w,h,'Layer 0 · Inputs',['Sifted keys x, y','Time-tag features','Noise scores $s_i$',r'Disclosed bits $\mathcal{D}$'])
    box(xs[1],y,w,h,'Layer 1 · Calibration',[r'Isotonic map $g$ on $\mathcal{D}$',r'$\hat{p}_i = g(s_i)$',r'$L_i=\ln[(1-\hat{p}_i)/\hat{p}_i]$'])
    box(xs[2],y,w,h,'Layer 2 · Code choice',[r'$\hat{H}=\frac{1}{n}\sum h(\hat{p}_i)$',r'Rate $R_0$ from $\hat{H}$','PEG bank, N = 16 384'])
    box(xs[3],y,w,h,'Layer 3 · Mapping',[r'Sort bits by $\hat{p}_i$','Sort nodes by degree',r'Public permutation $\pi$'])
    for i in range(3): arrow(xs[i]+w,y+h/2-0.3,xs[i+1],y+h/2-0.3)
    arrow(xs[3]+w/2,y,xs[3]+w/2,4.0)

    bh=1.9; by=2.1
    box(11.45,by,3.3,bh,'Layer 4 · Alice',['Send syndrome',r'$s = Hx_\pi$ (d punctured)'])
    box(7.75,by,3.3,bh,'Layer 4 · Bob',['Sum-product BP',r'with priors $L_i$'])
    arrow(11.45,by+bh/2-0.3,11.05,by+bh/2-0.3)
    cx,cy=5.75,by+bh/2-0.3; dw,dh=1.2,0.85
    ax.add_patch(Polygon([[cx-dw,cy],[cx,cy+dh],[cx+dw,cy],[cx,cy-dh]],closed=True,fc='white',ec=K,lw=0.9,zorder=3))
    ax.text(cx,cy,'Converged?',ha='center',va='center',fontsize=FS,weight='bold',zorder=4)
    arrow(7.75,cy,cx+dw,cy)
    # retry
    ax.add_patch(Rectangle((7.75,0.85),3.3,0.95,fc='white',ec=K,lw=0.9,zorder=3))
    ax.text(9.4,1.325,'Reveal d/10 more\npunctured symbols',ha='center',va='center',fontsize=FS-0.4,zorder=4)
    ax.plot([cx,cx],[cy-dh,1.325],color=K,lw=0.9,zorder=2)
    arrow(cx,1.325,7.75,1.325)
    lab(cx+0.12,cy-dh-0.25,'No',va='center')
    arrow(9.4,1.8,9.4,by)
    # verify
    box(0.45,by,3.45,bh,'Layer 5 · Verification',['61-bit hash check','Toeplitz amplification'])
    arrow(cx-dw,cy,3.9,cy)
    lab((cx-dw+3.9)/2,cy+0.25,'Yes',ha='center',va='center')
    arrow(2.175,by,2.175,1.25)
    ax.text(2.175,1.05,'Secret key',ha='center',va='top',fontsize=FS,weight='bold')
    save(fig,'fig1_block_diagram')
    plt.close(fig)

def fig2_system_model():
    fig,ax=setup(7.4,4.6,15,9.3)
    # top: physical chain
    frame(ax,0.1,4.55,14.8,4.6,'Physical link and public side information')
    box(ax,0.35,6.6,2.25,1.5,'Alice\nsource and\nencoder')
    box(ax,3.2,6.6,2.95,1.5,'Quantum\nchannel (fibre,\n0.2 dB/km)')
    box(ax,6.8,6.6,2.6,1.5,'Bob\nsingle-photon\ndetectors')
    arrow(ax,2.6,7.35,3.2,7.35); arrow(ax,6.15,7.35,6.8,7.35)
    # noise sources
    for i,(t) in enumerate(['Dark counts','Afterpulses','Accidental\ncoincidences']):
        yy=8.55-i*0.0
    box(ax,6.55,4.8,3.1,1.3,'Noise clicks: dark counts,\nafterpulses and\naccidental coincidences',fs=6.6,fill=G)
    arrow(ax,8.1,6.1,8.1,6.6)
    # outputs
    box(ax,10.3,7.25,4.3,0.95,'Clicks → sifting → keys x, y',fs=7.4)
    box(ax,10.3,5.35,4.3,1.35,'Public time tags →\nnoise classifier → scores $s_i$\n(bit-agnostic features $z_i$)',fs=7.2)
    line(ax,[9.4,9.85,9.85],[7.35,7.35,6.0]); arrow(ax,9.85,7.72,10.3,7.72); arrow(ax,9.85,6.0,10.3,6.0)
    line(ax,[9.4,9.85],[7.35,7.35]); line(ax,[9.85,9.85],[7.72,6.0])
    # bottom: equivalent channel model
    frame(ax,0.1,0.1,14.8,4.25,'Equivalent channel seen by the decoder')
    # uniform BSC
    def bsc(x0,y0,lbl_top,lbl_cross,title):
        xs,xe=x0,x0+2.6
        for yy,b in [(y0+1.6,'0'),(y0,'1')]:
            ax.add_patch(Circle((xs,yy),0.18,fc='white',ec=K,lw=0.9,zorder=4)); ax.text(xs,yy,b,ha='center',va='center',fontsize=7,zorder=5)
            ax.add_patch(Circle((xe,yy),0.18,fc='white',ec=K,lw=0.9,zorder=4)); ax.text(xe,yy,b,ha='center',va='center',fontsize=7,zorder=5)
        arrow(ax,xs+0.18,y0+1.6,xe-0.18,y0+1.6); arrow(ax,xs+0.18,y0,xe-0.18,y0)
        arrow(ax,xs+0.18,y0+1.55,xe-0.18,y0+0.05,ls='--'); arrow(ax,xs+0.18,y0+0.05,xe-0.18,y0+1.55,ls='--')
        ax.text(x0+1.3,y0+1.85,lbl_top,ha='center',fontsize=7)
        ax.text(x0+1.3,y0+0.8+0.33,lbl_cross,ha='center',fontsize=7,style='italic',bbox=dict(fc='white',ec='none',pad=0.5),zorder=6)
        ax.text(x0+1.3,y0-0.55,title,ha='center',fontsize=7.4,weight='bold')
        ax.text(xs-0.35,y0+0.8,'$x_i$',ha='right',va='center',fontsize=8); ax.text(xe+0.35,y0+0.8,'$y_i$',ha='left',va='center',fontsize=8)
    bsc(1.2,1.15,'$1-Q$','$Q$','Standard model: one BSC(Q)')
    ax.text(5.35,1.95,'vs',fontsize=9,weight='bold',ha='center',va='center')
    bsc(7.0,1.15,r'$1-p_i$','$p_i$','RASB model: BSC($p_i$) for every bit')
    box(ax,11.2,1.0,3.4,2.45,'Minimum disclosure\n\n$\\sum_i h(p_i)\\ \\leq\\ n\\,h(Q)$\n\n(Jensen; equality only\nif all $p_i$ are equal)',fs=7.2)
    arrow(ax,10.55,1.95,11.2,1.95)
    save(fig,'fig2_system_model')
    plt.close(fig)

def fig3_mapping():
    import numpy as np
    fig,ax=setup(7.4,4.0,15,7.9)
    deg=[7,5,4,3,3,3,3,2,2,2]
    p=[0.31,0.18,0.09,0.05,0.03,0.02,0.01,0.01]
    nv=len(deg); nc=7
    vx=np.linspace(1.3,12.6,nv); cx=np.linspace(2.0,11.9,nc)
    vy=4.6; cy=7.3
    rng=np.random.default_rng(3)
    for j,dv in enumerate(deg):
        cs=sorted(rng.choice(nc,size=min(dv,nc),replace=False))
        if dv>nc: cs=list(range(nc))
        for c in cs: line(ax,[vx[j],cx[c]],[vy+0.22,cy-0.22],lw=0.6,color='#8C9DB5')
    for c in range(nc):
        ax.add_patch(Rectangle((cx[c]-0.22,cy-0.22),0.44,0.44,fc=G,ec=K,lw=0.9,zorder=4))
    for j,dv in enumerate(deg):
        punct=j>=len(p)
        ax.add_patch(Circle((vx[j],vy),0.24,fc='white' if not punct else G,ec=K,lw=0.9,zorder=4,ls='-' if not punct else (0,(2,1.5))))
        ax.text(vx[j],vy,str(dv),ha='center',va='center',fontsize=7,zorder=5)
    ax.text(13.35,cy,'Check nodes',va='center',fontsize=7.6)
    ax.text(13.35,vy,'Variable nodes\n(label = degree)',va='center',fontsize=7.6)
    # key bits
    by=1.35
    for j in range(len(p)):
        h=p[j]/0.31*1.5
        ax.add_patch(Rectangle((vx[j]-0.25,by),0.5,h,fc='#8FAADC',ec=K,lw=0.7,zorder=3))
        ax.text(vx[j],by-0.3,f'{p[j]:.2f}',ha='center',va='top',fontsize=6.8)
        arrow(ax,vx[j],by+h+0.12,vx[j],vy-0.26)
    for j in range(len(p),nv):
        box(ax,vx[j]-0.48,by,0.96,1.05,'d\nsymb.',fs=6.4,fill='white',ls=(0,(2,1.5)))
        arrow(ax,vx[j],by+1.05,vx[j],vy-0.26)
    line(ax,[0.6,12.2],[by,by],lw=0.7)
    ax.text(13.35,by+0.75,'Key bits sorted\nby $\\hat{p}_i$ (bar height)',va='center',fontsize=7.6)
    ax.text(vx[0]-0.5,by-0.3,'$\\hat{p}_i$:',fontsize=7,ha='right',va='top')
    # annotations
    arrow(ax,vx[0],0.45,vx[6],0.45,style='<|-|>')
    lab(ax,(vx[0]+vx[6])/2,0.2,'least reliable → highest degree  …  most reliable → low degree',ha='center',va='top',fs=6.9)
    lab(ax,(vx[8]+vx[9])/2+0.35,0.05,'d modulated symbols on the\nlowest-degree nodes (punctured,\nthen shortened)',ha='center',va='bottom',fs=6.3)
    save(fig,'fig3_mapping')
    plt.close(fig)

def fig4_flowchart():
    """Flowchart of Algorithm 1 in a wide two-row layout (line numbers in italics)."""
    fig,ax=setup(7.4,3.55,16.4,7.7)
    W=2.75; H=1.15
    def b(cx,cy,t,ln=None,rounded=False,fill='white',w=W,above=True):
        box(ax,cx-w/2,cy-H/2,w,H,t,fs=6.7,rounded=rounded,fill=fill)
        if ln: lab(ax,cx,cy+H/2+0.12 if above else cy-H/2-0.12,ln,ha='center',va='bottom' if above else 'top',fs=6.4)
    y1=6.15; xs=[1.575,4.725,7.875,11.025,14.175]
    b(xs[0],y1,'Start: frames x, y,\nscores $s_i$, bits $\\mathcal{D}$',rounded=True,fill=G)
    b(xs[1],y1,'Isotonic fit $g$ on $\\mathcal{D}$;\n$\\hat{p}_i=g(s_i)$, $L_i$','Lines 1–2')
    b(xs[2],y1,'$\\hat{H}$ = mean $h(\\hat{p}_i)$;\n$R_0$ from Eq. (5)','Lines 3–4')
    b(xs[3],y1,'Map bits by $\\hat{p}_i$\nto nodes by degree','Line 5')
    b(xs[4],y1,'Alice sends $s=Hx_\\pi$\n(d punctured)','Line 6')
    for k in range(4): arrow(ax,xs[k]+W/2,y1,xs[k+1]-W/2,y1)
    y2=3.5
    b(xs[4],y2,'Bob: sum-product\nBP, priors $L_i$')
    lab(ax,xs[4]+W/2+0.08,y2+H/2,'Line 8',ha='left',va='bottom',fs=6.4)
    arrow(ax,xs[4],y1-H/2,xs[4],y2+H/2)
    cv=10.9; hs=7.4; dw=1.3; dh=0.78
    diamond(ax,cv,y2,dw,dh,'Converged?',fs=6.9); lab(ax,cv,y2+dh+0.1,'Lines 7–10',ha='center',va='bottom',fs=6.4)
    diamond(ax,hs,y2,dw,dh,'Hashes\nmatch?',fs=6.7); lab(ax,hs,y2+dh+0.1,'Line 11',ha='center',va='bottom',fs=6.4)
    b(4.15,y2,'Toeplitz privacy\namplification','Line 12',above=False)
    b(1.3,y2,'Output: key\nand leak$_{EC}$',rounded=True,fill=G,w=2.3)
    arrow(ax,xs[4]-W/2,y2,cv+dw,y2)
    arrow(ax,cv-dw,y2,hs+dw,y2); lab(ax,(cv-dw+hs+dw)/2,y2+0.14,'Yes',ha='center',va='bottom')
    arrow(ax,hs-dw,y2,4.15+W/2,y2); lab(ax,(hs-dw+4.15+W/2)/2,y2+0.14,'Yes',ha='center',va='bottom')
    arrow(ax,4.15-W/2,y2,1.3+1.15,y2)
    y3=1.0
    diamond(ax,cv,y3,dw,0.72,'All symbols\nshortened?',fs=6.5)
    b(xs[4],y3,'Alice reveals d/10\nmore symbols','Line 9',above=False)
    b(hs,y3,'Discard frame\n(counted in FER)')
    arrow(ax,cv,y2-dh,cv,y3+0.72); lab(ax,cv+0.12,(y2-dh+y3+0.72)/2,'No',va='center')
    arrow(ax,cv+dw,y3,xs[4]-W/2,y3); lab(ax,(cv+dw+xs[4]-W/2)/2,y3+0.14,'No',ha='center',va='bottom')
    arrow(ax,xs[4],y3+H/2,xs[4],y2-H/2)
    arrow(ax,cv-dw,y3,hs+W/2,y3); lab(ax,(cv-dw+hs+W/2)/2,y3+0.14,'Yes',ha='center',va='bottom')
    arrow(ax,hs,y2-dh,hs,y3+H/2); lab(ax,hs+0.12,(y2-dh+y3+H/2)/2,'No',va='center')
    save(fig,'fig4_flowchart')
    plt.close(fig)

def fig5_message_sequence():
    fig,ax=setup(7.0,4.4,14,11.2)
    A=3.0; B=10.0
    box(ax,A-1.2,10.2,2.4,0.75,'Alice',fs=8.2,bold=True,fill=G)
    box(ax,B-1.2,10.2,2.4,0.75,'Bob',fs=8.2,bold=True,fill=G)
    line(ax,[A,A],[0.3,10.2],ls=(0,(3,2)),lw=0.8,color=DG); line(ax,[B,B],[0.3,10.2],ls=(0,(3,2)),lw=0.8,color=DG)
    box(ax,A-1.0,9.0,B-A+2.0,0.95,'Layers 1–3: calibration, code choice and mapping\ncomputed locally from public data (no messages)',fs=6.8)
    def msg(y,frm,to,text,dash=False):
        arrow(ax,frm,y,to,y,ls='--' if dash else '-')
        ax.text((A+B)/2,y+0.12,text,ha='center',va='bottom',fontsize=7.0,zorder=6)
    msg(8.45,A,B,'1. Syndrome $s = Hx_\\pi$ (d symbols punctured)')
    # loop frame
    ax.add_patch(Rectangle((A-1.5,4.25),B-A+4.4,3.65,fc='none',ec=K,lw=0.9,zorder=1))
    ax.add_patch(Rectangle((A-1.5,7.45),2.1,0.45,fc=G,ec=K,lw=0.9,zorder=2))
    ax.text(A-1.4,7.675,'loop',fontsize=7.2,weight='bold',va='center')
    lab(ax,A+0.8,7.675,'[until BP converges or all d symbols are shortened]',va='center',fs=6.8)
    ax.add_patch(Rectangle((B-0.18,5.4),0.36,1.6,fc='white',ec=K,lw=0.9,zorder=4))
    ax.text(B+0.35,6.2,'Sum-product BP\nwith priors $L_i$',fontsize=6.9,va='center')
    msg(6.35,B,A,'2. Decoding failed (short request)',dash=True)
    msg(4.75,A,B,'3. Values of d/10 punctured symbols')
    msg(3.55,B,A,'4. Decoding converged',dash=True)
    msg(2.55,A,B,'5. Hash key and 61-bit tag of Alice’s key')
    msg(1.6,B,A,'6. Match: keep frame; mismatch: discard',dash=True)
    msg(0.65,A,B,'7. Toeplitz seed (both compress the key)')
    save(fig,'fig5_message_sequence')
    plt.close(fig)

if __name__ == "__main__":
    fig1_block_diagram(); fig2_system_model(); fig3_mapping()
    fig4_flowchart(); fig5_message_sequence()
    print("diagrams written to", OUT)

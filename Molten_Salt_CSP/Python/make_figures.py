"""Regenerate original plots with matplotlib; no borrowed image assets."""
from pathlib import Path
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import csp_model as m

OUT=Path(__file__).resolve().parents[1]/"Figures"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.size":11,"font.family":"DejaVu Sans","svg.fonttype":"none","axes.spines.top":False,"axes.spines.right":False})
COL={"hot":"#BA5035","cold":"#316B86","water":"#367C94","steam":"#634BA3","heat":"#CE8C22","ink":"#203449","slip":"#BD663C"}

def save(fig,name):
    fig.savefig(OUT/(name+".svg"),bbox_inches="tight",facecolor="white",metadata={"Date":None})
    fig.savefig(OUT/(name+".png"),dpi=130,bbox_inches="tight",facecolor="white")
    plt.close(fig)

def schematic():
    fig,ax=plt.subplots(figsize=(13,6.7))
    ax.set(xlim=(0,13),ylim=(0,7.3)); ax.axis("off")
    def box(x,y,w,h,txt,fc,ec):
        p=FancyBboxPatch((x,y),w,h,boxstyle="round,pad=.04,rounding_size=.12",fc=fc,ec=ec,lw=1.6)
        ax.add_patch(p); ax.text(x+w/2,y+h/2,txt,ha="center",va="center",color=COL["ink"],fontweight="semibold",fontsize=11)
    def arrow(a,b,color,label=None,at=None,rad=0,ls="-"):
        ax.add_patch(FancyArrowPatch(a,b,arrowstyle="-|>",mutation_scale=16,color=color,lw=2,connectionstyle=f"arc3,rad={rad}",linestyle=ls))
        if label: ax.text(*(at or ((a[0]+b[0])/2,(a[1]+b[1])/2+.15)),label,ha="center",va="bottom",color=color,fontsize=10,backgroundcolor="white")
    ax.text(.2,7.05,"Concentrated solar thermal power • two circuits, one heat exchanger",fontsize=19,weight="bold",color=COL["ink"])
    ax.text(.2,6.55,"CHARGE  |  daylight",fontsize=11,weight="bold",color=COL["cold"])
    box(.3,4.9,2.0,1.1,"Cold salt tank\n290 °C","#E7F2F6",COL["cold"])
    box(2.9,4.9,1.65,1.1,"Charge\npump","#F3F6F8",COL["cold"])
    box(5.15,4.9,2.0,1.1,"Tower\nreceiver","#FFF0D6",COL["heat"])
    box(7.75,4.9,2.0,1.1,"Hot salt tank\n565 °C","#FCE8E0",COL["hot"])
    arrow((2.32,5.45),(2.88,5.45),COL["cold"])
    arrow((4.57,5.45),(5.13,5.45),COL["cold"])
    arrow((7.17,5.45),(7.73,5.45),COL["hot"])
    arrow((6.15,6.84),(6.15,6.03),COL["heat"],"Solar heat",(7.05,6.43))
    ax.text(1.65,4.35,"DISCHARGE  |  stored heat",fontsize=11,weight="bold",color=COL["hot"])
    box(7.75,3.2,2,0.8,"Discharge pump","#FFF2EE",COL["hot"])
    box(5.15,2.4,2,1.6,"Steam generator\nseparate salt and\nwater channels","#F9F4E6",COL["heat"])
    arrow((8.75,4.88),(8.75,4.02),COL["hot"])
    arrow((7.73,3.6),(7.17,3.6),COL["hot"])
    arrow((5.13,3.6),(1.3,3.6),COL["cold"],"Cooled liquid salt",(3.15,3.72))
    arrow((1.3,3.6),(1.3,4.88),COL["cold"])
    ax.text(.2,2.03,"WATER / STEAM RANKINE LOOP",fontsize=11,weight="bold",color=COL["steam"])
    box(.3,.55,2,1.0,"Condenser\n4 → 1","#E7F2F6",COL["water"])
    box(2.9,.55,1.65,1.0,"Feed pump\n1 → 2","#E7F2F6",COL["water"])
    box(7.75,.55,2,1.0,"Turbine\n3 → 4","#F0EAF9",COL["steam"])
    box(10.45,.55,2,1.0,"Generator\nelectricity","#E9F1E6","#527B50")
    arrow((2.32,1.05),(2.88,1.05),COL["water"])
    arrow((4.57,1.05),(5.55,2.38),COL["water"],"2  Liquid",(4.8,1.65))
    arrow((6.75,2.38),(8.75,1.57),COL["steam"],"3  Steam",(7.67,2.08))
    arrow((9.77,1.05),(10.43,1.05),"#527B50")
    # route turbine outlet below units, with bends and arrow at condenser
    ax.plot([8.75,8.75,1.3],[.53,.18,.18],color=COL["steam"],lw=2)
    arrow((1.3,.18),(1.3,.53),COL["steam"])
    ax.text(5,.21,"4  Wet exhaust to condenser",color=COL["steam"],ha="center",va="bottom",fontsize=9,backgroundcolor="white")
    arrow((.3,1.05),(.05,1.05),COL["heat"])
    ax.text(.28,1.65,"Heat rejection",color=COL["heat"],fontsize=10)
    save(fig,"system_schematic")

def profiles():
    r=m.solve(); p=r["inputs"]; L=p["tube_L"]; Le=r["Lpre_m"]; G=r["mass_flux"]
    s=np.linspace(0,L,401); s_b=np.linspace(Le,L,400)
    x=(s_b-Le)/(L-Le)
    h=r["rankine"]["h2"]+r["qline_W_m"]*s/r["tube_mdot"]
    T_water=np.minimum(m.T_H,m.T_L+(m.T_H-m.T_L)*s/Le) # visualization only
    T_salt=p["cold_C"]+(p["hot_C"]-p["cold_C"])*s/L
    fig,axs=plt.subplots(2,2,figsize=(10.8,7.7),layout="constrained")
    for ax in axs.flat:
        ax.axvspan(0,Le,color="#e3f1f5",alpha=.85)
        ax.axvspan(Le,L,color="#fdf2dd",alpha=.8)
        ax.axvline(Le,color="#607080",ls="--",lw=1)
        ax.set(xlim=(0,L),xlabel="Water flow coordinate s (m)")
        ax.grid(alpha=.15)
    a=axs[0,0]
    a.plot(s,T_water,color=COL["water"],lw=2.5,label="Water (preheat T approx.)")
    a.plot(s,T_salt,color=COL["hot"],lw=2.5,label="Salt (flows toward s=0)")
    a.set(ylabel="Temperature (°C)",title="Counterflow temperature profile")
    a.legend(loc="lower right",fontsize=9)
    a=axs[0,1];a.plot(s,h/1000,color=COL["ink"],lw=2.5)
    a.set(ylabel="Enthalpy (kJ/kg)",title="Uniform heat per tube length")
    a.annotate("Saturated liquid",xy=(Le,m.HF/1000),xytext=(8,620),arrowprops={"arrowstyle":"->","color":COL["ink"]},fontsize=9)
    a=axs[1,0];a.plot(s_b,x,color=COL["heat"],lw=2.5,label="Mass quality x")
    a.plot(s_b,[m.alpha(z) for z in x],color=COL["water"],lw=2.5,label="Void fraction · HEM")
    a.plot(s_b,[m.alpha(z,2) for z in x],color=COL["slip"],ls="--",lw=2,label="Void fraction · S=2")
    a.set(ylabel="Fraction",ylim=(0,1.04),title="Vapor volume rises faster than mass quality")
    a.legend(loc="lower right",fontsize=9)
    a=axs[1,1]
    v=m.VF+x*(m.VG-m.VF)
    a.plot(s_b,p["f_tp"]*G**2*v/(2*p["tube_D"])/1000,color=COL["hot"],label="Friction")
    a.plot(s_b,np.full_like(x,G**2*(m.VG-m.VF)/(L-Le)/1000),color=COL["heat"],label="Acceleration")
    a.plot(s_b,m.g/v/1000,color=COL["water"],label="Gravity · HEM")
    a.plot([0,Le],[p["rho_preheat"]*m.g/1000]*2,color=COL["water"],ls=":")
    a.set(ylabel="Pressure gradient (kPa/m)",title="Gravity falls as vapor expands",ylim=(0,10))
    a.legend(fontsize=9)
    fig.suptitle("Steam-generator study | 5.48 m preheat + 14.52 m boiling",fontsize=17,weight="bold",color=COL["ink"])
    save(fig,"tube_profiles")

def comparison():
    r=m.solve(); datasets=[r["preheat"],r["boiling_HEM"],r["boiling_slip2"]]
    fig,ax=plt.subplots(figsize=(8.8,3.4),layout="constrained")
    names=["Preheat","Boiling · HEM","Boiling · S=2 sensitivity"]
    left=np.zeros(3)
    for key,label,c in [("fr_Pa","Friction",COL["hot"]),("acc_Pa","Acceleration",COL["heat"]),("grav_Pa","Gravity",COL["water"])]:
        vals=np.array([d[key]/1000 for d in datasets])
        ax.barh(names,vals,left=left,color=c,label=label,height=.55);left+=vals
    for i,v in enumerate(left):ax.text(v+.8,i,f"{v:.2f}",va="center",weight="bold")
    ax.set(xlim=(0,58),xlabel="Static pressure change (kPa)",title="Pressure-drop contributions in the vertical tube")
    ax.invert_yaxis();ax.legend(loc="lower right",fontsize=9)
    save(fig,"pressure_components")

if __name__=="__main__":
    schematic();profiles();comparison()

"""Educational two-tank solar-salt / simple Rankine system, SI units.
No third-party libraries required. Not a design-qualified model.
"""
from dataclasses import dataclass, asdict
import json
import math

g = 9.81

@dataclass(frozen=True)
class Inputs:
    duty: float = 1e6  # thermal W delivered to water
    hours: float = 4
    hot_C: float = 565
    cold_C: float = 290
    cp_salt: float = 1500  # J/(kg K), representative constant
    rho_salt: float = 1899  # kg/m3, 300 C cold-side approximation
    mu_salt: float = 0.00326  # Pa s, 300 C
    salt_D: float = .05
    salt_L: float = 50
    salt_K: float = 8
    salt_roughness: float = 4.5e-5
    salt_pump_eta: float = .75
    tubes: int = 8
    tube_D: float = .025
    tube_L: float = 20
    angle_deg: float = 90
    rho_preheat: float = 920  # representative liquid density
    f_preheat: float = .03  # assumed Darcy factors
    f_tp: float = .02
    pump_eta: float = .75
    turbine_eta: float = .8

# NISTIR 5078, saturation at 2.0 and 0.010 MPa, respectively.
P_H, T_H, RHOF, RHOG, HF, HG, SF, SG = 2e6, 212.377, 849.80, 10.042, 908500., 2798300., 2446.8, 6339.0
P_L, T_L, RHOFL, RHOGL, HFL, HGL, SFL, SGL = 1e4, 45.806, 989.83, .068166, 191810., 2583900., 649.20, 8148.8
HFG = HG-HF
VF, VG = 1/RHOF, 1/RHOG

def area(D):
    if D <= 0: raise ValueError("Diameter must be positive")
    return math.pi*D**2/4

def alpha(x, slip=1.):
    if not 0 <= x <= 1 or slip <= 0:
        raise ValueError("Require 0 <= quality <= 1 and slip > 0")
    if x in (0,1): return float(x)
    return 1/(1+slip*(1-x)/x*RHOG/RHOF)

def holdup_density(x, slip=1.):
    a = alpha(x, slip)
    return (1-a)*RHOF+a*RHOG

def momentum_volume(x, slip=1.):
    if x==0: return VF
    if x==1: return VG
    a=alpha(x, slip)
    return x*x/(a*RHOG)+(1-x)**2/((1-a)*RHOF)

def darcy_factor(Re, relative_roughness):
    if Re <= 0 or relative_roughness < 0:
        raise ValueError("Positive Reynolds number and nonnegative relative roughness required")
    if Re < 2300: return 64/Re
    if Re < 4000: raise ValueError("Transitional flow: select a justified friction model")
    return (-1.8*math.log10((relative_roughness/3.7)**1.11+6.9/Re))**-2

def salt_pipe(mdot, D, L, K, rho, mu, eps, eta, dz=0):
    if min(mdot, rho, mu, eta) <= 0 or eta>1 or min(L,K,eps)<0:
        raise ValueError("Invalid pipe or pump inputs")
    A=area(D)
    U=mdot/(rho*A)
    Re=rho*U*D/mu
    f=darcy_factor(Re,eps/D)
    major=f*L/D*rho*U**2/2
    minor=K*rho*U**2/2
    static=rho*g*dz
    dp=major+minor+static
    return dict(U=U, Re=Re, f_D=f, major_Pa=major, minor_Pa=minor,
                static_Pa=static, total_Pa=dp, shaft_W=max(0,dp)*mdot/(rho*eta))

def rankine(duty, eta_pump, eta_turbine):
    if duty<=0 or not 0<eta_pump<=1 or not 0<eta_turbine<=1:
        raise ValueError("Invalid Rankine inputs")
    wp=(P_H-P_L)/(RHOFL*eta_pump)
    h1=HFL
    h2=h1+wp
    h3=HG
    xs=(SG-SFL)/(SGL-SFL)
    if not 0<=xs<=1: raise ValueError("Isentropic outlet outside saturation dome")
    h4s=HFL+xs*(HGL-HFL)
    wt=eta_turbine*(h3-h4s)
    h4=h3-wt
    x4=(h4-HFL)/(HGL-HFL)
    if not 0<=x4<=1: raise ValueError("Actual outlet outside saturation dome")
    qin=h3-h2
    m=duty/qin
    return dict(h1=h1,h2=h2,h3=h3,h4=h4,h4s=h4s,x4s=xs,x4=x4,
                mdot=m, q_in=qin, q_out=h4-h1, w_p=wp,w_t=wt,
                turbine_W=m*wt, feed_pump_W=m*wp,
                condenser_W=m*(h4-h1),net_cycle_W=m*(wt-wp),
                eta_cycle=(wt-wp)/qin)

def trapz(func, a, b, n=4000):
    if n<1: raise ValueError("At least one interval")
    dx=(b-a)/n
    return dx*(.5*(func(a)+func(b))+sum(func(a+i*dx) for i in range(1,n)))

def boiling_dp(G, D, L, theta, f, xout, slip=1):
    """HEM friction + slip sensitivity in momentum/weight only.
    Not a full separated-flow friction closure. Constant saturation properties.
    """
    if min(G,D)<=0 or min(L,f)<0 or not 0<=xout<=1 or slip<=0:
        raise ValueError("Invalid boiling segment")
    dv=VG-VF
    avg_v=VF+.5*xout*dv
    fr=f*G**2/(2*D)*L*avg_v
    acc=G**2*(momentum_volume(xout,slip)-VF)
    if xout==0: avg_rho=RHOF
    elif slip==1:
        avg_rho=math.log1p(xout*dv/VF)/(xout*dv)
    else:
        avg_rho=trapz(lambda x: holdup_density(x,slip),0,xout)/xout
    grav=avg_rho*g*L*math.sin(theta)
    return dict(fr_Pa=fr,acc_Pa=acc,grav_Pa=grav,total_Pa=fr+acc+grav,
                mean_rho=avg_rho)

def lm_local(G,D,x,mu_f=1.3e-4,mu_g=1.6e-5):
    """Only demonstration at turbulent/turbulent phase reference regimes."""
    if min(G,D,mu_f,mu_g)<=0 or not 0<x<1:
        raise ValueError("Require an interior quality and positive inputs")
    ref_f=(1-x)*G*D/mu_f
    ref_g=x*G*D/mu_g
    if min(ref_f,ref_g)<4000:
        raise ValueError("This example only implements the TT C=20 closure")
    ff=darcy_factor(ref_f,0)
    fg=darcy_factor(ref_g,0)
    Ff=ff*((1-x)*G)**2/(2*D*RHOF)
    Fg=fg*(x*G)**2/(2*D*RHOG)
    X=math.sqrt(Ff/Fg)
    C=20
    phif2=1+C/X+1/X**2
    return dict(Re_f=ref_f,Re_g=ref_g,F_f=Ff,F_g=Fg,X=X,phi_f2=phif2,
                F_TP=Ff+C*math.sqrt(Ff*Fg)+Fg)

def solve(p=Inputs()):
    if min(p.duty,p.hours,p.cp_salt,p.tubes,p.tube_L,p.rho_preheat)<=0 or p.hot_C<=p.cold_C:
        raise ValueError("Positive duty, storage and geometry; hot > cold")
    if p.cold_C<=T_H:
        raise ValueError("Simplified positive temperature margin requires cold salt > boiling temperature")
    salt_dh=p.cp_salt*(p.hot_C-p.cold_C)
    ms=p.duty/salt_dh
    storage_J=p.duty*p.hours*3600
    inventory=storage_J/salt_dh
    cold_rho=2263.72-.64*(p.cold_C+273.15)
    hot_rho=2263.72-.64*(p.hot_C+273.15)
    if min(cold_rho,hot_rho)<=0: raise ValueError("Salt density expression out of domain")
    salt=salt_pipe(ms,p.salt_D,p.salt_L,p.salt_K,p.rho_salt,p.mu_salt,p.salt_roughness,p.salt_pump_eta)
    cycle=rankine(p.duty,p.pump_eta,p.turbine_eta)
    m=cycle["mdot"]/p.tubes
    G=m/area(p.tube_D)
    qline=p.duty/(p.tubes*p.tube_L)
    Lpre=m*(HF-cycle["h2"])/qline
    Lboil=p.tube_L-Lpre
    if not 0<Lpre<p.tube_L: raise ValueError("Expected preheating then saturated boiling")
    theta=math.radians(p.angle_deg)
    prefr=p.f_preheat*G**2*Lpre/(2*p.tube_D*p.rho_preheat)
    preacc=G**2*(1/RHOF-1/RHOFL) # pumped liquid approximated by condenser-liquid density
    pregrav=p.rho_preheat*g*Lpre*math.sin(theta)
    pre=dict(fr_Pa=prefr,acc_Pa=preacc,grav_Pa=pregrav,total_Pa=prefr+preacc+pregrav)
    hem=boiling_dp(G,p.tube_D,Lboil,theta,p.f_tp,1.,1.)
    slip2=boiling_dp(G,p.tube_D,Lboil,theta,p.f_tp,1.,2.)
    try: lm=lm_local(G,p.tube_D,.5)
    except ValueError as e: lm={"skip":str(e)}
    return dict(inputs=asdict(p),salt_mdot=ms,salt_inventory_kg=inventory,storage_J=storage_J,
                cold_salt_m3=inventory/cold_rho,hot_salt_m3=inventory/hot_rho,
                salt_pipe=salt,rankine=cycle,tube_mdot=m,mass_flux=G,qline_W_m=qline,
                qwall_W_m2=qline/(math.pi*p.tube_D),Lpre_m=Lpre,Lboil_m=Lboil,
                preheat=pre,boiling_HEM=hem,boiling_slip2=slip2,
                total_HEM_Pa=pre["total_Pa"]+hem["total_Pa"],
                total_slip2_Pa=pre["total_Pa"]+slip2["total_Pa"],LM_at_x_half=lm)

if __name__=="__main__":
    print(json.dumps(solve(),indent=2))

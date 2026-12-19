from math import log as ln
import matplotlib.pyplot as plt
from matplotlib.sankey import Sankey
import numpy as np
import plotly.graph_objects as go


def eff_comb(mf, cp, dT_comb, mf_f, LHV_f):
    eff = (mf * cp * dT_comb) / (mf_f * LHV_f)
    return eff

def eff_thdy(P_gg, mf, cp, dT_comb):
    eff = P_gg / (mf * cp * dT_comb)
    return eff

def eff_jetgen(P_gg, mf, cp, dT_comb):
    eff = P_gg / (mf * cp * dT_comb)
    return eff

def T_21_comp(eff_isen, p_1, p_2, k):
    ratio = 1 + (1/eff_isen) * ( (p_2/p_1)**((k-1) / k) - 1)
    return ratio

def T_21_turb(eff_isen, p_1, p_2, k):
    ratio = 1 - eff_isen * (1 - (p_2/p_1)**((k-1) / k))
    return ratio

def mf_f(mf_3, cp_g, T_4, T_3, eff_comb, LHV):
    mf = (mf_3 * cp_g * (T_4 - T_3)) / (eff_comb * LHV)
    return mf

def T_tot_frac(k, M):
    Tt = (1 + ((k - 1)/2) * M**2)
    return Tt

def p_tot_frac(k, M):
    pt = (1 + ((k - 1)/2) * M**2)**(k/(k-1))
    return pt

def work(mf, cp, T2, T1):
    # Always calculates highest T - lowest  
    # no matter the input order of T
    
    min_T = min(T1, T2)
    max_T = max(T1, T2)
    
    W = mf * cp * (max_T - min_T)
    return W

def dt_from_work(work, mf, cp):
    dt = work / (mf * cp)
    return dt

def p_21_turb(T2, T1, eff_isen, k):
    T_ratio = T2 / T1
    p21 = (1 - ( (1-T_ratio) / eff_isen ))**(k/(k-1))
    return p21

def p_12_crit(eff_nozzle, k):
    p = ( 1 - (1/eff_nozzle)* ((k - 1)/(k + 1)))**(-k/(k-1))
    return p

def ds(T2, T1, p2, p1, cp, R):
    ds = cp * ln(T2/T1) - R * ln(p2/p1)
    return ds

def entropy(T, p, cp, R):
    #11km reference
    T_amb = 216 # K
    p_amb = 0.22631 * 10**5 # Pa 
    s = []
    for i in range(len(T)):
            s.append(ds(T[i],T_amb,p,p_amb,cp,R))

        
    return s

def sankey_choked(stages):
    eff = dict()
    
    #Combustion efficiency
    eff['comb_main'] = stages.eng.eff_comb_main
    
    if stages.wet:
        eff['comb_aft'] = stages.eng.eff_comb_aft
        eff['comb_total'] = (stages.mf_fuel_main * eff['comb_main'] + stages.mf_fuel_aft * eff['comb_aft']) / (stages.mf_fuel_main + stages.mf_fuel_aft)
    else:
        eff['comb_total'] = eff['comb_main']
    
    #Also calculate as a check
    eff['comb_main_calc'] = (stages.s_3.mf * stages.atmos.cp_gas * (stages.s_4.T - stages.s_3.T)) / (stages.mf_fuel_main * stages.eng.LHV)
    
    if stages.wet:
        eff['comb_aft_calc'] = (stages.s_6.mf * stages.atmos.cp_gas * (stages.s_63.T - stages.s_6.T)) / (stages.mf_fuel_aft * stages.eng.LHV)
        eff['comb_total_calc'] = (stages.mf_fuel_main * eff['comb_main_calc'] + stages.mf_fuel_aft * eff['comb_aft_calc']) / (stages.mf_fuel_main + stages.mf_fuel_aft)
    else:
        eff['comb_total_calc'] = eff['comb_main_calc']
    
    #Gas generator work    
    T8_isen = stages.s_7.T * (stages.atmos.p_amb / stages.s_7.p)**((stages.k_mix - 1)/stages.k_mix)
    
    W_gg = stages.s_7.mf * stages.s_7.cp * (stages.s_7.T - T8_isen)
    
    print("W_gg: ", W_gg)
    
    eff['thdy'] = W_gg / (stages.s_31.mf * stages.atmos.cp_gas * (stages.s_4.T - stages.s_31.T) + stages.s_6.mf * stages.atmos.cp_gas * (stages.s_63.T - stages.s_6.T))
    
    vj_eff = stages.v_8 + (stages.A_8*(stages.s_8_0.p-stages.atmos.p_amb)) / stages.s_8.mf
    
    eff['jetgen'] = (0.5 * stages.s_8.mf * ((vj_eff)**2 - stages.v_inf**2)) / W_gg
    
    eff['prop'] = 2 / (1 + (vj_eff/stages.v_inf))
    
    eff['thrm'] = eff['comb_total'] * eff['thdy'] * eff['jetgen']

    eff['total'] = eff['thrm'] * eff['prop']
    
    return eff

def plot_sankey(plot_name, stages, eff):
    ##Without intermeds
    #Input-------------------------------
    chem_pwr = 1.0
    #Chemical power----------------------
    heat = chem_pwr * eff['comb_total']
    #out: comb main and aft
    comb_total = chem_pwr - heat
    comb_main_out = (comb_total / (stages.mf_fuel_main + stages.mf_fuel_aft)) * stages.mf_fuel_main
    comb_aft_out =  (comb_total / (stages.mf_fuel_main + stages.mf_fuel_aft)) * stages.mf_fuel_aft


    #Heat--------------------------------
    gas_pwr = heat * eff['thdy']
    #out: heat thdy
    thdy_out = heat - gas_pwr

    #Gas power---------------------------
    prop_jet_pwr = gas_pwr * eff['jetgen']
    #out: heat jetgen
    jetgen_out = gas_pwr - prop_jet_pwr

    #Prop jet power----------------------
    thrust = prop_jet_pwr * eff['prop']
    #out: kinetic energy
    prop_out = prop_jet_pwr - thrust

    #Thrust power------------------------

    effs = [chem_pwr, -1 * comb_main_out, -1 * comb_aft_out, -1 * thdy_out, -1 * jetgen_out, -1 * prop_out, -1 * thrust]
    effs2 = [chem_pwr, heat, comb_total, gas_pwr, thdy_out, prop_jet_pwr, jetgen_out, thrust, prop_out, thrust]
    effs3 = [chem_pwr, heat, gas_pwr, prop_jet_pwr, thrust]

    fs = 20

    # Sankey
    comb_label = (f"Combustion loss {100*comb_total:.2f} %\n"
                  f"- Main {100*comb_main_out:.2f} %\n"
                  f"- Afterburner {100*comb_aft_out:.2f} %")
    flows = [chem_pwr, -comb_total, -thdy_out, -jetgen_out, -prop_out, -thrust]
    labels = ["", comb_label,
              f"Thermodynamic heat\n{100*thdy_out:.2f} %",
              f"Jet generation heat\n{100*jetgen_out:.2f} %",
              f"Kinetic energy\n{100*prop_out:.2f} %", ""]

    fig, ax = plt.subplots(figsize=(17, 9))

    d = Sankey(ax=ax, flows=[100*f for f in flows], labels=labels,
               orientations=[0, 1, 1, 1, 1, 0],
               scale=1/100, format=lambda v: "",
               shoulder=0, head_angle=120, rotation=-90, gap=0.7,
               pathlengths=[0.6, 0.6, 0.6, 0.8, 0.8, 0.6],
               facecolor='#d9a0a0', edgecolor='none').finish()[0]

    tip_x = [t[0] for t in d.tips]
    tip_y = [t[1] for t in d.tips]
    cx = tip_x[0]                              # centre of input
    box_l, box_r = cx - 1.7, cx + 0.7          # box edges
    label_x = max(max(tip_x[1:5]), box_r) + 0.15

    # Loss labels in one aligned column
    for i, text in enumerate(d.texts):
        if i in (0, 5):                        # already shown in boxes
            text.set_visible(False)
        else:
            text.set_text(labels[i])
            text.set_position((label_x, tip_y[i]))
            text.set(ha='left', va='center', fontsize=fs)

    # Stage boxes, placed between the loss arrows
    box_y = [tip_y[1] + 0.3,
             (tip_y[1] + tip_y[2]) / 2 + 0.1,
             (tip_y[2] + tip_y[3]) / 2 + 0.1,
             (tip_y[3] + tip_y[4]) / 2 + 0.1,
             tip_y[5] + 0.4]
    names = ["Chemical power", "Heat", "Gas power",
             "Propulsive jet power", "Thrust power"]
    values = [chem_pwr, heat, gas_pwr, prop_jet_pwr, thrust]

    h = 0.24                                   # box height
    for name, val, y in zip(names, values, box_y):
        ax.add_patch(plt.Rectangle((box_l, y - h/2), box_r - box_l, h,
                                   fc='white', ec='black', zorder=4))
        ax.text(box_l + 0.08, y, name, va='center', ha='left',
                fontsize=fs, zorder=5)
        ax.text(box_r - 0.08, y, f"{100*val:.2f} %", va='center', ha='right',
                fontsize=fs, zorder=5)

    # Explicit limits so nothing is clipped
    ax.set_xlim(box_l - 0.1, label_x + 1.3)
    ax.set_ylim(min(tip_y[5], box_y[-1] - h) - 0.15,
                max(tip_y[0], box_y[0] + h) + 0.2)
    ax.set_aspect('equal', adjustable='box')
    ax.axis('off')

    fig.tight_layout()
    fig.savefig(plot_name, dpi=600, bbox_inches='tight', pad_inches=0.1)
    #plt.show()
    plt.close()
    
    return effs2, effs3

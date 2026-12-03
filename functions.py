from math import log as ln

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

def sankey_choked(stages):
    eff = dict()
    
    #Combustion efficiency
    eff['eff_comb_main'] = stages.eng.eff_comb_main
    
    if stages.wet:
        eff['eff_comb_aft'] = stages.eng.eff_comb_aft
        eff['eff_comb_total'] = (stages.mf_fuel_main * eff['eff_comb_main'] + stages.mf_fuel_aft * eff['eff_comb_aft']) / (stages.mf_fuel_main + stages.mf_fuel_aft)
    else:
        eff['eff_comb_total'] = eff['eff_comb_main']
    
    #Gas generator work    
    T8_isen = stages.s_7.T * (stages.atmos.p_amb / stages.s_7.p)**((stages.k_mix - 1)/stages.k_mix)
    
    W_gg = stages.s_7.mf * stages.s_7.cp * (stages.s_7.T - T8_isen)
    
    print("W_gg: ", W_gg)
    
    #Still wrong....
    eff['eff_thdy'] = W_gg / (stages.s_31.mf * stages.s_4.cp * (stages.s_4.T - stages.s_31.T) + stages.s_6.mf * stages.s_63.cp * (stages.s_63.T - stages.s_6.T))
    
    vj_eff = stages.v_8 + (stages.A_8*(stages.s_8_0.p-stages.atmos.p_amb)) / stages.s_8.mf
    
    eff['eff_jetgen'] = (0.5 * stages.s_8.mf * ((vj_eff)**2 - stages.v_inf**2)) / W_gg
    
    eff['eff_prop'] = 2 / (1 + (vj_eff/stages.v_inf))
    
    eff['eff_thrm'] = eff['eff_comb_main'] * eff['eff_thdy'] * eff['eff_jetgen']

    eff['eff_total'] = eff['eff_thrm'] * eff['eff_prop']
    
    return eff
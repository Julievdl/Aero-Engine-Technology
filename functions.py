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


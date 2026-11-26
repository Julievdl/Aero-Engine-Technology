def eff_comb(mf, cp, dT_comb, mf_f, LHV_f):
    eff = (mf * cp * dT_comb) / (mf_f * LHV_f)
    return eff

def eff_thdy(P_gg, mf, cp, dT_comb):
    eff = P_gg / (mf * cp * dT_comb)
    return eff

def eff_jetgen(P_gg, mf, cp, dT_comb):
    eff = P_gg / (mf * cp * dT_comb)
    return eff

def T_21(eff_isen, p_1, p_2, k):
    ratio = 1 + (1/eff_isen) * ( (p_2/p_1)**((k-1) / k) - 1)
    return ratio

def mf_f(mf_3, cp, T_4, T_3, eff_comb, LHV):
    mf = (mf_3 * cp * (T_4 - T_3)) / (eff_comb * LHV)
    return mf

def work(mf, cp, T2, T1):
    # Always calculates highest T - lowest  
    # no matter the input order of T
    
    min_T = min(T1, T2)
    max_T = max(T1, T2)
    
    W = mf * cp * (max_T - min_T)
    return W

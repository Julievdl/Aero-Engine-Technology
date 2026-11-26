class Atmos:
    #Contains atmosphere/gas constants
    
    cp_air = 1000 # J/kg K
    cp_gas = 1150 # J/kg K
    
    k_air = 1.4
    k_gas = 1.33
    
    LHV = 43 # Fuel Caloric Value MJ
    
    h = 11000 # m
    T_amb = 216 # K
    p_amb = 0.22631 * 10**5 # Pa

class Engine:
    #Contains engine constants
    
    M_cruise = 0.9
    M_max = 2.0
    
    L = 4.851 # m
    D = 1.181 # m
    W_dry = 1696 # kg
    
    BPR = 0.36
    mf_corr = 110 # kg/s
    mf_bp = (BPR * mf_corr) / (1 + BPR)
    mf_core = mf_corr - mf_bp
    
    OPR = 32 # Overall Pressure Ratio
    TIT = 1700 # K
    T_aft = 2200 # K afterburner temp (wet mode)
    
    P_LPC = 3.0 # Low Pressure Compressor Pressure Ratio
    P_inlet_subs = 0.98 # P02/P00 for subsonic conditions
    P_inlet_supers = 1.0 - 0.075 * (M_max) # P02/P00 supersonic
    P_comb = 0.95 # Combustion chamber pressure ratio
    P_aft_dry = 0.98 # Dry mode afterburner pressure ratio
    P_aft_wet = 0.94 # Wet mode afterburner pressure ratio
    
    eff_compr = 0.85 # Compressor isentropic efficiency
    eff_turb = 0.87 # Turbine isentropic efficiency
    eff_mech = 0.99 # Mechnical efficiency
    eff_comb_main = 0.99 # Main Combustion efficiency
    eff_comb_aft = 0.97 # Afterburner combustion efficiency
    eff_nozzle_dry = 0.98 # Dry mode nozzle efficiency
    eff_nozzle_wet = 0.96 # Wet mode nozzle efficiency
    
Eng = Engine
print(Eng.mf_bp)
print(Eng.mf_core)
print(Eng.mf_corr)
print(Eng.mf_bp / Eng.mf_core)
    
class Stage():
    #Contains a single stages data
    def __init__(self, M, p, T, mf):
        self.M = M
        self.p = p
        self.T = T
        self.mf = mf
    
    
class Stages:
    #Contains the data of all the stages combined
    s_2 = Stage(1,1,1,1)
    s_21 = Stage(1,1,1,1)
    s_25 = Stage(1,1,1,1)
    
    s_13 = Stage(1,1,1,1)
    s_3 = Stage(1,1,1,1)
    s_31 = Stage(1,1,1,1)
    
    s_4 = Stage(1,1,1,1)
    s_41 = Stage(1,1,1,1)
    s_44 = Stage(1,1,1,1)
    s_45 = Stage(1,1,1,1)
    
    s_5 = Stage(1,1,1,1)
    
    s_16 = Stage(1,1,1,1)
    s_6 = Stage(1,1,1,1)
    
    s_163 = Stage(1,1,1,1)
    s_63 = Stage(1,1,1,1)
    s_64 = Stage(1,1,1,1)
    s_65 = Stage(1,1,1,1)
    
    s_7 = Stage(1,1,1,1)
    s_75 = Stage(1,1,1,1)
    
    s_8 = Stage(1,1,1,1)
    
    
    
    
    


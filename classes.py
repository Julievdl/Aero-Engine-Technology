class Atmos:
    #Contains atmosphere/gas constants
    
    cp_air = 1000 # J/kg K
    cp_gas = 1150 # J/kg K
    
    k_air = 1.4
    k_gas = 1.33
    
    h = 11000 # m
    T_amb = 216 # K
    p_amb = 0.22631 * 10**5 # Pa
    
    R = 287 # J/kg K

class Engine:
    #Contains engine constants
    
    M_cruise = 0.9
    M_max = 2.0
    
    L = 4.851 # m
    D = 1.181 # m
    W_dry = 1696 # kg
    
    LHV = 43000000 # Fuel Caloric Value J/kg
    
    BPR = 0.36
    mf_corr = 110 # kg/s
    mf_bp = (BPR * mf_corr) / (1 + BPR)
    mf_core = mf_corr - mf_bp
    
    OPR = 32 # Overall Pressure Ratio
    TIT = 1700 # K Turbine Inlet Temperature
    T_aft = 2200 # K afterburner temp (wet mode)
    
    P_LPC = 3.0 # Low Pressure Compressor Pressure Ratio
    P_inlet_subs = 0.98 # P02/P00 for subsonic conditions
    P_inlet_supers = 1.0 - 0.075 * (M_max - 1)**(1.35) # P02/P00 supersonic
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
    def __init__(self, M):
        self.s_0 = Stage(M,1,1,1)
        
        self.s_2 = Stage(M,1,1,1)
        self.s_21 = Stage(M,1,1,1)
        self.s_25 = Stage(M,1,1,1)
        
        self.s_13 = Stage(M,1,1,1)
        self.s_3 = Stage(M,1,1,1)
        self.s_31 = Stage(M,1,1,1)
        
        self.s_4 = Stage(M,1,1,1)
        self.s_41 = Stage(M,1,1,1)
        self.s_44 = Stage(M,1,1,1)
        self.s_45 = Stage(M,1,1,1)
        
        self.s_5 = Stage(M,1,1,1)
        
        self.s_16 = Stage(M,1,1,1)
        self.s_6 = Stage(M,1,1,1)
        
        self.s_163 = Stage(M,1,1,1)
        self.s_63 = Stage(M,1,1,1)
        self.s_64 = Stage(M,1,1,1)
        self.s_65 = Stage(M,1,1,1)
        
        self.s_7 = Stage(M,1,1,1)
        self.s_75 = Stage(M,1,1,1)
        
        self.s_8 = Stage(M,1,1,1)
        self.s_8_0 = Stage(M,1,1,1)
    
    choked = False
    thrust = 0
    
    
    
    


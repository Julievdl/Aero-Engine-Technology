from functions import *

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
    def __init__(self, M, p, T, mf, cp=1150):
        self.M = M
        self.p = p
        self.T = T
        self.mf = mf
        self.cp = cp
    
    
class Stages:
    #Contains the data of all the stages combined
    def __init__(self, M, atmos, eng):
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
        self.atmos = atmos
        self.eng = eng
    
    wet = False
    
    mf_fuel_main = 0
    mf_fuel_aft = 0
       
    choked = False
    thrust = 0
    v_8 = 0
    v_inf = 0
    A_8 = 0
    F_v = 0 #velocity component thrust
    F_p = 0 #pressure component thrust
    
    k_mix = 0
    cp_mix = 0
    
    stage_names = ["s_0", "s_2", "s_21", "s_25", "s_13", "s_3", "s_31",
                    "s_4", "s_41", "s_44", "s_45", "s_5", "s_16", "s_6",
                    "s_163", "s_63", "s_64", "s_65", "s_7", "s_75", "s_8", "s_8_0"]
    
    stage_names_core = ["s_0", "s_2", "s_21", "s_25", "s_3", "s_31",
                    "s_4", "s_41", "s_44", "s_45", "s_5", "s_6",
                    "s_63", "s_64", "s_65", "s_7", "s_75", "s_8", "s_8_0"]
    
    stage_names_dry_brief = ["s_0, s_2", "", "s_21, s_25, s_13, s_16, s_163", "", "", "s_3, s_31",
                    "s_4, s_41", "", "", "s_44, s_45", "", "",
                    "s_5, s_6, s_63", "s_64, s_65, s_7,\n s_75, s_8", "", "", "", "", "s_8_0"]
    
    stage_names_core_brief = ["s_0, s_2", "", "s_21, s_25, s_13, s_16, s_163", "", "", "s_3, s_31",
                    "s_4, s_41", "", "", "s_44, s_45", "s_5, s_6", "",
                    "s_63", "s_64, s_65, s_7,\n s_75, s_8", "", "", "", "", "s_8_0"]
    
    def stage_list(self):
        stages_core = [self.s_0, self.s_2, self.s_21, self.s_25, self.s_3, self.s_31, 
                       self.s_4, self.s_41, self.s_44, self.s_45, self.s_5, self.s_6, 
                       self.s_63, self.s_64, self.s_65, self.s_7, self.s_75, self.s_8, self.s_8_0]
        stages_bp = [self.s_21, self.s_13, self.s_16, self.s_163, 
                     self.s_64]
        
        return stages_core, stages_bp
    
    
    def T_s_points(self):
        stages_core, stages_bp = self.stage_list()
        
        T_core = []
        s_core = []
        p_core = []
        mf_core = []
        
        s_0 = 0
        T_0 = self.atmos.T_amb
        p_0 = self.atmos.p_amb
        
        cp = self.atmos.cp_air
        
        for stage in stages_core:
            T_core.append(stage.T)
            p_core.append(stage.p)
            mf_core.append(stage.mf)
            
            s_1 = s_0 + ds(stage.T, T_0, stage.p, p_0, stage.cp, self.atmos.R)
            s_core.append(s_1)
            
            T_0 = stage.T
            p_0 = stage.p
            s_0 = s_1
            
        T_bp = []
        s_bp = []
        p_bp = []
        mf_bp = []
        
        s_0 = 0
        T_0 = self.atmos.T_amb
        p_0 = self.atmos.p_amb
        
        for stage in stages_bp:
            T_bp.append(stage.T)
            p_bp.append(stage.p)
            mf_bp.append(stage.mf)
            
            s_1 = s_0 + ds(stage.T, T_0, stage.p, p_0, stage.cp, self.atmos.R)
            s_bp.append(s_1)
            
            T_0 = stage.T
            p_0 = stage.p
            s_0 = s_1
        
        return T_core, s_core, p_core, mf_core, T_bp, s_bp, p_bp, mf_bp, self.stage_names

    
    
    
    


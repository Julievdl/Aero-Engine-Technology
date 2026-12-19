from functions import *
from classes import *
from math import sqrt
import matplotlib.pyplot as plt
from matplotlib.sankey import Sankey
import numpy as np
import plotly.graph_objects as go

eng = Engine()
atmos = Atmos()
subs_dry = Stages(eng.M_cruise, atmos, eng)
subs_wet = Stages(eng.M_cruise, atmos, eng)
supers = Stages(eng.M_max, atmos, eng)

subs_wet.wet = True
supers.wet = True

##############################################################################
 #####  #    #  ####    #####
#       #    #  #   #  #
 ####   #    #  #####   ####
     #  #    #  #    #      #
#####    ####   #####  #####
##############################################################################

#Subsonic conditions (0.9 Mach) dry + wet ------------------------------------
print("\n###############\n SUBSONIC CONDITIONS [M=0.9] STAGE 0 - 6\n###############\n")
v_inf_subs = sqrt(atmos.k_air * atmos.R * atmos.T_amb) * eng.M_cruise
subs_dry.v_inf = v_inf_subs
subs_wet.v_inf = v_inf_subs

#Stage 0
Tt0 = T_tot_frac(atmos.k_air, eng.M_cruise) * atmos.T_amb
pt0 = p_tot_frac(atmos.k_air, eng.M_cruise) * atmos.p_amb
mf0 = eng.mf_corr
print("T_tot: ", Tt0)
print("p_tot: ", pt0)
subs_dry.s_0 = Stage(eng.M_cruise, pt0, Tt0, mf0, atmos.cp_air)
subs_wet.s_0 = subs_dry.s_0

#Stage 2 (before fan)
pt2 = pt0 * eng.P_inlet_subs
Tt2 = Tt0 #temperature stays constant across inlet (no work done)
mf2 = mf0
print("Tt2: ", Tt2)
print("pt2: ", pt2)
print("mf2: ", mf2)
subs_dry.s_2 = Stage(eng.M_cruise, pt2, Tt2, mf2, atmos.cp_air)
subs_wet.s_2 = subs_dry.s_2

#Stage 21 after fan
pt21 = pt2 * eng.P_LPC
Tt21 = Tt2 * T_21_comp(eng.eff_compr, pt2, pt21, atmos.k_air)
mf21 = mf2
print("pt21: ", pt21)
print("Tt21: ", Tt21)
print("mf21: ", mf21)
subs_dry.s_21 = Stage(eng.M_cruise, pt21, Tt21, mf21, atmos.cp_air)
subs_wet.s_21 = subs_dry.s_21

W_fan = work(mf21, atmos.cp_air, Tt21, Tt2)

#Stage 25 into core
pt25 = pt21
Tt25 = Tt21
mf25 = eng.mf_core
print("pt25: ", pt25)
print("Tt25: ", Tt25)
print("mf25: ", mf25)
subs_dry.s_25 = Stage(eng.M_cruise, pt25, Tt25, mf25, atmos.cp_air)
subs_wet.s_25 = subs_dry.s_25

#Stage 13 in bypass
pt13 = pt21
Tt13 = Tt21
mf13 = eng.mf_bp
print("pt13: ", pt13)
print("Tt13: ", Tt13)
print("mf13: ", mf13)
subs_dry.s_13 = Stage(eng.M_cruise, pt13, Tt13, mf13, atmos.cp_air)
subs_wet.s_13 = subs_dry.s_13

#Stage 3 after HPC
pt3 = pt2 * eng.OPR
Tt3 = Tt25 * T_21_comp(eng.eff_compr, pt25, pt3, atmos.k_air)
mf3 = mf25
print("pt3: ", pt3)
print("Tt3: ", Tt3)
print("mf3: ", mf3)

subs_dry.s_3 = Stage(eng.M_cruise, pt3, Tt3, mf3, atmos.cp_air)
subs_wet.s_3 = subs_dry.s_3

W_HPC = work(mf3, atmos.cp_air, Tt25, Tt3)
print("W HPC: ", W_HPC)

#Stage 31, no leaks therefore same as stage 3
pt31 = pt3
Tt31 = Tt3
mf31 = mf3
print("pt31: ", pt31)
print("Tt31: ", Tt31)
print("mf31: ", mf31)
subs_dry.s_31 = Stage(eng.M_cruise, pt31, Tt31, mf31, atmos.cp_air)
subs_wet.s_31 = subs_dry.s_31

#Stage 4 after combustion chamber
pt4 = pt31 * eng.P_comb
Tt4 = eng.TIT
mf_fuel = mf_f(eng.mf_core, atmos.cp_gas, Tt4, Tt31, eng.eff_comb_main, eng.LHV)
mf4 = mf_fuel + mf31
print("pt4: ", pt4)
print("Tt4: ", Tt4)
print("mf4: ", mf4)
subs_dry.s_4 = Stage(eng.M_cruise, pt4, Tt4, mf4, atmos.cp_gas)
subs_dry.mf_fuel_main = mf_fuel
subs_wet.s_4 = subs_dry.s_4
subs_wet.mf_fuel_main = mf_fuel

# Stage 41 (no leaks)
pt41 = pt4
Tt41 = Tt4
mf41 = mf4
subs_dry.s_41 = Stage(eng.M_cruise, pt41, Tt41, mf41, atmos.cp_gas)
subs_wet.s_41 = subs_dry.s_41
print("pt41: ", pt41)
print("Tt41: ", Tt41)
print("mf41: ", mf41)

#Stage 44 after HPT, supply energy to HPC
W_req_HPT = W_HPC / eng.eff_mech
mf44 = mf41
Tt44 = Tt41 - dt_from_work(W_req_HPT, mf41, atmos.cp_gas)
pt44 = pt41 * p_21_turb(Tt44, Tt41, eng.eff_turb, atmos.k_gas)
print("pt44: ", pt44)
print("Tt44: ", Tt44)
print("mf44: ", mf44)
subs_dry.s_44 = Stage(eng.M_cruise, pt44, Tt44, mf44, atmos.cp_gas)
subs_wet.s_44 = subs_dry.s_44

# Stage 45 (no leaks)
mf45 = mf44
Tt45 = Tt44 
pt45 = pt44 
subs_dry.s_45 = Stage(eng.M_cruise, pt45, Tt45, mf45, atmos.cp_gas)
subs_wet.s_45 = subs_dry.s_45
print("pt45: ", pt45)
print("Tt45: ", Tt45)
print("mf45: ", mf45)

#Stage 5 after LPT
W_req_LPT = W_fan / eng.eff_mech
mf5 = mf45
Tt5 = Tt45 - dt_from_work(W_req_LPT, mf5, atmos.cp_gas)
pt5 = pt45 * p_21_turb(Tt5, Tt45, eng.eff_turb, atmos.k_gas)
print("pt5: ", pt5)
print("Tt5: ", Tt5)
print("mf5: ", mf5)
subs_dry.s_5 = Stage(eng.M_cruise, pt5, Tt5, mf5, atmos.cp_gas)
subs_wet.s_5 = subs_dry.s_5

# Stage 6 (no leaks)
mf6 = mf5
Tt6 = Tt5
pt6 = pt5
subs_dry.s_6 = Stage(eng.M_cruise, pt6, Tt6, mf6, atmos.cp_gas)
subs_wet.s_6 = subs_dry.s_6
print("pt6: ", pt6)
print("Tt6: ", Tt6)
print("mf6: ", mf6)

# Stage 16 (no leaks since stage 13)
mf16 = mf13
Tt16 = Tt13
pt16 = pt13
subs_dry.s_16 = Stage(eng.M_cruise, pt16, Tt16, mf16, atmos.cp_air)
subs_wet.s_16 = subs_dry.s_16
print("pt16: ", pt16)
print("Tt16: ", Tt16)
print("mf16: ", mf16)

##############################################################################
#####   ####    #     #
#    #  #   #    #   #
#     # ###        #
#    #  #   #      #
#####   #    #     #
##############################################################################

##################################################################################
#-----subsonic part 2. dry version--------------------------------------------------------
print("\n###############\n SUBSONIC CONDITIONS [M=0.9] DRY STAGE 63 - 8\n###############\n")

# Stage 163 unmixed bypass flow equal to 16
mf163 = mf16
Tt163 = Tt16
pt163 = pt16
print("pt163: ", pt163)
print("Tt163: ", Tt163)
print("mf163: ", mf163)
subs_dry.s_163 = Stage(eng.M_cruise, pt163, Tt163, mf163, atmos.cp_air)

# Stage 63 after turned off afterburner
mf63 = mf6
pt63 = pt6 * eng.P_aft_dry
Tt63 = Tt6 #adiabatic 
print("pt63: ", pt63)
print("Tt63: ", Tt63)
print("mf63: ", mf63)
subs_dry.s_63 = Stage(eng.M_cruise, pt63, Tt63, mf63, atmos.cp_gas)

# Stage 64 assumed to be the completed mixing place
mf64 = mf63 + mf163
pt64 = (mf63 * pt63 + mf163 * pt163) / mf64

#Assumption: cp of mixture is weighted average of cp of each stream
cp_mix = (mf63 * atmos.cp_gas + mf163 * atmos.cp_air) / mf64
k_mix = cp_mix / (cp_mix - atmos.R) # Specific heat ratio
Tt64 = (mf63 * atmos.cp_gas * Tt63 + mf163 * atmos.cp_air * Tt163) / (mf64 * cp_mix)
print("pt64: ", pt64)
print("Tt64: ", Tt64)
print("mf64: ", mf64)
print("cp_mix: ", cp_mix)
print("k_mix: ", k_mix)
subs_dry.s_64 = Stage(eng.M_cruise, pt64, Tt64, mf64, cp_mix)
subs_dry.k_mix = k_mix
subs_dry.cp_mix = cp_mix

# Stage 65 equal to 64 but fully fully complete mixing
mf65 = mf64
pt65 = pt64
Tt65 = Tt64
subs_dry.s_65 = Stage(eng.M_cruise, pt65, Tt65, mf65, cp_mix)
print("pt65: ", pt65)
print("Tt65: ", Tt65)
print("mf65: ", mf65)

# Stage 7 equal to 65 before nozzle
mf7 = mf65
pt7 = pt65
Tt7 = Tt65
subs_dry.s_7 = Stage(eng.M_cruise, pt7, Tt7, mf7, cp_mix)
print("pt7: ", pt7)
print("Tt7: ", Tt7)
print("mf7: ", mf7)

# Stage 75 smallest part of nozzle
mf75 = mf7
Tt75 = Tt7
pt75 = pt7 #ideal isentropic nozzle
subs_dry.s_75 = Stage(eng.M_cruise, pt75, Tt75, mf75, cp_mix)
print("pt75: ", pt75)
print("Tt75: ", Tt75)
print("mf75: ", mf75)

# Nozzle analysis
p_crit = p_12_crit(eng.eff_nozzle_dry, k_mix)
p7a = pt7 / atmos.p_amb
print("\np7a: ", p7a)
print("\np_crit: ", p_crit)

# Stage 8 nozzle exit
mf8 = mf75
pt8 = pt75
Tt8 = Tt75
if p7a <= p_crit:
    # Not choked, expansion to ambient pressure
    print("\nNot choked")
    subs_dry.choked = False
    p8 = atmos.p_amb 
    T8 = Tt8 * (1 + eng.eff_nozzle_dry * ( (p8/pt8)**((k_mix-1)/k_mix) - 1))
    
    v8 = sqrt(2 * cp_mix * eng.eff_nozzle_dry * Tt8 * (1 - (pt8/atmos.p_amb)**(-(k_mix - 1)/k_mix)) )
    F8 = mf8 * (v8 - v_inf_subs)
    subs_dry.thrust = F8
    subs_dry.v_8 = v8
    subs_dry.F_v = F8
    
elif p7a > p_crit:
    # Choked, expansion to critical pressure
    print("\nChoked")
    subs_dry.choked = True
    p8 = pt8 / p_crit
    T8 = Tt8 * (2/(k_mix + 1))
    
    v8 = sqrt(k_mix * atmos.R * T8)
    rho8 = p8 / (atmos.R * T8)
    A8 = mf8 / (rho8 * v8)
    F8 = mf8 * (v8 - v_inf_subs) + A8 * (p8 - atmos.p_amb)
    subs_dry.thrust = F8
    subs_dry.v_8 = v8
    subs_dry.A_8 = A8
    subs_dry.F_v = mf8 * (v8 - v_inf_subs)
    subs_dry.F_p = A8 * (p8 - atmos.p_amb)

print("p8: ", p8)
print("T8: ", T8)
print("v8: ", v8)
print("vinf: ", subs_dry.v_inf)
print("F8: ", F8)
print("A8: ", subs_dry.A_8)
print("F_v: ", subs_dry.F_v)
print("F_p: ", subs_dry.F_p)
print("m fuel main: ", subs_dry.mf_fuel_main)
print("m fuel aft: ", subs_dry.mf_fuel_aft)

subs_dry.s_8 = Stage(eng.M_cruise, pt8, Tt8, mf8, cp_mix)
subs_dry.s_8_0 = Stage(eng.M_cruise, p8, T8, mf8, cp_mix)

print(subs_dry)


##############################################################################
#         #  #####  #######
 #       #   #         #
  #  #  #    #####     #
  # # # #    #         #
   #   #     #####     #
##############################################################################

##################################################################################
#-----subsonic part 2. wet version--------------------------------------------------------
print("\n###############\n SUBSONIC CONDITIONS [M=0.9] WET STAGE 63 - 8\n###############\n")

# Stage 163 unmixed bypass flow equal to 16
mf163 = mf16
Tt163 = Tt16
pt163 = pt16
print("pt163: ", pt163)
print("Tt163: ", Tt163)
print("mf163: ", mf163)
subs_wet.s_163 = Stage(eng.M_cruise, pt163, Tt163, mf163, atmos.cp_air)

# Stage 63 after afterburner
Tt63 = eng.T_aft
mf_fuel_aft = mf_f(mf6, atmos.cp_gas, Tt63, Tt6, eng.eff_comb_aft, eng.LHV)
mf63 = mf6 + mf_fuel_aft
pt63 = pt6 * eng.P_aft_wet

print("pt63: ", pt63)
print("Tt63: ", Tt63)
print("mf63: ", mf63)
subs_wet.s_63 = Stage(eng.M_cruise, pt63, Tt63, mf63, atmos.cp_gas)
subs_wet.mf_fuel_aft = mf_fuel_aft

# Stage 64 assumed to be the completed mixing place
mf64 = mf63 + mf163
pt64 = (mf63 * pt63 + mf163 * pt163) / mf64
#Assumption: cp of mixture is weighted average of cp of each stream
cp_mix = (mf63 * atmos.cp_gas + mf163 * atmos.cp_air) / mf64
k_mix = cp_mix / (cp_mix - atmos.R) # Specific heat ratio
Tt64 = (mf63 * atmos.cp_gas * Tt63 + mf163 * atmos.cp_air * Tt163) / (mf64 * cp_mix)
print("pt64: ", pt64)
print("Tt64: ", Tt64)
print("mf64: ", mf64)
print("cp_mix: ", cp_mix)
print("k_mix: ", k_mix)
subs_wet.s_64 = Stage(eng.M_cruise, pt64, Tt64, mf64, cp_mix)
subs_wet.k_mix = k_mix
subs_wet.cp_mix = cp_mix

# Stage 65 equal to 64 but fully fully complete mixing
mf65 = mf64
pt65 = pt64
Tt65 = Tt64
subs_wet.s_65 = Stage(eng.M_cruise, pt65, Tt65, mf65, cp_mix)
print("pt65: ", pt65)
print("Tt65: ", Tt65)
print("mf65: ", mf65)

# Stage 7 equal to 65 before nozzle
mf7 = mf65
pt7 = pt65
Tt7 = Tt65
subs_wet.s_7 = Stage(eng.M_cruise, pt7, Tt7, mf7, cp_mix)
print("pt7: ", pt7)
print("Tt7: ", Tt7)
print("mf7: ", mf7)

# Stage 75 smallest part of nozzle
mf75 = mf7
Tt75 = Tt7
pt75 = pt7 #ideal isentropic nozzle
subs_wet.s_75 = Stage(eng.M_cruise, pt75, Tt75, mf75, cp_mix)
print("pt75: ", pt75)
print("Tt75: ", Tt75)
print("mf75: ", mf75)

# Nozzle analysis
p_crit = p_12_crit(eng.eff_nozzle_wet, k_mix)
p7a = pt7 / atmos.p_amb
print("\np7a: ", p7a)
print("\np_crit: ", p_crit)

# Stage 8 nozzle exit
mf8 = mf75
pt8 = pt75
Tt8 = Tt75
if p7a <= p_crit:
    # Not choked, expansion to ambient pressure
    print("\nNot choked")
    subs_wet.choked = False
    p8 = atmos.p_amb 
    T8 = Tt8 * (1 + eng.eff_nozzle_wet * ( (p8/pt8)**((k_mix-1)/k_mix) - 1))
    
    v8 = sqrt(2 * cp_mix * eng.eff_nozzle_wet * Tt8 * (1 - (pt8/atmos.p_amb)**(-(k_mix - 1)/k_mix)) )
    F8 = mf8 * (v8 - v_inf_subs)
    subs_wet.thrust = F8
    subs_wet.v_8 = v8
    
elif p7a > p_crit:
    # Choked, expansion to critical pressure
    print("\nChoked")
    subs_wet.choked = True
    p8 = pt8 / p_crit
    T8 = Tt8 * (2/(k_mix + 1))
    
    v8 = sqrt(k_mix * atmos.R * T8)
    rho8 = p8 / (atmos.R * T8)
    A8 = mf8 / (rho8 * v8)
    F8 = mf8 * (v8 - v_inf_subs) + A8 * (p8 - atmos.p_amb)
    subs_wet.thrust = F8
    subs_wet.v_8 = v8
    subs_wet.A_8 = A8
    subs_wet.F_v = mf8 * (v8 - v_inf_subs)
    subs_wet.F_p = A8 * (p8 - atmos.p_amb)

print("p8: ", p8)
print("T8: ", T8)
print("v8: ", v8)
print("vinf: ", subs_wet.v_inf)
print("A8: ", subs_wet.A_8)
print("F8: ", F8)
print("F_v: ", subs_wet.F_v)
print("F_p: ", subs_wet.F_p)
print("m fuel main: ", subs_wet.mf_fuel_main)
print("m fuel aft: ", subs_wet.mf_fuel_aft)

subs_wet.s_8 = Stage(eng.M_cruise, pt8, Tt8, mf8, cp_mix)
subs_wet.s_8_0 = Stage(eng.M_cruise, p8, T8, mf8, cp_mix)

print(subs_wet)




##############################################################################
 #####  #    #  ####    #####
#       #    #  #   #  #
 ####   #    #  ####    ####
     #  #    #  #           #
#####    ####   #      #####
##############################################################################

##########################################################################
#supersonic conditions (2.0 Mach) wet ------------------------------------
print("\n###############\n SUPERSONIC CONDITIONS [M=2.0]\n###############\n")
v_inf_supers = sqrt(atmos.k_air * atmos.R * atmos.T_amb) * eng.M_max
supers.v_inf = v_inf_supers

#Stage 0
Tt0 = T_tot_frac(atmos.k_air, eng.M_max) * atmos.T_amb
pt0 = p_tot_frac(atmos.k_air, eng.M_max) * atmos.p_amb
mf0 = eng.mf_corr
print("T_tot: ", Tt0)
print("p_tot: ", pt0)
print("mf0: ", mf0)
supers.s_0 = Stage(eng.M_max, pt0, Tt0, mf0, atmos.cp_air)

#Stage 2 (before inlet)
pt2 = pt0 * eng.P_inlet_supers
Tt2 = Tt0 #temperature stays constant across inlet (no work done)
mf2 = mf0
print("Tt2: ", Tt2)
print("pt2: ", pt2)
print("mf2: ", mf2)
supers.s_2 = Stage(eng.M_max, pt2, Tt2, mf2, atmos.cp_air)

#Stage 21 after fan
pt21 = pt2 * eng.P_LPC
Tt21 = Tt2 * T_21_comp(eng.eff_compr, pt2, pt21, atmos.k_air)
mf21 = mf2
print("pt21: ", pt21)
print("Tt21: ", Tt21)
print("mf21: ", mf21)
supers.s_21 = Stage(eng.M_max, pt21, Tt21, mf21, atmos.cp_air)

W_fan = work(mf21, atmos.cp_air, Tt21, Tt2)

#Stage 25 into core
pt25 = pt21
Tt25 = Tt21
mf25 = eng.mf_core
print("pt25: ", pt25)
print("Tt25: ", Tt25)
print("mf25: ", mf25)
supers.s_25 = Stage(eng.M_max, pt25, Tt25, mf25, atmos.cp_air)

#Stage 13 in bypass
pt13 = pt21
Tt13 = Tt21
mf13 = eng.mf_bp
print("pt13: ", pt13)
print("Tt13: ", Tt13)
print("mf13: ", mf13)
supers.s_13 = Stage(eng.M_max, pt13, Tt13, mf13, atmos.cp_air)

#Stage 3 after HPC
pt3 = pt2 * eng.OPR
Tt3 = Tt25 * T_21_comp(eng.eff_compr, pt25, pt3, atmos.k_air)
mf3 = mf25
print("pt3: ", pt3)
print("Tt3: ", Tt3)
print("mf3: ", mf3)

supers.s_3 = Stage(eng.M_max, pt3, Tt3, mf3, atmos.cp_air)

W_HPC = work(mf3, atmos.cp_air, Tt25, Tt3)
print("W HPC: ", W_HPC)

#Stage 31, no leaks therefore same as stage 3
pt31 = pt3
Tt31 = Tt3
mf31 = mf3
print("pt31: ", pt31)
print("Tt31: ", Tt31)
print("mf31: ", mf31)
supers.s_31 = Stage(eng.M_max, pt31, Tt31, mf31, atmos.cp_air)

#Stage 4 after combustion chamber
pt4 = pt31 * eng.P_comb
Tt4 = eng.TIT
mf_fuel = mf_f(eng.mf_core, atmos.cp_gas, Tt4, Tt31, eng.eff_comb_main, eng.LHV)
mf4 = mf_fuel + mf31
print("pt4: ", pt4)
print("Tt4: ", Tt4)
print("mf4: ", mf4)
supers.s_4 = Stage(eng.M_max, pt4, Tt4, mf4, atmos.cp_gas)
supers.mf_fuel_main = mf_fuel

# Stage 41 (no leaks)
pt41 = pt4
Tt41 = Tt4
mf41 = mf4
supers.s_41 = Stage(eng.M_max, pt41, Tt41, mf41, atmos.cp_gas)
print("pt41: ", pt41)
print("Tt41: ", Tt41)
print("mf41: ", mf41)

#Stage 44 after HPT, supply energy to HPC
W_req_HPT = W_HPC / eng.eff_mech
mf44 = mf41
Tt44 = Tt41 - dt_from_work(W_req_HPT, mf41, atmos.cp_gas)
pt44 = pt41 * p_21_turb(Tt44, Tt41, eng.eff_turb, atmos.k_gas)
print("pt44: ", pt44)
print("Tt44: ", Tt44)
print("mf44: ", mf44)
supers.s_44 = Stage(eng.M_max, pt44, Tt44, mf44, atmos.cp_gas)

# Stage 45 (no leaks)
mf45 = mf44
Tt45 = Tt44 
pt45 = pt44 
supers.s_45 = Stage(eng.M_max, pt45, Tt45, mf45, atmos.cp_gas)
print("pt45: ", pt45)
print("Tt45: ", Tt45)
print("mf45: ", mf45)

#Stage 5 after LPT
W_req_LPT = W_fan / eng.eff_mech
mf5 = mf45
Tt5 = Tt45 - dt_from_work(W_req_LPT, mf5, atmos.cp_gas)
pt5 = pt45 * p_21_turb(Tt5, Tt45, eng.eff_turb, atmos.k_gas)
print("pt5: ", pt5)
print("Tt5: ", Tt5)
print("mf5: ", mf5)
supers.s_5 = Stage(eng.M_max, pt5, Tt5, mf5, atmos.cp_gas)

# Stage 6 (no leaks)
mf6 = mf5
Tt6 = Tt5
pt6 = pt5
supers.s_6 = Stage(eng.M_max, pt6, Tt6, mf6, atmos.cp_gas)
print("pt6: ", pt6)
print("Tt6: ", Tt6)
print("mf6: ", mf6)

# Stage 16 (no leaks since stage 13)
mf16 = mf13
Tt16 = Tt13
pt16 = pt13
supers.s_16 = Stage(eng.M_max, pt16, Tt16, mf16, atmos.cp_air)
print("pt16: ", pt16)
print("Tt16: ", Tt16)
print("mf16: ", mf16)

# Stage 163 unmixed bypass flow equal to 16
mf163 = mf16
Tt163 = Tt16
pt163 = pt16
print("pt163: ", pt163)
print("Tt163: ", Tt163)
print("mf163: ", mf163)
supers.s_163 = Stage(eng.M_max, pt163, Tt163, mf163, atmos.cp_air)

# Stage 63 after afterburner
Tt63 = eng.T_aft
mf_fuel_aft = mf_f(mf6, atmos.cp_gas, Tt63, Tt6, eng.eff_comb_aft, eng.LHV)
mf63 = mf6 + mf_fuel_aft
pt63 = pt6 * eng.P_aft_wet

print("pt63: ", pt63)
print("Tt63: ", Tt63)
print("mf63: ", mf63)
supers.s_63 = Stage(eng.M_max, pt63, Tt63, mf63, atmos.cp_gas)
supers.mf_fuel_aft = mf_fuel_aft

# Stage 64 assumed to be the completed mixing place
mf64 = mf63 + mf163
pt64 = (mf63 * pt63 + mf163 * pt163) / mf64
#Assumption: cp of mixture is weighted average of cp of each stream
cp_mix = (mf63 * atmos.cp_gas + mf163 * atmos.cp_air) / mf64
k_mix = cp_mix / (cp_mix - atmos.R) # Specific heat ratio
Tt64 = (mf63 * atmos.cp_gas * Tt63 + mf163 * atmos.cp_air * Tt163) / (mf64 * cp_mix)
print("pt64: ", pt64)
print("Tt64: ", Tt64)
print("mf64: ", mf64)
print("cp_mix: ", cp_mix)
print("k_mix: ", k_mix)
supers.s_64 = Stage(eng.M_max, pt64, Tt64, mf64, cp_mix)
supers.k_mix = k_mix
supers.cp_mix = cp_mix

# Stage 65 equal to 64 but fully fully complete mixing
mf65 = mf64
pt65 = pt64
Tt65 = Tt64
supers.s_65 = Stage(eng.M_max, pt65, Tt65, mf65, cp_mix)
print("pt65: ", pt65)
print("Tt65: ", Tt65)
print("mf65: ", mf65)

# Stage 7 equal to 65 before nozzle
mf7 = mf65
pt7 = pt65
Tt7 = Tt65
supers.s_7 = Stage(eng.M_max, pt7, Tt7, mf7, cp_mix)
print("pt7: ", pt7)
print("Tt7: ", Tt7)
print("mf7: ", mf7)

# Stage 75 smallest part of nozzle
mf75 = mf7
Tt75 = Tt7
pt75 = pt7 #ideal isentropic nozzle
supers.s_75 = Stage(eng.M_max, pt75, Tt75, mf75, cp_mix)
print("pt75: ", pt75)
print("Tt75: ", Tt75)
print("mf75: ", mf75)

# Nozzle analysis
p_crit = p_12_crit(eng.eff_nozzle_wet, k_mix)
p7a = pt7 / atmos.p_amb
print("\np7a: ", p7a)
print("\np_crit: ", p_crit)

# Stage 8 nozzle exit
mf8 = mf75
pt8 = pt75
Tt8 = Tt75
if p7a <= p_crit:
    # Not choked, expansion to ambient pressure
    print("\nNot choked")
    supers.choked = False
    p8 = atmos.p_amb 
    T8 = Tt8 * (1 + eng.eff_nozzle_wet * ( (p8/pt8)**((k_mix-1)/k_mix) - 1))
    
    v8 = sqrt(2 * cp_mix * eng.eff_nozzle_wet * Tt8 * (1 - (pt8/atmos.p_amb)**(-(k_mix - 1)/k_mix)) )
    F8 = mf8 * (v8 - v_inf_supers)
    supers.thrust = F8
    supers.v_8 = v8
    
elif p7a > p_crit:
    # Choked, expansion to critical pressure
    print("\nChoked")
    supers.choked = True
    p8 = pt8 / p_crit
    T8 = Tt8 * (2/(k_mix + 1))
    
    v8 = sqrt(k_mix * atmos.R * T8)
    rho8 = p8 / (atmos.R * T8)
    A8 = mf8 / (rho8 * v8)
    F8 = mf8 * (v8 - v_inf_supers) + A8 * (p8 - atmos.p_amb)
    supers.thrust = F8
    supers.v_8 = v8
    supers.A_8 = A8
    supers.F_v = mf8 * (v8 - v_inf_supers)
    supers.F_p = A8 * (p8 - atmos.p_amb)

print("p8: ", p8)
print("T8: ", T8)
print("v8: ", v8)
print("vinf: ", supers.v_inf)
print("A8: ", supers.A_8)
print("F8: ", F8)
print("F_v: ", supers.F_v)
print("F_p: ", supers.F_p)
print("m fuel main: ", supers.mf_fuel_main)
print("m fuel aft: ", supers.mf_fuel_aft)

supers.s_8 = Stage(eng.M_max, pt8, Tt8, mf8, cp_mix)
supers.s_8_0 = Stage(eng.M_max, p8, T8, mf8, cp_mix)

print(supers)







##############################################################################
#######          #####
   #            #
   #    ######   ####
   #                 #
   #            #####
##############################################################################

T_subs_dry_core, s_subs_dry_core, p_subs_dry_core, mf_subs_dry_core, T_subs_dry_bp, s_subs_dry_bp, p_subs_dry_bp, mf_subs_dry_bp, names = subs_dry.T_s_points()
T_subs_wet_core, s_subs_wet_core, p_subs_wet_core, mf_subs_wet_core, T_subs_wet_bp, s_subs_wet_bp, p_subs_wet_bp, mf_subs_wet_bp, names = subs_wet.T_s_points()
T_supers_core, s_supers_core, p_supers_core, mf_supers_core, T_supers_bp, s_supers_bp, p_supers_bp, mf_supers_bp, names = supers.T_s_points()

range_y = range(0,2500,250) 

#Subsonic dry
fig, ax = plt.subplots()
ax.plot(s_subs_dry_core, T_subs_dry_core, marker='o', label="Subsonic Dry Core")
ax.plot([s_subs_dry_bp[2],s_subs_dry_core[-6]], [T_subs_dry_bp[2],T_subs_dry_core[-6]], linestyle='--', label="Subsonic Dry Bypass")
ax.set_xlim([0,2150])
ax.set_ylim([0,2300])

y_coord = T_subs_dry_core
y_coord[-6] = y_coord[-6] - 80
y_coord[-1] = y_coord[-1] - 30
for i in range(len(s_subs_dry_core)):
    ax.annotate(subs_dry.stage_names_dry_brief[i], (s_subs_dry_core[i]+60, y_coord[i]))
ax.legend()
ax.set_xlabel("s [J/K] (s=0 reference)")
ax.set_ylabel("T [K]")
ax.set_yticks(range_y)
ax.grid()
fig.tight_layout()
fig.savefig("Ts_subs_dry", dpi=600, bbox_inches='tight', pad_inches=0.1)

#Subsonic wet
fig, ax = plt.subplots()
ax.plot(s_subs_wet_core, T_subs_wet_core, marker='o', label="Subsonic Wet Core")
ax.plot([s_subs_wet_bp[2],s_subs_wet_core[-6]], [T_subs_wet_bp[2],T_subs_wet_core[-6]], linestyle='--', label="Subsonic Wet Bypass")
ax.set_xlim([0,2150])
ax.set_ylim([0,2300])

y_coord = T_subs_wet_core
y_coord[-6] = y_coord[-6] - 100
y_coord[9] = y_coord[9] - 30
x_coord = s_subs_wet_core
x_coord[9] = x_coord[9] - 60 - 350
for i in range(len(s_subs_wet_core)):
    ax.annotate(subs_wet.stage_names_core_brief[i], (x_coord[i]+60, y_coord[i]))
ax.legend()
ax.set_xlabel("s [J/K] (s=0 reference)")
ax.set_ylabel("T [K]")
ax.set_yticks(range_y)
ax.grid()
fig.tight_layout()
fig.savefig("Ts_subs_wet", dpi=600, bbox_inches='tight', pad_inches=0.1)

#Supersonic
fig, ax = plt.subplots()
ax.plot(s_supers_core, T_supers_core, marker='o', label="Supersonic Core")
ax.plot([s_supers_bp[2],s_supers_core[-6]], [T_supers_bp[2],T_supers_core[-6]], linestyle='--', label="Supersonic Bypass")
ax.set_xlim([0,2150])
ax.set_ylim([0,2300])

y_coord = T_supers_core
y_coord[-6] = y_coord[-6] - 100
y_coord[9] = y_coord[9] - 60
x_coord = s_supers_core
x_coord[9] = x_coord[9] - 60 - 350
for i in range(len(s_supers_core)):
    ax.annotate(supers.stage_names_core_brief[i], (x_coord[i]+60, y_coord[i]))
ax.legend()
ax.set_xlabel("s [J/K] (s=0 reference)")
ax.set_ylabel("T [K]")
ax.set_yticks(range_y)
ax.grid()
fig.tight_layout()
fig.savefig("Ts_supers", dpi=600, bbox_inches='tight', pad_inches=0.1)

###################################################################
#Plots of pressure, temp and mass flow comparisons across modes
colors = ['tab:blue','tab:orange','tab:green']
ticks = range(len(subs_dry.stage_names_core))
fig,ax = plt.subplots(figsize=(12,4))
ax.plot(ticks, T_subs_dry_core, label="Subsonic Dry Core",color=colors[0])
ax.plot([ticks[2],ticks[-6]], [T_subs_dry_core[2],T_subs_dry_core[-6]], alpha=0.6, linestyle="--",label="Subsonic Dry Bypass",color=colors[0]) #bypass
ax.plot(ticks, T_subs_wet_core, label="Subsonic Wet Core",color=colors[1])
ax.plot([ticks[2],ticks[-6]], [T_subs_wet_core[2],T_subs_wet_core[-6]], alpha=0.6, linestyle="--",label="Subsonic Wet Bypass",color=colors[1]) #bypass
ax.plot(ticks, T_supers_core, label="Supersonic Core",color=colors[2])
ax.plot([ticks[2],ticks[-6]], [T_supers_core[2],T_supers_core[-6]], alpha=0.6, linestyle="--",label="Supersonic Bypass",color=colors[2]) #bypass
ax.legend()
ax.set_xlabel("Stages")
ax.set_ylabel("Temperature [K]")
ax.grid()
fig.tight_layout()
ax.set_xticks(ticks, subs_dry.stage_names_core)
fig.savefig("T_stage_comp", dpi=600, bbox_inches='tight', pad_inches=0.1)

fig,ax = plt.subplots(figsize=(12,4))
ax.plot(ticks, p_subs_dry_core, label="Subsonic Dry Core",color=colors[0])
ax.plot([ticks[2],ticks[-6]], [p_subs_dry_core[2],p_subs_dry_core[-6]], alpha=0.6, linestyle="--",label="Subsonic Dry Bypass",color=colors[0]) #bypass
ax.plot(ticks, p_subs_wet_core, label="Subsonic Wet Core",color=colors[1])
ax.plot([ticks[2],ticks[-6]], [p_subs_wet_core[2],p_subs_wet_core[-6]], alpha=0.6, linestyle="--",label="Subsonic Wet Bypass",color=colors[1]) #bypass
ax.plot(ticks, p_supers_core, label="Supersonic Core",color=colors[2])
ax.plot([ticks[2],ticks[-6]], [p_supers_core[2],p_supers_core[-6]], alpha=0.6, linestyle="--",label="Supersonic Bypass",color=colors[2]) #bypass
ax.legend()
ax.set_xlabel("Stages")
ax.set_ylabel("Pressure [Pa]")
ax.grid()
fig.tight_layout()
ax.set_xticks(ticks, subs_dry.stage_names_core)
fig.savefig("p_stage_comp", dpi=600, bbox_inches='tight', pad_inches=0.1)

fig,ax = plt.subplots(figsize=(12,4))
ax.plot(ticks, mf_subs_dry_core, label="Subsonic Dry Core",color=colors[0])
ax.plot([ticks[2],ticks[-6]], [mf_subs_dry_core[2],mf_subs_dry_core[-6]], alpha=0.6, linestyle="--",label="Subsonic Dry Bypass",color=colors[0]) #bypass
ax.plot(ticks, mf_subs_wet_core, label="Subsonic Wet Core",color=colors[1])
ax.plot([ticks[2],ticks[-6]], [mf_subs_wet_core[2],mf_subs_wet_core[-6]], alpha=0.6, linestyle="--",label="Subsonic Wet Bypass",color=colors[1]) #bypass
ax.plot(ticks, mf_supers_core, label="Supersonic Core",color=colors[2])
ax.plot([ticks[2],ticks[-6]], [mf_supers_core[2],mf_supers_core[-6]], alpha=0.6, linestyle="--",label="Supersonic Bypass",color=colors[2]) #bypass
ax.legend()
ax.set_xlabel("Stages")
ax.set_ylabel("Mass flow [kg/s]")
ax.grid()
fig.tight_layout()
ax.set_xticks(ticks, subs_dry.stage_names_core)
fig.savefig("mf_stage_comp", dpi=600, bbox_inches='tight', pad_inches=0.1)

######################################################
#Efficiencies
######################################################

eff_subs_dry = sankey_choked(subs_dry)
print("Subsonic dry efficiency: ", eff_subs_dry)
eff_subs_wet = sankey_choked(subs_wet)
print("Subsonic wet efficiency: ", eff_subs_wet)
eff_supers = sankey_choked(supers)
print("Supersonic efficiency: ", eff_supers)


_, subs_dry_sank = plot_sankey("sub_dry", subs_dry, eff_subs_dry)
_, subs_wet_sank = plot_sankey("sub_wet", subs_wet, eff_subs_wet)
_, supers_sank = plot_sankey("supers", supers, eff_supers)

#Plot the efficiencies at the different stages per case
fig, ax = plt.subplots(figsize=(10, 6))

names = ["Chemical power", "Heat", "Gas power",
             "Propulsive\njet power", "Thrust power"]
ticks = range(len(names))

subs_dry_sank = np.array(subs_dry_sank) * 100
subs_wet_sank = np.array(subs_wet_sank) * 100
supers_sank = np.array(supers_sank) * 100

ax.plot(ticks, subs_dry_sank, label="Subsonic Dry")
ax.plot(ticks, subs_wet_sank, label="Subsonic Wet")
ax.plot(ticks, supers_sank, label="Supersonic")
ax.set_xticks(ticks, names)
ax.grid()
ax.legend()
ax.set_ylabel("Efficiency [%]")
fig.tight_layout()
fig.savefig("eff_comparison", dpi=600, bbox_inches='tight', pad_inches=0.1)
plt.show()

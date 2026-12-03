from functions import *
from classes import *
from math import sqrt

eng = Engine()
atmos = Atmos()
subs_dry = Stages(eng.M_cruise)
subs_wet = Stages(eng.M_cruise)
supers = Stages(eng.M_max)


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

#Stage 0
Tt0 = T_tot_frac(atmos.k_air, eng.M_cruise) * atmos.T_amb
pt0 = p_tot_frac(atmos.k_air, eng.M_cruise) * atmos.p_amb
mf0 = eng.mf_corr
print("T_tot: ", Tt0)
print("p_tot: ", pt0)
subs_dry.s_0 = Stage(eng.M_cruise, pt0, Tt0, mf0)
subs_wet.s_0 = subs_dry.s_0

#Stage 2 (before inlet)
pt2 = pt0 * eng.P_inlet_subs
Tt2 = Tt0 #temperature stays constant across inlet (no work done)
mf2 = mf0
print("Tt2: ", Tt2)
print("pt2: ", pt2)
subs_dry.s_2 = Stage(eng.M_cruise, pt2, Tt2, mf2)
subs_wet.s_2 = subs_dry.s_2

#Stage 21 after fan
pt21 = pt2 * eng.P_LPC
Tt21 = Tt2 * T_21_comp(eng.eff_compr, pt2, pt21, atmos.k_air)
mf21 = mf2
print("pt21: ", pt21)
print("Tt21: ", Tt21)
subs_dry.s_21 = Stage(eng.M_cruise, pt21, Tt21, mf21)
subs_wet.s_21 = subs_dry.s_21

W_fan = work(mf21, atmos.cp_air, Tt21, Tt2)

#Stage 25 into core
pt25 = pt21
Tt25 = Tt21
mf25 = eng.mf_core
print("pt25: ", pt25)
print("Tt25: ", Tt25)
subs_dry.s_25 = Stage(eng.M_cruise, pt25, Tt25, mf25)
subs_wet.s_25 = subs_dry.s_25

#Stage 13 in bypass
pt13 = pt21
Tt13 = Tt21
mf13 = eng.mf_bp
print("pt13: ", pt13)
print("Tt13: ", Tt13)
print("mf13: ", mf13)
subs_dry.s_13 = Stage(eng.M_cruise, pt13, Tt13, mf13)
subs_wet.s_13 = subs_dry.s_13

#Stage 3 after HPC
pt3 = pt2 * eng.OPR
Tt3 = Tt25 * T_21_comp(eng.eff_compr, pt25, pt3, atmos.k_air)
mf3 = mf25
print("pt3: ", pt3)
print("Tt3: ", Tt3)

subs_dry.s_3 = Stage(eng.M_cruise, pt3, Tt3, mf3)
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
subs_dry.s_31 = Stage(eng.M_cruise, pt31, Tt31, mf31)
subs_wet.s_31 = subs_dry.s_31

#Stage 4 after combustion chamber
pt4 = pt31 * eng.P_comb
Tt4 = eng.TIT
mf_fuel = mf_f(eng.mf_core, atmos.cp_gas, Tt4, Tt31, eng.eff_comb_main, eng.LHV)
mf4 = mf_fuel + mf31
print("pt4: ", pt4)
print("Tt4: ", Tt4)
print("mf4: ", mf4)
subs_dry.s_4 = Stage(eng.M_cruise, pt4, Tt4, mf4)
subs_wet.s_4 = subs_dry.s_4

# Stage 41 (no leaks)
pt41 = pt4
Tt41 = Tt4
mf41 = mf4
subs_dry.s_41 = Stage(eng.M_cruise, pt41, Tt41, mf41)
subs_wet.s_41 = subs_dry.s_41

#Stage 44 after HPT, supply energy to HPC
W_req_HPT = W_HPC / eng.eff_mech
mf44 = mf41
Tt44 = Tt41 - dt_from_work(W_req_HPT, mf41, atmos.cp_gas)
pt44 = pt41 * p_21_turb(Tt44, Tt41, eng.eff_turb, atmos.k_gas)
print("pt44: ", pt44)
print("Tt44: ", Tt44)
subs_dry.s_44 = Stage(eng.M_cruise, pt44, Tt44, mf44)
subs_wet.s_44 = subs_dry.s_44

# Stage 45 (no leaks)
mf45 = mf44
Tt45 = Tt44 
pt45 = pt44 
subs_dry.s_45 = Stage(eng.M_cruise, pt45, Tt45, mf45)
subs_wet.s_45 = subs_dry.s_45

#Stage 5 after LPT
W_req_LPT = W_fan / eng.eff_mech
mf5 = mf45
Tt5 = Tt45 - dt_from_work(W_req_LPT, mf5, atmos.cp_gas)
pt5 = pt45 * p_21_turb(Tt5, Tt45, eng.eff_turb, atmos.k_gas)
print("pt5: ", pt5)
print("Tt5: ", Tt5)
subs_dry.s_5 = Stage(eng.M_cruise, pt5, Tt5, mf5)
subs_wet.s_5 = subs_dry.s_5

# Stage 6 (no leaks)
mf6 = mf5
Tt6 = Tt5
pt6 = pt5
subs_dry.s_6 = Stage(eng.M_cruise, pt6, Tt6, mf6)
subs_wet.s_6 = subs_dry.s_6

# Stage 16 (no leaks since stage 13)
mf16 = mf13
Tt16 = Tt13
pt16 = pt13
subs_dry.s_16 = Stage(eng.M_cruise, pt16, Tt16, mf16)
subs_wet.s_16 = subs_dry.s_16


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
subs_dry.s_163 = Stage(eng.M_cruise, pt163, Tt163, mf163)

# Stage 63 after turned off afterburner
mf63 = mf6
pt63 = pt6 * eng.P_aft_dry
Tt63 = Tt6 #adiabatic 
print("pt63: ", pt63)
print("Tt63: ", Tt63)
print("mf63: ", mf63)
subs_dry.s_63 = Stage(eng.M_cruise, pt63, Tt63, mf63)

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
subs_dry.s_64 = Stage(eng.M_cruise, pt64, Tt64, mf64)

# Stage 65 equal to 64 but fully fully complete mixing
mf65 = mf64
pt65 = pt64
Tt65 = Tt64
subs_dry.s_65 = Stage(eng.M_cruise, pt65, Tt65, mf65)

# Stage 7 equal to 65 before nozzle
mf7 = mf65
pt7 = pt65
Tt7 = Tt65
subs_dry.s_7 = Stage(eng.M_cruise, pt7, Tt7, mf7)

# Stage 75 smallest part of nozzle
mf75 = mf7
Tt75 = Tt7
pt75 = pt7 #ideal isentropic nozzle
subs_dry.s_75 = Stage(eng.M_cruise, pt75, Tt75, mf75)

# Nozzle analysis
p_crit = p_12_crit(eng.eff_nozzle_dry, k_mix)
p7a = pt7 / atmos.p_amb
print("p7a: ", p7a)
print("p_crit: ", p_crit)

# Stage 8 nozzle exit
mf8 = mf75
pt8 = pt75
Tt8 = Tt75
if p7a <= p_crit:
    # Not choked, expansion to ambient pressure
    print("Not choked")
    subs_dry.choked = False
    p8 = atmos.p_amb 
    T8 = Tt8 * (1 + eng.eff_nozzle_dry * ( (p8/pt8)**((k_mix-1)/k_mix) - 1))
    
    v8 = sqrt(2 * cp_mix * eng.eff_nozzle_dry * Tt8 * (1 - (pt8/atmos.p_amb)**(-(k_mix - 1)/k_mix)) )
    F8 = mf8 * (v8 - v_inf_subs)
    subs_dry.thrust = F8
    
elif p7a > p_crit:
    # Choked, expansion to critical pressure
    print("Choked")
    subs_dry.choked = True
    p8 = pt8 / p_crit
    T8 = Tt8 * (2/(k_mix + 1))
    
    v8 = sqrt(k_mix * atmos.R * T8)
    rho8 = p8 / (atmos.R * T8)
    A8 = mf8 / (rho8 * v8)
    F8 = mf8 * (v8 - v_inf_subs) + A8 * (p8 - atmos.p_amb)
    subs_dry.thrust = F8

print("p8: ", p8)
print("T8: ", T8)
print("v8: ", v8)
print("F8: ", F8)

subs_dry.s_8 = Stage(eng.M_cruise, pt8, Tt8, mf8)
subs_dry.s_8_0 = Stage(eng.M_cruise, p8, T8, mf8)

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
subs_wet.s_163 = Stage(eng.M_cruise, pt163, Tt163, mf163)

# Stage 63 after afterburner
Tt63 = eng.T_aft
mf_fuel_aft = mf_f(mf6, atmos.cp_gas, Tt63, Tt6, eng.eff_comb_aft, eng.LHV)
mf63 = mf6 + mf_fuel_aft
pt63 = pt6 * eng.P_aft_wet

print("pt63: ", pt63)
print("Tt63: ", Tt63)
print("mf63: ", mf63)
subs_wet.s_63 = Stage(eng.M_cruise, pt63, Tt63, mf63)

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
subs_wet.s_64 = Stage(eng.M_cruise, pt64, Tt64, mf64)

# Stage 65 equal to 64 but fully fully complete mixing
mf65 = mf64
pt65 = pt64
Tt65 = Tt64
subs_wet.s_65 = Stage(eng.M_cruise, pt65, Tt65, mf65)

# Stage 7 equal to 65 before nozzle
mf7 = mf65
pt7 = pt65
Tt7 = Tt65
subs_wet.s_7 = Stage(eng.M_cruise, pt7, Tt7, mf7)

# Stage 75 smallest part of nozzle
mf75 = mf7
Tt75 = Tt7
pt75 = pt7 #ideal isentropic nozzle
subs_wet.s_75 = Stage(eng.M_cruise, pt75, Tt75, mf75)

# Nozzle analysis
p_crit = p_12_crit(eng.eff_nozzle_wet, k_mix)
p7a = pt7 / atmos.p_amb
print("p7a: ", p7a)
print("p_crit: ", p_crit)

# Stage 8 nozzle exit
mf8 = mf75
pt8 = pt75
Tt8 = Tt75
if p7a <= p_crit:
    # Not choked, expansion to ambient pressure
    print("Not choked")
    subs_wet.choked = False
    p8 = atmos.p_amb 
    T8 = Tt8 * (1 + eng.eff_nozzle_wet * ( (p8/pt8)**((k_mix-1)/k_mix) - 1))
    
    v8 = sqrt(2 * cp_mix * eng.eff_nozzle_wet * Tt8 * (1 - (pt8/atmos.p_amb)**(-(k_mix - 1)/k_mix)) )
    F8 = mf8 * (v8 - v_inf_subs)
    subs_wet.thrust = F8
    
elif p7a > p_crit:
    # Choked, expansion to critical pressure
    print("Choked")
    subs_wet.choked = True
    p8 = pt8 / p_crit
    T8 = Tt8 * (2/(k_mix + 1))
    
    v8 = sqrt(k_mix * atmos.R * T8)
    rho8 = p8 / (atmos.R * T8)
    A8 = mf8 / (rho8 * v8)
    F8 = mf8 * (v8 - v_inf_subs) + A8 * (p8 - atmos.p_amb)
    subs_wet.thrust = F8

print("p8: ", p8)
print("T8: ", T8)
print("v8: ", v8)
print("F8: ", F8)

subs_wet.s_8 = Stage(eng.M_cruise, pt8, Tt8, mf8)
subs_wet.s_8_0 = Stage(eng.M_cruise, p8, T8, mf8)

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
v_inf_subs = sqrt(atmos.k_air * atmos.R * atmos.T_amb) * eng.M_max

#Stage 0
Tt0 = T_tot_frac(atmos.k_air, eng.M_max) * atmos.T_amb
pt0 = p_tot_frac(atmos.k_air, eng.M_max) * atmos.p_amb
mf0 = eng.mf_corr
print("T_tot: ", Tt0)
print("p_tot: ", pt0)
supers.s_0 = Stage(eng.M_max, pt0, Tt0, mf0)

#Stage 2 (before inlet)
pt2 = pt0 * eng.P_inlet_supers
Tt2 = Tt0 #temperature stays constant across inlet (no work done)
mf2 = mf0
print("Tt2: ", Tt2)
print("pt2: ", pt2)
supers.s_2 = Stage(eng.M_max, pt2, Tt2, mf2)

#Stage 21 after fan
pt21 = pt2 * eng.P_LPC
Tt21 = Tt2 * T_21_comp(eng.eff_compr, pt2, pt21, atmos.k_air)
mf21 = mf2
print("pt21: ", pt21)
print("Tt21: ", Tt21)
supers.s_21 = Stage(eng.M_max, pt21, Tt21, mf21)

W_fan = work(mf21, atmos.cp_air, Tt21, Tt2)

#Stage 25 into core
pt25 = pt21
Tt25 = Tt21
mf25 = eng.mf_core
print("pt25: ", pt25)
print("Tt25: ", Tt25)
supers.s_25 = Stage(eng.M_max, pt25, Tt25, mf25)

#Stage 13 in bypass
pt13 = pt21
Tt13 = Tt21
mf13 = eng.mf_bp
print("pt13: ", pt13)
print("Tt13: ", Tt13)
print("mf13: ", mf13)
supers.s_13 = Stage(eng.M_max, pt13, Tt13, mf13)

#Stage 3 after HPC
pt3 = pt2 * eng.OPR
Tt3 = Tt25 * T_21_comp(eng.eff_compr, pt25, pt3, atmos.k_air)
mf3 = mf25
print("pt3: ", pt3)
print("Tt3: ", Tt3)

supers.s_3 = Stage(eng.M_max, pt3, Tt3, mf3)

W_HPC = work(mf3, atmos.cp_air, Tt25, Tt3)
print("W HPC: ", W_HPC)

#Stage 31, no leaks therefore same as stage 3
pt31 = pt3
Tt31 = Tt3
mf31 = mf3
print("pt31: ", pt31)
print("Tt31: ", Tt31)
print("mf31: ", mf31)
supers.s_31 = Stage(eng.M_max, pt31, Tt31, mf31)

#Stage 4 after combustion chamber
pt4 = pt31 * eng.P_comb
Tt4 = eng.TIT
mf_fuel = mf_f(eng.mf_core, atmos.cp_gas, Tt4, Tt31, eng.eff_comb_main, eng.LHV)
mf4 = mf_fuel + mf31
print("pt4: ", pt4)
print("Tt4: ", Tt4)
print("mf4: ", mf4)
supers.s_4 = Stage(eng.M_max, pt4, Tt4, mf4)

# Stage 41 (no leaks)
pt41 = pt4
Tt41 = Tt4
mf41 = mf4
supers.s_41 = Stage(eng.M_max, pt41, Tt41, mf41)

#Stage 44 after HPT, supply energy to HPC
W_req_HPT = W_HPC / eng.eff_mech
mf44 = mf41
Tt44 = Tt41 - dt_from_work(W_req_HPT, mf41, atmos.cp_gas)
pt44 = pt41 * p_21_turb(Tt44, Tt41, eng.eff_turb, atmos.k_gas)
print("pt44: ", pt44)
print("Tt44: ", Tt44)
supers.s_44 = Stage(eng.M_max, pt44, Tt44, mf44)

# Stage 45 (no leaks)
mf45 = mf44
Tt45 = Tt44 
pt45 = pt44 
supers.s_45 = Stage(eng.M_max, pt45, Tt45, mf45)

#Stage 5 after LPT
W_req_LPT = W_fan / eng.eff_mech
mf5 = mf45
Tt5 = Tt45 - dt_from_work(W_req_LPT, mf5, atmos.cp_gas)
pt5 = pt45 * p_21_turb(Tt5, Tt45, eng.eff_turb, atmos.k_gas)
print("pt5: ", pt5)
print("Tt5: ", Tt5)
supers.s_5 = Stage(eng.M_max, pt5, Tt5, mf5)

# Stage 6 (no leaks)
mf6 = mf5
Tt6 = Tt5
pt6 = pt5
supers.s_6 = Stage(eng.M_max, pt6, Tt6, mf6)

# Stage 16 (no leaks since stage 13)
mf16 = mf13
Tt16 = Tt13
pt16 = pt13
supers.s_16 = Stage(eng.M_max, pt16, Tt16, mf16)

# Stage 163 unmixed bypass flow equal to 16
mf163 = mf16
Tt163 = Tt16
pt163 = pt16
print("pt163: ", pt163)
print("Tt163: ", Tt163)
print("mf163: ", mf163)
supers.s_163 = Stage(eng.M_max, pt163, Tt163, mf163)

# Stage 63 after afterburner
Tt63 = eng.T_aft
mf_fuel_aft = mf_f(mf6, atmos.cp_gas, Tt63, Tt6, eng.eff_comb_aft, eng.LHV)
mf63 = mf6 + mf_fuel_aft
pt63 = pt6 * eng.P_aft_wet

print("pt63: ", pt63)
print("Tt63: ", Tt63)
print("mf63: ", mf63)
supers.s_63 = Stage(eng.M_max, pt63, Tt63, mf63)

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
supers.s_64 = Stage(eng.M_max, pt64, Tt64, mf64)

# Stage 65 equal to 64 but fully fully complete mixing
mf65 = mf64
pt65 = pt64
Tt65 = Tt64
supers.s_65 = Stage(eng.M_max, pt65, Tt65, mf65)

# Stage 7 equal to 65 before nozzle
mf7 = mf65
pt7 = pt65
Tt7 = Tt65
supers.s_7 = Stage(eng.M_max, pt7, Tt7, mf7)

# Stage 75 smallest part of nozzle
mf75 = mf7
Tt75 = Tt7
pt75 = pt7 #ideal isentropic nozzle
supers.s_75 = Stage(eng.M_max, pt75, Tt75, mf75)

# Nozzle analysis
p_crit = p_12_crit(eng.eff_nozzle_wet, k_mix)
p7a = pt7 / atmos.p_amb
print("p7a: ", p7a)
print("p_crit: ", p_crit)

# Stage 8 nozzle exit
mf8 = mf75
pt8 = pt75
Tt8 = Tt75
if p7a <= p_crit:
    # Not choked, expansion to ambient pressure
    print("Not choked")
    supers.choked = False
    p8 = atmos.p_amb 
    T8 = Tt8 * (1 + eng.eff_nozzle_wet * ( (p8/pt8)**((k_mix-1)/k_mix) - 1))
    
    v8 = sqrt(2 * cp_mix * eng.eff_nozzle_wet * Tt8 * (1 - (pt8/atmos.p_amb)**(-(k_mix - 1)/k_mix)) )
    F8 = mf8 * (v8 - v_inf_subs)
    supers.thrust = F8
    
elif p7a > p_crit:
    # Choked, expansion to critical pressure
    print("Choked")
    supers.choked = True
    p8 = pt8 / p_crit
    T8 = Tt8 * (2/(k_mix + 1))
    
    v8 = sqrt(k_mix * atmos.R * T8)
    rho8 = p8 / (atmos.R * T8)
    A8 = mf8 / (rho8 * v8)
    F8 = mf8 * (v8 - v_inf_subs) + A8 * (p8 - atmos.p_amb)
    supers.thrust = F8

print("p8: ", p8)
print("T8: ", T8)
print("v8: ", v8)
print("F8: ", F8)

supers.s_8 = Stage(eng.M_max, pt8, Tt8, mf8)
supers.s_8_0 = Stage(eng.M_max, p8, T8, mf8)

print(supers)
#!/bin/bash
# usage: make_exp.sh NAME TOTAL_PgC DURATION_yr D13C START_yr RUNLEN RESTARTJOB
set -e
NAME=$1; TOT=$2; DUR=$3; D13=$4; T0=$5; LEN=$6; RST=$7
W=~/cgenie-work
F=$W/cgenie-data/forcings/PETM.$NAME
mkdir -p $F
cp $W/cgenie-data/forcings/pyyyyz.FpCO2_Fp13CO2/configure_forcings_*.dat $F/
T1=$(python3 -c "print($T0+$DUR)")
RATE=$(python3 -c "print($TOT/$DUR)")
cat > $F/biogem_force_flux_atm_pCO2_sig.dat <<E2
-START-OF-DATA-
        0.0  0.0
        $T0  0.0
        $T0  8.3333e+013
        $T1  8.3333e+013
        $T1  0.0
999999999.0  0.0
-END-OF-DATA-
E2
cat > $F/biogem_force_flux_atm_pCO2_13C_sig.dat <<E2
-START-OF-DATA-
        0.0  1.0
999999999.0  1.0
-END-OF-DATA-
E2
U=$W/cgenie-data/user-configs/PETM.EXP.$NAME
grep -v -E "bg_par_forcing_name|bg_par_atm_force_scale" $W/cgenie-data/user-configs/PETM.SPIN > $U
cat >> $U <<E2
bg_par_forcing_name="PETM.$NAME"
bg_par_atm_force_scale_val_3=$RATE
bg_par_atm_force_scale_val_4=$D13
bg_par_infile_slice_name="save_timeslice_petm.dat"
E2
cd $W/cgenie && python3 -W ignore tools/new-job.py -O -b cgenie.eb_go_gs_ac_bg.p0055c.BASES -u PETM.EXP.$NAME -r $RST exp_$NAME $LEN >/dev/null
echo "made exp_$NAME rate=$RATE PgC/yr from $T0 to $T1"

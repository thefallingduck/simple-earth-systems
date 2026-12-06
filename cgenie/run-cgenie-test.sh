#!/bin/bash
# Reproduces the cGENIE (cupcake) build + 100-year 55 Ma test run on Ubuntu 24.04.
# Measured 2026-11-21 in a cloud container: compile ~2 min, 100 yr run 6m40s on one core.
set -e
BASE=${BASE:-$HOME/cgenie-work}
sudo apt-get update -q && sudo apt-get install -y -q gfortran libnetcdff-dev scons git python3
mkdir -p "$BASE/jobs" && cd "$BASE"
[ -d cgenie ] || git clone --depth 1 https://github.com/genie-model/cgenie
[ -d cgenie-data ] || git clone --depth 1 https://github.com/genie-model/cgenie-data
[ -d cgenie-test ] || git clone --depth 1 https://github.com/genie-model/cgenie-test
printf "cgenie_root: $BASE/cgenie\ncgenie_data: $BASE/cgenie-data\ncgenie_test: $BASE/cgenie-test\ncgenie_jobs: $BASE/jobs\ncgenie_version: DEVELOPMENT\n" > ~/.cgenierc
# The shipped example names a forcing folder that is spelled with dots in cgenie-data; fix it in a copy.
sed 's/pyyyyz_RpCO2_Rp13CO2/pyyyyz.RpCO2_Rp13CO2/' cgenie-data/user-configs/EXAMPLE.p0055c.PO4.SPIN \
  > cgenie-data/user-configs/TEST.p0055c.PO4.SPIN
cd cgenie
python3 -W ignore tools/new-job.py -O -b cgenie.eb_go_gs_ac_bg.p0055c.BASES -u TEST.p0055c.PO4.SPIN petm_test ${YEARS:-100}
cd "$BASE/jobs/petm_test" && time ./go run
tail -1 output/biogem/biogem_series_atm_pCO2.res   # year, mol, atm
tail -1 output/biogem/biogem_series_atm_temp.res   # year, deg C

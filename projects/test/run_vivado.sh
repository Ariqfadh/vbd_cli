#!/bin/bash
source /home/ariqfadhh/Kuliah/research/icdesign/code/udahcapek/setenv.sh
cd /home/ariqfadhh/Kuliah/research/icdesign/code/udahcapek/projects/test
vivado -mode batch -source create_project.tcl -tclargs test ./vivado_project > /home/ariqfadhh/Kuliah/research/icdesign/code/udahcapek/projects/test/logs/create_project.log 2>&1

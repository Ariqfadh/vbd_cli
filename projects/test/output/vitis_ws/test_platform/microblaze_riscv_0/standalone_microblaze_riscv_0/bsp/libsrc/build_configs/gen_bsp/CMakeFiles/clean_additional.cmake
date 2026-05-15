# Additional clean files
cmake_minimum_required(VERSION 3.16)

if("${CONFIG}" STREQUAL "" OR "${CONFIG}" STREQUAL "")
  file(REMOVE_RECURSE
  "/home/ariqfadhh/Kuliah/research/icdesign/code/udahcapek/projects/test/output/vitis_ws/test_platform/microblaze_riscv_0/standalone_microblaze_riscv_0/bsp/include/sleep.h"
  "/home/ariqfadhh/Kuliah/research/icdesign/code/udahcapek/projects/test/output/vitis_ws/test_platform/microblaze_riscv_0/standalone_microblaze_riscv_0/bsp/include/xiltimer.h"
  "/home/ariqfadhh/Kuliah/research/icdesign/code/udahcapek/projects/test/output/vitis_ws/test_platform/microblaze_riscv_0/standalone_microblaze_riscv_0/bsp/include/xtimer_config.h"
  "/home/ariqfadhh/Kuliah/research/icdesign/code/udahcapek/projects/test/output/vitis_ws/test_platform/microblaze_riscv_0/standalone_microblaze_riscv_0/bsp/lib/libxiltimer.a"
  )
endif()

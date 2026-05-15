
import vitis
import sys

client = vitis.create_client()

try:
    runner = client.create_runner(platform="/home/ariqfadhh/Kuliah/research/icdesign/code/udahcapek/projects/test/output/vitis_ws/test_platform/export/test_platform/test_platform.xpfm")
    if "/home/ariqfadhh/Kuliah/research/icdesign/code/udahcapek/projects/test/vivado_project/test.runs/impl_1/design_1_wrapper.bit" and "/home/ariqfadhh/Kuliah/research/icdesign/code/udahcapek/projects/test/vivado_project/test.runs/impl_1/design_1_wrapper.bit" != "None":
        runner.program_device(bitstream="/home/ariqfadhh/Kuliah/research/icdesign/code/udahcapek/projects/test/vivado_project/test.runs/impl_1/design_1_wrapper.bit")
    runner.run(elf="/home/ariqfadhh/Kuliah/research/icdesign/code/udahcapek/projects/test/output/vitis_ws/test_app/build/test_app.elf", non_blocking=False)
    print("Application running successfully.")
except Exception as e:
    print(f"ERROR: {e}")
    sys.exit(1)
finally:
    vitis.dispose()


import vitis
import sys

client = vitis.create_client()
client.set_workspace(path="/home/ariqfadhh/Kuliah/research/icdesign/code/udahcapek/projects/test/output/vitis_ws")

try:
    platform = client.create_platform_component(
        name="test_platform",
        hw_design="/home/ariqfadhh/Kuliah/research/icdesign/code/udahcapek/projects/test/output/xsa/test.xsa",
        os="standalone",
        cpu="microblaze_riscv_0",
    )
    platform.build()
    print("Platform build completed successfully.")
except Exception as e:
    print(f"ERROR: {e}")
    sys.exit(1)
finally:
    vitis.dispose()

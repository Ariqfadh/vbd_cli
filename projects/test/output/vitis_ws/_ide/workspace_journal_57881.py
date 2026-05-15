# 2026-04-28T13:55:32.233115921
import vitis

client = vitis.create_client()
client.set_workspace(path="vitis_ws")

platform = client.create_platform_component(name = "test_platform",hw_design = "$COMPONENT_LOCATION/../../xsa/test.xsa",os = "standalone",cpu = "microblaze_riscv_0",domain_name = "standalone_microblaze_riscv_0")

platform = client.get_component(name="test_platform")
status = platform.build()

vitis.dispose()


# 2026-04-21T13:18:05.039905484
import vitis

client = vitis.create_client()
client.set_workspace(path="vitis_ws")

platform = client.create_platform_component(name = "test_platform",hw_design = "$COMPONENT_LOCATION/../../xsa/test.xsa",os = "standalone",cpu = "microblaze_riscv_0",domain_name = "standalone_microblaze_riscv_0")

platform = client.get_component(name="test_platform")
status = platform.build()

vitis.dispose()


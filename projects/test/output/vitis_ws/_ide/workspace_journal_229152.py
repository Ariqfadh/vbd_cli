# 2026-04-21T13:16:24.347551629
import vitis

client = vitis.create_client()
client.set_workspace(path="vitis_ws")

platform = client.create_platform_component(name = "test_platform",hw_design = "$COMPONENT_LOCATION/../../xsa/test.xsa",os = "standalone",cpu = "microblaze_0",domain_name = "standalone_microblaze_0")

vitis.dispose()


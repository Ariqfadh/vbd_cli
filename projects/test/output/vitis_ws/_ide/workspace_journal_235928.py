# 2026-04-21T13:27:19.000951676
import vitis

client = vitis.create_client()
client.set_workspace(path="vitis_ws")

comp = client.create_app_component(name="test_app",platform = "$COMPONENT_LOCATION/../test_platform/export/test_platform/test_platform.xpfm",domain = "standalone_microblaze_0")

vitis.dispose()


# 2026-04-21T13:29:59.457119662
import vitis

client = vitis.create_client()
client.set_workspace(path="vitis_ws")

comp = client.create_app_component(name="test_app",platform = "$COMPONENT_LOCATION/../test_platform/export/test_platform/test_platform.xpfm",domain = "standalone_microblaze_0")

comp = client.get_component(name="test_app")
status = comp.import_files(from_loc="$COMPONENT_LOCATION/../../../firmware", files=["main.c"], dest_dir_in_cmp = "src", is_skip_copy_sources = False)

comp.build()

vitis.dispose()


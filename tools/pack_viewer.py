"""Pack the built GLBs into viewer/models.js (base64), because artifact pages
cannot serve .glb files directly. The viewer decodes them back to the exact
bytes, so the sizes it shows are the real file sizes."""
import base64, json, os, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
names = ["saw_bench", "saw_bench_hd", "pipe_machine", "pipe_machine_hd", "tool_press", "tool_press_hd", "generator", "generator_hd", "generator_mk2_hd", "workshop_hd", "warehouse_hd", "canopy_hd", "wc_hd", "office_hd", "melt_shop_hd", "bus_hd", "trust_hd", "disp_hd", "hosp_hd", "ward_hd", "school_hd", "class_hd", "assembly_hd", "cabin9_hd", "truck", "props", "env", "site", "yard", "facilities", "level2", "level3", "level4", "level5", "level9", "night_hd", "lab_hd", "depot_hd", "crane_hd", "loco_hd", "bridge_hd", "p2north_hd", "p2halls_hd", "p2mach_hd", "abel_hd", "dunmore_hd", "tarn_hd", "p14halls_hd", "p14mach_hd", "bigtom_hd", "ironhill_hd", "p15halls_hd", "p15mach_hd", "p15power_hd", "p15hill_hd", "mallory_hd", "ashcombe_hd", "founder_hd", "p16halls_hd", "p16hangar_hd", "p16mach_hd", "p16hq_hd", "p16town_hd", "worker", "owner", "worker_hd", "owner_hd"]
data = {n: base64.b64encode(open(os.path.join(root, "models", n + ".glb"), "rb").read()).decode() for n in names}
for out in (os.path.join(root, "viewer", "models.js"), os.path.join(root, "game", "models.js")):
    open(out, "w").write("window.IV_MODELS=" + json.dumps(data) + ";\n")
    print(out, round(os.path.getsize(out) / 1024, 1), "KiB")

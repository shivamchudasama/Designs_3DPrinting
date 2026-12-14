"""Add a print pause to a Bambu project, for parts that go in mid-print (magnets, nuts).

    python tools/add_pause.py <project>.3mf <z>

<z> is the top of the first layer to print AFTER the pause, in mm. It must be a layer
top, and it shows as a pause mark on the layer slider in Bambu Studio's preview.
"""
import os, sys, zipfile

ENTRY = "Metadata/custom_gcode_per_layer.xml"
XML = """<?xml version="1.0" encoding="utf-8"?>
<custom_gcodes_per_layer>
<plate>
<plate_info id="1"/>
<layer top_z="{z:g}" type="1" extruder="1" color="" extra="" gcode="M400 U1"/>
<mode value="SingleExtruder"/>
</plate>
</custom_gcodes_per_layer>
"""


def add_pause(path, z):
    tmp = path + ".tmp"
    with zipfile.ZipFile(path) as src, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            if item.filename != ENTRY:
                dst.writestr(item, src.read(item.filename))
        dst.writestr(ENTRY, XML.format(z=z))
    os.replace(tmp, path)
    print(f"{path}: pause before the layer ending at {z:g} mm")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    add_pause(sys.argv[1], float(sys.argv[2]))

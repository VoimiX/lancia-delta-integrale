"""Write the editable scene with portable, packed texture paths."""
from pathlib import Path
import bpy


def save_packed(target):
    source_dir = Path(__file__).resolve().parent
    # The file browser in Blender's default Shading workspace stores a user directory.
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == 'FILE_BROWSER' and space.params:
                    space.params.directory = b' ' * 256
                    space.params.directory = b'//'
    for image in bpy.data.images:
        if image.source != 'FILE' or not image.users:
            continue
        if not image.packed_files:
            raise RuntimeError(f"Unpacked image: {image.name}")
        filename = Path(image.packed_files[0].filepath.replace('\\', '/')).name
        folder = 'maps' if image.name.startswith('Enamel • ') else 'textures'
        texture = source_dir / folder / filename
        if texture.read_bytes() != image.packed_file.data:
            raise RuntimeError(f"Unexpected image content: {image.name} / {filename}")
        relative = f'//../blender/{folder}/{filename}'
        # Replace old path data even in the unused tail of Blender's fixed-size buffers.
        image.filepath_raw = ' ' * 1023
        image.filepath_raw = relative
        for packed in image.packed_files:
            packed.filepath = ' ' * 1023
            packed.filepath = relative
    bpy.context.scene.render.use_stamp_filename = False
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True, relative_remap=False)

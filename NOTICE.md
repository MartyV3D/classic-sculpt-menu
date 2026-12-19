# Classic Sculpt Menu 1.4.6

## Extension

Copyright (C) 2026 MartyV3D. Distributed under the GNU General Public License, version 3 or any later version, without warranty. See LICENSE.txt. The extension's Python source is included. This independent project is not endorsed by the Blender Foundation.

## Seven new brush previews

The seven transparent PNGs under previews/ were drawn as original flat mesh silhouettes and rendered in Blender 5.3.1 for release 1.4.4. They use the color conventions of the classic sculpt tools. The source is included as source/build_previews.py under the extension license. No third-party brush packs, user project files, original brush thumbnails, or textures are bundled.

To rebuild the seven PNGs, the overview and an editable Blender scene, use a separate Blender process with a new output directory. From this folder, run `blender -b --factory-startup --python source/build_previews.py -- <output_directory>`. The extension uses the PNGs at runtime and does not execute the build script.

## Classic toolbar icons

Credit to the Blender Foundation and Blender contributors. The 32 unmodified brush.sculpt.*.dat files under icons/ are from release/datafiles/icons/ in the [official Blender 4.2.0 source archive](https://download.blender.org/source/blender-4.2.0.tar.xz). The SHA-256 digest of that archive is `30515EAFBAC3301BF33AF859945315D209CAC4F8EE1DC0E312B4FBCE50A85BE2`. Each bundled .dat file was compared with its original by SHA-256.

Blender's 4.2 exporter points to the Blender Assets repository for the original toolbar artwork. The [4.2 assets README](https://projects.blender.org/blender/blender-assets/src/branch/blender-v4.2-release/README.md) lists icons and states that the artwork in this repository is dedicated under CC0 1.0. See licenses/CC0-1.0.txt. The [editable toolbar source](https://projects.blender.org/blender/blender-assets/media/branch/blender-v4.2-release/icons/toolbar.blend) inspected for this release has SHA-256 `29f80add50b738a9d81ffd3536d45a64b344a0ae37afb09f7434d00d23b5d570`. Blender's export scripts are in release/datafiles/ in the source archive.

The Blender 4.2.0 distribution carries its own GPL version 2 or later notice. The original notice is preserved in licenses/Blender-4.2.0-copyright.txt alongside licenses/GPL-2.0.txt. The asset dedication is specific to the artwork. Blender software and this extension retain their own licenses. Keep the notices, license texts and source when redistributing this package.


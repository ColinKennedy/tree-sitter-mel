"""Download free MEL / Maya ASCII files into ``external_corpus/`` (git-ignored).

Usage: python scripts/fetch_corpus.py
Works on Windows and Linux. Needs ``git`` on PATH.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "external_corpus"

# owner/repo -> SPDX license (checked on GitHub). Only freely licensed repos.
REPOS = {
    "edvardtoth/MEL-Scripts": "MIT",
    "bohdon/boScripts": "MIT",
    "TrevisanGMW/maya-scripts": "MIT",
    "RaghavVenkat/maya-color-tdskeys": "MIT",
    "maria137-art/MayaAnimScripts": "MIT",
    "schoffi92/maya-scripts": "MIT",
    "awesomeAD1/maya-scripts": "MIT",
    "johannx64/MELtoPy": "MIT",
    "awforsythe/melgui": "MIT",
    "zebraed/ypr-expression-driver": "MIT",
    "amirrezamgh/Building-Constructor": "MIT",
    "amirrezamgh/Stairs-Generator-Maya-Mel": "MIT",
    "boner-cmd/asset-spacer": "Unlicense",
    "koreno/HyperConnector": "BSD-3-Clause",
    "nrtkbb/go-MEL": "MIT",
    "morganloomis/ml_tools": "MIT",
    "mortensm/maya-scripts": "GPL-3.0",
    "jdlaurence/MEL_functions": "GPL-3.0",
    "MADEAPPS/Maya2016": "MIT",
    "ryusas/maya_exprespy": "MIT",
    "ryusas/maya_rotationDriver": "MIT",
    "cyrillef/FBX-glTF": "MIT",
    "RavEngine/Samples": "Apache-2.0",
    "iimachines/Maya2glTF": "MIT",
    "dgovil/MLDeform": "MIT",
    "CultOfRig/soft_IK_for_maya": "BSD-3-Clause",
    "ahmidou/Fabric-RBF": "BSD-3-Clause",
    "Citrus-Software/mikan": "MIT",
    "salt-k2t/VertexAnimationTextureMaya": "MIT",
    "NCCA/MayaEditor": "GPL-3.0",
    "RDelet/HodoRig": "GPL-3.0",
    "ADN-DevTech/Maya-dx11Shader-Sample": "MIT",
    "CGRU/cgru": "LGPL-3.0",
    "Exocortex/ExocortexCrate": "BSD-3-Clause",
    "GPUOpen-LibrariesAndSDKs/RadeonProRenderMayaPlugin": "Apache-2.0",
    "InteractiveComputerGraphics/MayaPartioTools": "MIT",
    "RenderHeads/MayaPlugin-UVAutoRatio": "MIT",
    "RenderHeads/MayaPlugin-VertexChameleon": "MIT",
    "aaronfang/personal_scripts": "MIT",
    "aws-deadline/deadline-cloud-for-maya": "Apache-2.0",
    "aws/thinkbox-krakatoa-my": "Apache-2.0",
    "chadmv/cmt": "MIT",
    "chrisdevito/OBB": "ISC",
    "davidrichardnelson/maya": "MIT",
    "eoyilmaz/anima": "MIT",
    "eske3/gris3": "MIT",
    "kgn/KeeganScriptPack": "MIT",
    "krathjen/studiolibrary": "LGPL-3.0",
    "joesfer/Grower": "LGPL-3.0",
    "SkyGlass-Actual/CosmicGeometryToolkit": "CC0-1.0",
    "Solstice-Short-Film/solstice-libs-picker": "MIT",
    "anderslanglands/alShaders2": "BSD-3-Clause",
    "dingdio/RE-Maya": "MIT",
    "Unity-Technologies/ziva-vfx-utils": "MIT",
    "DangoWang/OCTToolkits": "MIT",
    "StevenLiu-95/MayaAgent": "MIT",
    "JolifantoBambla/parametric-l-systems": "MIT",
}
SUFFIXES = {".mel", ".ma"}


def fetch(repo: str, license_id: str) -> int:
    """Clone ``repo`` shallowly and copy its MEL / MA files. Return the file count."""
    target = DEST / repo.replace("/", "__")
    if target.exists():
        return sum(1 for p in target.rglob("*") if p.suffix.lower() in SUFFIXES)

    with tempfile.TemporaryDirectory() as tmp:
        clone = Path(tmp) / "clone"
        result = subprocess.run(
            [
                "git",
                "clone",
                "--depth",
                "1",
                "--quiet",
                f"https://github.com/{repo}.git",
                str(clone),
            ],
            capture_output=True,
            text=True,
        )
        if result.returncode:
            print(f"  FAILED {repo}: {result.stderr.strip()}")
            return 0

        count = 0
        for path in clone.rglob("*"):
            if ".git" in path.parts or not path.is_file() or path.suffix.lower() not in SUFFIXES:
                continue
            out = target / path.relative_to(clone)
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, out)
            count += 1

        if count:
            for name in ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING"):
                if (clone / name).is_file():
                    shutil.copyfile(clone / name, target / name)
        return count


def main() -> int:
    """Fetch every repo and write ``MANIFEST.json``."""
    DEST.mkdir(exist_ok=True)
    manifest = {}
    for repo, license_id in REPOS.items():
        count = fetch(repo, license_id)
        print(f"{repo}: {count} files")
        manifest[repo] = {
            "license": license_id,
            "files": count,
            "url": f"https://github.com/{repo}",
        }
    (DEST / "MANIFEST.json").write_text(json.dumps(manifest, indent=2))
    print("total:", sum(item["files"] for item in manifest.values()))
    return 0


if __name__ == "__main__":
    sys.exit(main())

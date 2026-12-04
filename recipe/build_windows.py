import os
from pathlib import Path
import shutil
import subprocess


def run(*args):
    subprocess.run(args, check=True)


library = Path(os.environ["LIBRARY_PREFIX"])
share = library / "share" / "yosys"
bindir = library / "bin"
plugins = share / "plugins"
python_dir = share / "python3"
for directory in (bindir, plugins, python_dir):
    directory.mkdir(parents=True, exist_ok=True)

import_lib = library / "lib" / "yosys" / "libyosys_exe.a"
for name in ("eqy_combine", "eqy_partition", "eqy_recode"):
    # These are Windows DLLs; keep the suffix expected by the upstream scripts.
    run("x86_64-w64-mingw32-g++", "-std=c++17", "-O2", "-D_YOSYS_",
        "-shared", "-Wa,-mbig-obj", "-I", str(share / "include"),
        "-o", str(plugins / f"{name}.so"), f"src/{name}.cc", str(import_lib))

run("x86_64-w64-mingw32-gcc", "-DGUI=0", "-O2", "-s", "-o",
    str(bindir / "eqy.exe"), "extern/launcher.c")
script = Path("src/eqy.py").read_text(encoding="utf-8").split("\n", 1)[1]
script = script.replace("##yosys-sys-path##", 'sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../share/yosys/python3"))')
script = script.replace("unknown EQY version", f"EQY v{os.environ['PKG_VERSION']}")
(bindir / "eqy-script.py").write_text(
    "#!../python.exe\n" + script,
    encoding="utf-8",
)
shutil.copyfile("src/eqy_job.py", python_dir / "eqy_job.py")

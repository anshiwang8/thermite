"""Keep personal checkout paths out of compiler file macros and debug info."""
from pathlib import Path

Import("env")
paths = [(env.subst("$PROJECT_DIR"), ".")]
platform = env.PioPlatform()
for package, alias in (
    ("framework-arduinoespressif32", "arduino-esp32"),
    ("toolchain-xtensa-esp32", "xtensa"),
):
    path = platform.get_package_dir(package)
    if path:
        paths.append((path, alias))
env.Append(CCFLAGS=[
    "-ffile-prefix-map=" + Path(path).absolute().as_posix() + "=" + alias
    for path, alias in paths
])

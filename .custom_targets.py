import os
import shutil
import re
import json
from version import *
from subprocess import check_output, CalledProcessError
import platform

Import("env")

def copy_and_replace(src, dest):
    with open(src, "r") as src_file:
        #read the file contents
        file_contents = src_file.read()
        text_pattern = re.compile(re.escape("$version$"), 0)
        file_contents = text_pattern.sub(version, file_contents)
        with open(dest, "w") as dest_file:
            dest_file.seek(0)
            dest_file.truncate()
            dest_file.write(file_contents)

def copy_manifests_to_release(*args, **kwargs):
    src = os.path.join(env["PROJECT_DIR"], "web", "esp-web-tools-manifest-bambulights.json")
    dst = os.path.join(env["PROJECT_DIR"], 'releases', "esp-web-tools-manifest-bambulights.json")
    copy_and_replace(src, dst)

    src = os.path.join(env["PROJECT_DIR"], "web", "improv.html")
    dst = os.path.join(env["PROJECT_DIR"], 'releases', "index.html")
    copy_and_replace(src, dst)

def copy_firmware_to_release(*args, **kwargs):
    pio_env = str(env.get("PIOENV", ""))

    build_dir = env.GetBuildPath("$BUILD_DIR")

    # Copy the environment's non-application flash images. These are kept
    # separate so ESP Web Tools can avoid writing the NVS partition.
    if pio_env:
        bootloader_dst = os.path.join(env["PROJECT_DIR"], 'releases', f"bl_bootloader_{pio_env}.bin")
        shutil.copy(os.path.join(build_dir, "bootloader.bin"), bootloader_dst)

        boot_app0_src = next(
            (path for offset, path in env.get("FLASH_EXTRA_IMAGES", []) if str(offset) == "0xe000"),
            None
        )
        if boot_app0_src:
            shutil.copy(boot_app0_src, os.path.join(env["PROJECT_DIR"], 'releases', "bl_boot_app0.bin"))

        shutil.copy(
            os.path.join(build_dir, "partitions.bin"),
            os.path.join(env["PROJECT_DIR"], 'releases', "bl_partitions.bin")
        )
        shutil.copy(
            os.path.join(build_dir, env.GetBuildPath("${ESP32_FS_IMAGE_NAME}.bin")),
            os.path.join(env["PROJECT_DIR"], 'releases', "bl_littlefs.bin")
        )

    # OTA/application binary (the manifest component, not a merged image).
    if pio_env:
        src = os.path.join(build_dir, env.GetBuildPath("${PROGNAME}.bin"))
        dst = os.path.join(env["PROJECT_DIR"], 'releases', f"bl_firmware_{pio_env}.bin")
        print(src + " " + dst)
        shutil.copy(src, dst)

env.AddCustomTarget("release", [], [copy_manifests_to_release, copy_firmware_to_release])

def list_fs_contents(*args, **kwargs):
    # Open and read the manifest
    src = os.path.join(env["PROJECT_DIR"], env.GetBuildPath("$BUILD_DIR"), env.GetBuildPath("${ESP32_FS_IMAGE_NAME}.bin"))

    # Run esptool to merge images into a single binary
    env.Execute(
        " ".join(
            [
                "/Users/Nemesis/.platformio/packages/tool-mklittlefs/mklittlefs",
                "-l",
                src
            ]
        )
    )

env.AddCustomTarget(
    "listfs",
    None,
    list_fs_contents
)

env.AddCustomTarget(
    name="release_prologue",
    dependencies=None,
    actions=[
        "pio --version",
        "python --version"
    ],
    title="Prepare for Release",
    description="Prepare for release"
)
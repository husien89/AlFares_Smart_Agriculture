from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID_NS = "http://schemas.android.com/apk/res/android"
ET.register_namespace("android", ANDROID_NS)
ANDROID_NAME = f"{{{ANDROID_NS}}}name"

PERMISSIONS = (
    ("android.permission.INTERNET", {}),
    ("android.permission.CAMERA", {}),
    ("android.permission.ACCESS_FINE_LOCATION", {}),
    ("android.permission.ACCESS_COARSE_LOCATION", {}),
    ("android.permission.BLUETOOTH", {"maxSdkVersion": "30"}),
    ("android.permission.BLUETOOTH_ADMIN", {"maxSdkVersion": "30"}),
    (
        "android.permission.BLUETOOTH_SCAN",
        {"usesPermissionFlags": "neverForLocation"},
    ),
    ("android.permission.BLUETOOTH_CONNECT", {}),
    ("android.permission.POST_NOTIFICATIONS", {}),
)


def configure_manifest(path: Path) -> None:
    tree = ET.parse(path)
    manifest = tree.getroot()
    declared = {
        element.get(ANDROID_NAME)
        for element in manifest.findall("uses-permission")
    }

    for permission, attributes in PERMISSIONS:
        if permission in declared:
            continue
        element = ET.Element("uses-permission", {ANDROID_NAME: permission})
        element.attrib.update(
            {f"{{{ANDROID_NS}}}{key}": value for key, value in attributes.items()}
        )
        manifest.insert(0, element)

    ET.indent(tree, space="    ")
    tree.write(path, encoding="utf-8", xml_declaration=True)


def configure_min_sdk(android_dir: Path) -> None:
    gradle_files = (
        android_dir / "app" / "build.gradle.kts",
        android_dir / "app" / "build.gradle",
    )
    for path in gradle_files:
        if not path.exists():
            continue
        content = path.read_text()
        updated, count = re.subn(
            r"minSdk\s*=\s*flutter\.minSdkVersion",
            "minSdk = 26",
            content,
        )
        if count == 0:
            updated, count = re.subn(
                r"minSdkVersion\s+flutter\.minSdkVersion",
                "minSdkVersion 26",
                content,
            )
        if count == 0 and not re.search(r"\bminSdk(?:Version)?\s*[=( ]\s*26\b", content):
            raise RuntimeError(f"Could not set Android minSdk to 26 in {path}")
        if updated != content:
            path.write_text(updated)
        return

    raise FileNotFoundError("Android app Gradle file was not generated")


def main() -> None:
    android_dir = Path("android")
    manifest = android_dir / "app" / "src" / "main" / "AndroidManifest.xml"
    if not manifest.exists():
        raise FileNotFoundError(
            "Android platform files are missing; run flutter create first"
        )

    configure_manifest(manifest)
    configure_min_sdk(android_dir)


if __name__ == "__main__":
    main()

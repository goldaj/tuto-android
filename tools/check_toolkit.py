"""Static contract for this tutorial. The Android build remains mandatory."""
from types import ModuleType
from xml.etree import ElementTree

import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

PIN = "523e0e49f1f8b31658f267d4bbf9733318e4a02c"
ROOT = Path(__file__).resolve().parents[1]
TOOLKIT = os.environ.get("AGENT_TOOLKIT_DIR")


def blob(path):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-C", TOOLKIT, "cat-file", "blob", PIN + ":" + path],
        env={**os.environ, "GIT_ALLOW_PROTOCOL": "", "GIT_NO_LAZY_FETCH": "1"},
    )


def entry(capability, path):
    catalog = json.loads(blob("catalog/capabilities.json"))
    if not any(item["id"] == capability and item["status"] == "available"
               and path in item["entrypoints"] for item in catalog["capabilities"]):
        raise ValueError(f"Missing pinned entry: {capability}")
    return blob(path)


PROFILE = {
    "gradle_required": ["compileSdk 32", "minSdk 21", "targetSdk 32", 'applicationId "com.example.myapplication"'],
    "manifest_required": ['android:name=".MainActivity"', 'android:exported="true"',
                          'android:name="android.intent.action.MAIN"',
                          'android:name="android.intent.category.LAUNCHER"'],
}


def checker(capability, name):
    path = "tools/mobile-qa/android/" + name + ".py"
    module = ModuleType(name)
    exec(compile(entry(capability, path), path, "exec"), module.__dict__)
    return module.check


@unittest.skipUnless(TOOLKIT, "local toolkit needed")
class TutorialSources(unittest.TestCase):
    def test_build_inputs(self):
        check = checker("android-source-qa", "android_source_check")
        gradle = (ROOT / "app/build.gradle").read_text(encoding="utf-8")
        manifest = (ROOT / "app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
        self.assertEqual(check(gradle, manifest, PROFILE), [])
        ns = {"android": "http://schemas.android.com/apk/res/android"}
        activity = ElementTree.fromstring(manifest).find(
            "./application/activity[@android:name='.MainActivity'][@android:exported='true']", ns)
        self.assertIsNotNone(activity)
        self.assertIsNotNone(activity.find("./intent-filter/action[@android:name='android.intent.action.MAIN']", ns))
        self.assertIsNotNone(activity.find("./intent-filter/category[@android:name='android.intent.category.LAUNCHER']", ns))
        for marker in PROFILE["gradle_required"]:
            self.assertTrue(check(gradle.replace(marker, ""), manifest, PROFILE))
        for marker in PROFILE["manifest_required"]:
            self.assertTrue(check(gradle, manifest.replace(marker, ""), PROFILE))


if __name__ == "__main__":
    if not TOOLKIT:
        sys.exit("Set AGENT_TOOLKIT_DIR to a trusted local clone")
    unittest.main(verbosity=2)

"""Check dependency floors without installing packages or importing the application."""
from pathlib import Path
import xml.etree.ElementTree as ET
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def version(value):
    match = re.fullmatch(r"[~^]?(\d+(?:\.\d+)*)(?:\.Final|\.RELEASE)?", value)
    if not match:
        raise ValueError(f"Expected a numeric release, got {value!r}")
    return tuple(map(int, match[1].split(".")))


def packages(path, name):
    root = ET.parse(ROOT / path)
    return [entry.get("version") or entry.get("Version") for entry in root.iter()
            if (entry.get("id") or entry.get("Include")) == name]


def references(path, package):
    project = ET.parse(ROOT / path)
    pattern = rf"[\\/]packages[\\/]{re.escape(package)}\.(\d+(?:\.\d+)+)[\\/]"
    return [match[1] for entry in project.findall(".//{*}HintPath")
            if (match := re.search(pattern, entry.text, re.IGNORECASE))]


class DependencySecurity(unittest.TestCase):
    def test_fody_tests_newtonsoft_json(self):
        values = packages("Fody.Tests/packages.config", "Newtonsoft.Json")
        self.assertTrue(values, "Missing Fody.Tests Newtonsoft.Json")
        for value in values:
            self.assertGreaterEqual(version(value), version("13.0.1"))

    def test_fody_tests_newtonsoft_json_reference(self):
        values = references("Fody.Tests/Fody.Tests.csproj", "Newtonsoft.Json")
        self.assertTrue(values, "Missing Fody.Tests Newtonsoft.Json reference")
        for value in values:
            self.assertGreaterEqual(version(value), version("13.0.1"))


if __name__ == "__main__":
    unittest.main()

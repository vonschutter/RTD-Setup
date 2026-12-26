"""Check the offline task guides and shell examples without running any installer."""

import re
import subprocess
import unittest
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
GUIDES = [ROOT / "README.md"] + [
    ROOT / "docs" / (name + ".md")
    for name in (
        "GETTING_STARTED", "USE_CASES", "TOOLS", "MAINTENANCE", "DESKTOP",
        "BACKUP_AND_MEDIA", "VIRTUAL_MACHINES", "MORE_TOOLS", "TROUBLESHOOTING",
    )
]


class HandbookTests(unittest.TestCase):
    def test_local_links_and_images(self):
        for guide in GUIDES:
            text = guide.read_text()
            for image, destination in re.findall(r"(!?)\[[^\]]+\]\(([^ )]+)", text):
                if "://" in destination:
                    self.assertFalse(image, "Keep guide images available offline")
                    continue
                path, _, anchor = unquote(destination).partition("#")
                target = (guide.parent / path).resolve() if path else guide
                with self.subTest(page=guide.name, link=destination):
                    self.assertTrue(target.is_relative_to(ROOT) and target.is_file())
                    if image:
                        self.assertGreater(target.stat().st_size, 0)
                    if anchor:
                        headings = re.findall(r"^#+ (.+)$", target.read_text(), re.M)
                        self.assertIn(anchor, {
                            re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
                            for title in headings
                        })

    def test_bash_examples_parse_without_execution(self):
        for guide in GUIDES:
            blocks = re.findall(r"```bash\n(.*?)\n *```", guide.read_text(), re.S)
            for block in blocks:
                with self.subTest(page=guide.name, example=block.splitlines()[0]):
                    subprocess.run(["bash", "-n"], input=block, text=True, check=True)


if __name__ == "__main__":
    unittest.main()

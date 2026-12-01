"""Validate RC5 material hashes, published counts and team-reported status."""
import hashlib
import json
import re
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile


def verify(root):
    manifest = json.loads((root / "demo/delivery/release-manifest-rc5.json").read_bytes())
    for name, digest in manifest["files"].items():
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError("RC5 material digest mismatch: " + name)
    if manifest["human_acceptance"] != "passed_team_reported":
        raise ValueError("Team acceptance differs from the material record")
    evidence = json.loads((root / "evidence/improvement/holdout-rc5.json").read_bytes())
    groups = [row for block in evidence["blocks"].values() for row in block["comparisons"]]
    if len(groups) != 12 or evidence["completed"] != evidence["eligible"] + evidence["warmups"]:
        raise ValueError("Holdout counts do not reconcile")
    with ZipFile(root / "demo/presentation/答辩材料_RC5.pptx") as deck:
        slides = [n for n in deck.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
        text = " ".join("".join(ElementTree.fromstring(deck.read(n)).itertext()) for n in slides)
    report = (root / "docs/implementation/design-and-test-report-rc5.md").read_text(encoding="utf-8")
    for content in (text, report):
        for term in ("RC5", "通过验收", str(evidence["eligible"]), str(evidence["warmups"])):
            if term not in content:
                raise ValueError("Missing release evidence: " + term)
    if "最近一轮 36 次" in (root / "demo/defense-notes.md").read_text(encoding="utf-8"):
        raise ValueError("Historical comparison presented as current")


if __name__ == "__main__":
    verify(Path(__file__).resolve().parents[1])

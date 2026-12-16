import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
IDX = (ROOT / "index.html").read_text()
PF = (ROOT / "portfolio.py").read_text()

def test_landing_headings_one_weight_lighter():
    assert re.search(r"h1\{[^}]*font-weight:500", IDX)
    assert re.search(r"h2\{[^}]*font-weight:500", IDX)
    assert ".modal-card" not in IDX  # processing modal removed
    # body/buttons unchanged
    assert ".btn{display:inline-block" in IDX and "font-weight:800" in IDX

def test_generated_headings_one_weight_lighter():
    assert ".hero h1{{font-family:var(--font-display);font-weight:500}}" in PF
    assert "font-weight:800;text-transform:uppercase" in PF  # charcoal 900->800
    assert ".btn{{display:inline-block" in PF  # buttons untouched

def test_photo_strictly_circular():
    assert "aspect-ratio:1/1!important;border-radius:50%!important" in PF
    assert "object-fit:cover!important;object-position:center!important" in PF
    assert "aspect-ratio:32/27" in PF  # about illustration
    assert ".about-photo{{width:100%;height:100%;display:block;object-fit:contain}}" in PF


# Allow `python -m unittest discover` to run these pytest-style functions.
import unittest as _unittest
def load_tests(loader, tests, pattern):
    suite = _unittest.TestSuite()
    for _name, _obj in sorted(globals().items()):
        if _name.startswith("test_") and callable(_obj):
            suite.addTest(_unittest.FunctionTestCase(_obj))
    return suite

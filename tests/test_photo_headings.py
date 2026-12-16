import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
IDX = (ROOT / "index.html").read_text()
PF = (ROOT / "portfolio.py").read_text()

def test_landing_headings_one_weight_lighter():
    assert re.search(r"h1\{[^}]*font-weight:500", IDX)
    assert re.search(r"h2\{[^}]*font-weight:500", IDX)
    assert re.search(r"\.modal-card h3\{[^}]*font-weight:700", IDX)
    # body/buttons unchanged
    assert ".btn{display:inline-block" in IDX and "font-weight:800" in IDX

def test_generated_headings_one_weight_lighter():
    assert ".hero h1{{font-family:var(--font-display);font-weight:500}}" in PF
    assert "font-weight:800;text-transform:uppercase" in PF  # charcoal 900->800
    assert ".btn{{display:inline-block" in PF  # buttons untouched

def test_photo_taller_no_crop():
    assert ".avatar{{width:148px;height:170px" in PF  # +15% height
    assert "object-fit:contain;background:var(--panel)" in PF
    assert "aspect-ratio:32/27" in PF  # about photo +12.5% height
    assert ".about-photo{{width:100%;height:100%;display:block;object-fit:contain}}" in PF
    assert ".avatar{{width:112px;height:129px}}" in PF  # mobile +15%

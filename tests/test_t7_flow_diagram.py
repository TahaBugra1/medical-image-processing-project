import pytest

from scripts.t7_flow_diagram import draw_flow_diagram


def test_flow_diagram_written_and_not_overwritten(tmp_path):
    written = draw_flow_diagram(tmp_path)
    assert set(written) == {tmp_path / "t7_akis_semasi.png", tmp_path / "t7_akis_semasi.pdf"}
    assert all(path.stat().st_size > 1000 for path in written)
    before = {path: path.stat().st_mtime_ns for path in written}
    with pytest.raises(FileExistsError):
        draw_flow_diagram(tmp_path)
    assert {path: path.stat().st_mtime_ns for path in written} == before

import pytest

from scripts.collect_worktree_runs import collect, main


def _make_src(tmp_path):
    src = tmp_path / "wt"
    (src / "outputs" / "20261219_a_seg_x_f1").mkdir(parents=True)
    (src / "outputs" / "20261219_a_seg_x_f1" / "run.json").write_text("{}", encoding="utf-8")
    (src / "outputs" / "20261219_b_other_f1").mkdir()
    (src / "data" / "processed" / "pred_masks" / "seg_x" / "fold_1").mkdir(parents=True)
    (src / "data" / "processed" / "pred_masks" / "seg_x" / "fold_1" / "1.png").write_bytes(b"png")
    (src / "outputs" / "summary.csv").write_text("a,b\n", encoding="utf-8")
    return src


def test_copies_matching_folders_and_files(tmp_path):
    src, dst = _make_src(tmp_path), tmp_path / "main"
    copied = collect(src, dst, ["outputs/*_seg_x_f?", "data/processed/pred_masks/seg_x*", "outputs/summary.csv"])
    assert sorted(copied) == sorted([
        dst / "outputs" / "20261219_a_seg_x_f1",
        dst / "data" / "processed" / "pred_masks" / "seg_x",
        dst / "outputs" / "summary.csv",
    ])
    assert (dst / "outputs" / "20261219_a_seg_x_f1" / "run.json").read_text(encoding="utf-8") == "{}"
    assert (dst / "data" / "processed" / "pred_masks" / "seg_x" / "fold_1" / "1.png").read_bytes() == b"png"
    assert not (dst / "outputs" / "20261219_b_other_f1").exists()


def test_existing_target_aborts_without_copying(tmp_path):
    src, dst = _make_src(tmp_path), tmp_path / "main"
    (dst / "data" / "processed" / "pred_masks" / "seg_x").mkdir(parents=True)
    with pytest.raises(FileExistsError, match="seg_x"):
        collect(src, dst, ["outputs/*_seg_x_f?", "data/processed/pred_masks/seg_x*"])
    assert not (dst / "outputs").exists()
    assert list((dst / "data" / "processed" / "pred_masks" / "seg_x").iterdir()) == []


def test_no_match_raises(tmp_path):
    src = _make_src(tmp_path)
    with pytest.raises(FileNotFoundError):
        collect(src, tmp_path / "main", ["outputs/*_nothing_f?"])


def test_cli_returns_zero_and_copies(tmp_path):
    src, dst = _make_src(tmp_path), tmp_path / "main"
    assert main(["--src", str(src), "--dst", str(dst), "--pattern", "outputs/*_seg_x_f?"]) == 0
    assert (dst / "outputs" / "20261219_a_seg_x_f1" / "run.json").exists()


def test_one_unmatched_pattern_raises_without_copying(tmp_path):
    src, dst = _make_src(tmp_path), tmp_path / "main"
    with pytest.raises(FileNotFoundError, match="typo"):
        collect(src, dst, ["outputs/*_seg_x_f?", "outputs/*_typo_f?"])
    assert not dst.exists()

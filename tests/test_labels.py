from collections import Counter

import pytest
from kilns.data import guess_class_names, is_normalized, obb_center, obb_to_xyxy, parse_obb_line, read_obb_labels


def test_parse_obb_line():
    lab = parse_obb_line("1 0.1 0.2 0.3 0.2 0.3 0.4 0.1 0.4")
    assert lab["cls"] == 1 and len(lab["pts"]) == 4 and lab["pts"][2] == (0.3, 0.4)
    assert 0 <= lab["cls"] <= 2


def test_bad_line():
    with pytest.raises(ValueError):
        parse_obb_line("1 0.1 0.2")


def test_missing_file_is_negative_tile(tmp_path):
    assert read_obb_labels(tmp_path / "none.txt") == []


def test_normalized_and_boxes(tmp_path):
    f = tmp_path / "26.0,80.0.txt"
    f.write_text("0 0.25 0.25 0.75 0.25 0.75 0.75 0.25 0.75\n")
    labs = read_obb_labels(f)
    assert is_normalized(labs)
    assert obb_to_xyxy(labs[0]["pts"], 128) == [32.0, 32.0, 96.0, 96.0]
    assert obb_center(labs[0]["pts"], 128) == (64.0, 64.0)


def test_guess_class_names_by_rank():
    # made-up counts shaped like the dataset page (FCBK > Zigzag > CFCBK)
    assert guess_class_names(Counter({2: 900, 0: 50, 1: 700})) == {2: "fcbk", 1: "zigzag", 0: "cfcbk"}

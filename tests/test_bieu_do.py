"""Kiem thu don vi cho mo-dun ve bieu do PNG do phan giai cao."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest
from PIL import Image

from phan_tich_benh_vien import ve_bieu_do
from phan_tich_benh_vien.bieu_do import BoVeBieuDo
from phan_tich_benh_vien.cau_hinh import CauHinh
from phan_tich_benh_vien.lop_co_so import BangRongError, ThieuCotError


def _tao_du_lieu_ve_mau() -> pd.DataFrame:
    """Tao DataFrame gia lap da lam sach phuc vu kiem thu ve bieu do."""
    rows = []
    du_lieu = [
        ("H01", "low", 105.0, "Proprietary", "Acute Care Hospitals"),
        ("H02", "low", 115.0, "Proprietary", "Acute Care Hospitals"),
        ("H03", "medium", 130.0, "Proprietary", "Acute Care Hospitals"),
        ("H04", "very high", 138.0, "Proprietary", "Acute Care Hospitals"),
        ("H05", "low", 110.0, "Government - State", "Acute Care Hospitals"),
        ("H06", "high", 195.0, "Government - State", "Acute Care Hospitals"),
        ("H07", "very high", 220.0, "Government - State", "Acute Care Hospitals"),
        ("H08", "low", 98.0, "Government - Local", "Critical Access Hospitals"),
        ("H09", "medium", 125.0, "Government - Local", "Critical Access Hospitals"),
    ]
    for fid, edv, cho, so_huu, loai in du_lieu:
        rows.append(
            {
                "Facility ID": fid,
                "Measure ID": "EDV",
                "Score": edv,
                "Score_so": float("nan"),
                "Hospital Ownership": so_huu,
                "Hospital Type": loai,
            }
        )
        rows.append(
            {
                "Facility ID": fid,
                "Measure ID": "OP_18b",
                "Score": str(cho),
                "Score_so": cho,
                "Hospital Ownership": so_huu,
                "Hospital Type": loai,
            }
        )
    return pd.DataFrame(rows)


def test_ve_bieu_do_tao_png_dpi_cao_chi_trong_thu_muc_ra(tmp_path: Path) -> None:
    """Kiem tra ve_bieu_do tao cac tep PNG hop le voi DPI >= 150 trong thu_muc_ra."""
    bo_ve = BoVeBieuDo(CauHinh.tu_tep_yaml())
    thu_muc_ra = tmp_path / "hinh_ra"
    df = _tao_du_lieu_ve_mau()

    cac_tep = ve_bieu_do(df, thu_muc_ra)

    assert len(cac_tep) == 4
    assert "BoVeBieuDo" in repr(bo_ve)
    for tep in cac_tep:
        assert tep.parent == thu_muc_ra
        assert tep.suffix == ".png"
        assert tep.is_file()
        assert tep.stat().st_size > 1000
        with Image.open(tep) as anh:
            dpi_x, dpi_y = anh.info.get("dpi", (0, 0))
            assert dpi_x >= 150
            assert dpi_y >= 150


def test_ve_bieu_do_khong_chua_plt_show() -> None:
    """Kiem tra ma nguon bieu_do.py tuyet doi khong goi ham hien thi tuong tac."""
    duong_dan = (
        Path(__file__).resolve().parents[1]
        / "src"
        / "phan_tich_benh_vien"
        / "bieu_do.py"
    )
    noi_dung = duong_dan.read_text(encoding="utf-8-sig")
    assert "plt.show" not in noi_dung


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Kiem tra ve_bieu_do nem BangRongError khi df rong va ThieuCotError khi thieu cot."""
    with pytest.raises(BangRongError):
        ve_bieu_do(pd.DataFrame(), tmp_path)

    with pytest.raises(ThieuCotError):
        ve_bieu_do(pd.DataFrame({"Facility ID": ["01"], "State": ["CA"]}), tmp_path)

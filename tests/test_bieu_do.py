"""Kiểm thử đơn vị cho mô-đun vẽ biểu đồ thời gian chờ cấp cứu (BoVeBieuDo)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd
import pytest

from phan_tich_benh_vien.bieu_do import BoVeBieuDo
from phan_tich_benh_vien.lop_co_so import BangRongError


@dataclass
class _CauHinhMau:
    """Cấu hình giả lập khớp giao diện được BoVeBieuDo sử dụng."""

    nguong_cho_cao_phut: float = 180.0
    khoa_ghep: str = "Facility ID"
    thu_tu_edv: list[str] = field(default_factory=lambda: ["Low", "Medium", "High", "Very High"])
    dpi_bieu_do: int = 150
    _phan_tich: dict[str, object] = field(
        default_factory=lambda: {"ma_edv": "EDV", "ma_cho_ed": "OP_18b"}
    )

    def lay_muc(self, ten_muc: str) -> dict[str, object]:
        """Trả về mục cấu hình phân tích."""
        return self._phan_tich if ten_muc == "phan_tich" else {}


def _tao_du_lieu_mau() -> pd.DataFrame:
    """Tạo DataFrame mẫu khớp cấu trúc thông tin chung và chăm sóc kịp thời."""
    thong_tin_bv = pd.DataFrame(
        [
            {"Facility ID": "010001", "Hospital Type": "Acute Care Hospitals", "Hospital Ownership": "Proprietary"},
            {"Facility ID": "010002", "Hospital Type": "Acute Care Hospitals", "Hospital Ownership": "Proprietary"},
            {"Facility ID": "010003", "Hospital Type": "Critical Access Hospitals", "Hospital Ownership": "Government - Local"},
            {"Facility ID": "010004", "Hospital Type": "Acute Care Hospitals", "Hospital Ownership": "Government - State"},
            {"Facility ID": "010005", "Hospital Type": "Critical Access Hospitals", "Hospital Ownership": "Government - Local"},
            {"Facility ID": "010006", "Hospital Type": "Acute Care Hospitals", "Hospital Ownership": "Voluntary non-profit"},
        ]
    )
    chi_so = pd.DataFrame(
        [
            {"Facility ID": "010001", "State": "AL", "Measure ID": "EDV", "Score": "Low", "Score_so": None},
            {"Facility ID": "010001", "State": "AL", "Measure ID": "OP_18b", "Score": "100", "Score_so": 100.0},
            {"Facility ID": "010002", "State": "CA", "Measure ID": "EDV", "Score": "Very High", "Score_so": None},
            {"Facility ID": "010002", "State": "CA", "Measure ID": "OP_18b", "Score": "210", "Score_so": 210.0},
            {"Facility ID": "010003", "State": "TX", "Measure ID": "EDV", "Score": "Low", "Score_so": None},
            {"Facility ID": "010003", "State": "TX", "Measure ID": "OP_18b", "Score": "115", "Score_so": 115.0},
            {"Facility ID": "010004", "State": "NY", "Measure ID": "EDV", "Score": "Very High", "Score_so": None},
            {"Facility ID": "010004", "State": "NY", "Measure ID": "OP_18b", "Score": "235", "Score_so": 235.0},
            {"Facility ID": "010005", "State": "FL", "Measure ID": "EDV", "Score": "Medium", "Score_so": None},
            {"Facility ID": "010005", "State": "FL", "Measure ID": "OP_18b", "Score": "150", "Score_so": 150.0},
            {"Facility ID": "010006", "State": "WA", "Measure ID": "EDV", "Score": "High", "Score_so": None},
            {"Facility ID": "010006", "State": "WA", "Measure ID": "OP_18b", "Score": "175", "Score_so": 175.0},
        ]
    )
    return chi_so.merge(thong_tin_bv, on="Facility ID", how="left")


def test_ve_du_4_bieu_do_tu_du_lieu_mau(tmp_path: Path) -> None:
    """Kiểm tra xuất đủ 4 file PNG hợp lệ từ dữ liệu mẫu."""
    bo_ve = BoVeBieuDo(_CauHinhMau())  # type: ignore[arg-type]
    danh_sach_file = bo_ve.ve_bieu_do(_tao_du_lieu_mau(), tmp_path)

    assert len(danh_sach_file) == 4
    for tep in danh_sach_file:
        assert tep.exists()
        assert tep.suffix == ".png"
        assert tep.stat().st_size > 0


def test_dataframe_rong_phat_sinh_loi(tmp_path: Path) -> None:
    """Kiểm tra ném BangRongError khi dữ liệu đầu vào rỗng."""
    bo_ve = BoVeBieuDo(_CauHinhMau())  # type: ignore[arg-type]
    with pytest.raises(BangRongError):
        bo_ve.ve_bieu_do(pd.DataFrame(), tmp_path)


def test_ve_bieu_do_khi_thieu_cot_thuoc_tinh(tmp_path: Path) -> None:
    """Kiểm tra vẽ biểu đồ không lỗi khi thiếu các cột phân loại phụ."""
    df_toi_gian = pd.DataFrame(
        [
            {"Facility ID": "010001", "Measure ID": "EDV", "Score": "Low", "Score_so": None},
            {"Facility ID": "010001", "Measure ID": "OP_18b", "Score": "120", "Score_so": 120.0},
            {"Facility ID": "010002", "Measure ID": "EDV", "Score": "High", "Score_so": None},
            {"Facility ID": "010002", "Measure ID": "OP_18b", "Score": "190", "Score_so": 190.0},
        ]
    )
    bo_ve = BoVeBieuDo(_CauHinhMau())  # type: ignore[arg-type]
    danh_sach_file = bo_ve.ve_bieu_do(df_toi_gian, tmp_path)

    assert len(danh_sach_file) == 4
    assert all(tep.exists() and tep.stat().st_size > 0 for tep in danh_sach_file)

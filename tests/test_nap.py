"""Kiem thu don vi cho mo-dun nap va hop nhat du lieu CMS."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from phan_tich_benh_vien import nap_du_lieu
from phan_tich_benh_vien.cau_hinh import CauHinh
from phan_tich_benh_vien.lop_co_so import (
    BangRongError,
    BoNapCoSo,
    CotToanThieuError,
    LoiCauHinhError,
    LoiDuLieuBenhVienError,
    ThieuCotError,
    kiem_cot
)
from phan_tich_benh_vien.nap import (
    BoHopNhatDuLieu,
    BoNapBangChiSo,
    BoNapThongTinBenhVien,
)

THU_MUC_DU_LIEU_MAU = Path(__file__).resolve().parent / "du_lieu_mau"

def _tao_bang_chi_so_mau() -> pd.DataFrame:
    """Tao DataFrame bang chi so mau dung cho kiem thu."""
    return pd.DataFrame(
        {
            "Facility ID": ["010001", "010001", "010002", "010003"],
            "Facility Name": ["BV A", "BV A", "BV B", "BV C"],
            "State": ["AL", "AL", "CA", "TX"],
            "Condition": [
                "Emergency Department",
                "Emergency Department",
                "Emergency Department",
                "Emergency Department",
            ],
            "Measure ID": ["EDV", "OP_18b", "EDV", "OP_18b"],
            "Score": ["low", "120", "very high", "190"],
            "Sample": ["300", "300", "500", "450"],
        }
    )


def _tao_bang_benh_vien_mau() -> pd.DataFrame:
    """Tao DataFrame bang danh muc benh vien mau co dong trung khoa phai."""
    return pd.DataFrame(
        {
            "Facility ID": ["010001", "010001", "010002"],
            "Facility Name": ["BV A", "BV A trung", "BV B"],
            "State": ["AL", "AL", "CA"],
            "Hospital Type": [
                "Acute Care Hospitals",
                "Critical Access Hospitals",
                "Acute Care Hospitals",
            ],
            "Hospital Ownership": [
                "Proprietary",
                "Government - Local",
                "Voluntary non-profit - Private",
            ],
        }
    )


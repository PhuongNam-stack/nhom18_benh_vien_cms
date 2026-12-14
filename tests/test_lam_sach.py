"""Kiem thu don vi cho mo-dun lam sach va thong ke lam sach du lieu y te."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from phan_tich_benh_vien import lam_sach, nap_du_lieu, thong_ke_lam_sach
from phan_tich_benh_vien.cau_hinh import CauHinh
from phan_tich_benh_vien.lam_sach import BoLamSachYTe, TapThongKeLamSach
from phan_tich_benh_vien.lop_co_so import BangRongError

THU_MUC_DU_LIEU_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def _tao_du_lieu_ban_mau() -> pd.DataFrame:
    """Tao DataFrame gia lap co cac loi thieu, trung, sai kieu va danh muc."""
    return pd.DataFrame(
        {
            "Facility ID": [
                "010001",
                "010001",
                "010001",
                "010002",
                "010003",
                "Not Available",
            ],
            "State": ["al", "al", "al", " ca ", "tx", "ny"],
            "ZIP Code": ["35233.0", "35233", "35233", "601", "75001", "10001"],
            "Condition": [
                "Emergency Department",
                "Emergency Department",
                "Emergency  Department",
                "Emergency Department",
                "Emergency Department",
                "Emergency Department",
            ],
            "Measure ID": ["EDV", "EDV", "OP_18b", "EDV", "OP_18b", "OP_18b"],
            "Score": ["  Very   High ", "low", "145", "LOW", "khong_hop_le", "110"],
            "Sample": ["500", "500", "abc", "Not Available", "-10", "200"],
            "Start Date": [
                "01/01/2024",
                "01/01/2024",
                "10/01/2024",
                "01/01/2024",
                "10/01/2024",
                "10/01/2024",
            ],
            "End Date": [
                "12/31/2024",
                "12/31/2024",
                "09/30/2025",
                "12/31/2024",
                "09/30/2025",
                "09/30/2025",
            ],
            "Hospital Type": [
                "acute care hospitals",
                "acute care hospitals",
                "acute care hospitals",
                "Critical  Access Hospitals",
                "Acute Care Hospitals",
                "Acute Care Hospitals",
            ],
            "Hospital Ownership": [
                "proprietary ",
                "proprietary ",
                "proprietary ",
                "Voluntary non-profit - Private",
                "GOVERNMENT - LOCAL",
                "Proprietary",
            ],
            "Emergency Services": ["yes", "yes", "yes", "no", "YES", "Yes"],
            "Hospital overall rating": ["4", "4", "4", "Not Available", "7", "3"],
        }
    )

def test_lam_sach_khong_lam_doi_df_goc_va_luy_dang() -> None:
    """Kiem tra lam_sach khong sua df goc va luy dang khi goi 2 lan."""
    df_goc = _tao_du_lieu_ban_mau()
    ban_sao_goc = df_goc.copy(deep=True)

    df_sach_1 = lam_sach(df_goc)
    df_sach_2 = lam_sach(df_sach_1)

    pd.testing.assert_frame_equal(df_goc, ban_sao_goc)
    pd.testing.assert_frame_equal(df_sach_1, df_sach_2)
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

def test_lam_sach_xu_ly_thieu_trung_kieu_va_danh_muc() -> None:
    """Kiem tra tung buoc chuan hoa gia tri thieu, trung, kieu va danh muc."""
    df_sach = lam_sach(_tao_du_lieu_ban_mau())

    assert len(df_sach) == 4
    assert "Not Available" not in df_sach["Facility ID"].tolist()

    dong_edv_1 = df_sach[
        (df_sach["Facility ID"] == "010001") & (df_sach["Measure ID"] == "EDV")
    ].iloc[0]
    assert dong_edv_1["Score"] == "very high"
    assert dong_edv_1["State"] == "AL"
    assert dong_edv_1["Hospital Type"] == "Acute Care Hospitals"
    assert dong_edv_1["Hospital Ownership"] == "Proprietary"
    assert dong_edv_1["Emergency Services"] == "Yes"
    assert dong_edv_1["ZIP Code"] == "35233"

    dong_edv_2 = df_sach[
        (df_sach["Facility ID"] == "010002") & (df_sach["Measure ID"] == "EDV")
    ].iloc[0]
    assert dong_edv_2["ZIP Code"] == "00601"
    assert dong_edv_2["Hospital Type"] == "Critical Access Hospitals"
    assert pd.isna(dong_edv_2["Sample"])
    assert pd.isna(dong_edv_2["Hospital overall rating"])

    dong_cho_3 = df_sach[
        (df_sach["Facility ID"] == "010003") & (df_sach["Measure ID"] == "OP_18b")
    ].iloc[0]
    assert pd.isna(dong_cho_3["Score"])
    assert pd.isna(dong_cho_3["Score_so"])
    assert pd.isna(dong_cho_3["Sample"])
    assert pd.isna(dong_cho_3["Hospital overall rating"])
    assert dong_cho_3["Hospital Ownership"] == "Government - Local"
    assert pd.api.types.is_datetime64_any_dtype(df_sach["Start Date"])

def test_thong_ke_lam_sach_bat_bien_tren_du_lieu_mau() -> None:
    """Kiem tra bat bien: so sanh thong_ke_lam_sach voi dap so tinh tay."""
    df_tho = nap_du_lieu(THU_MUC_DU_LIEU_MAU)
    df_sach = lam_sach(df_tho)

    thong_ke = thong_ke_lam_sach(df_tho, df_sach)
    assert thong_ke == {
        "gia_tri_thieu": 9,
        "ban_ghi_trung": 1,
        "kieu_sai": 53,
        "danh_muc_chuan_hoa": 23,
    }

def test_thong_ke_lam_sach_tren_du_lieu_da_sach() -> None:
    """Kiem tra ca bien thong_ke_lam_sach khi dau vao da duoc lam sach."""
    df_sach = lam_sach(nap_du_lieu(THU_MUC_DU_LIEU_MAU))
    df_sach_lan_2 = lam_sach(df_sach)
    thong_ke = thong_ke_lam_sach(df_sach, df_sach_lan_2)

    assert set(thong_ke.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    assert thong_ke["ban_ghi_trung"] == 0
    assert thong_ke["kieu_sai"] == 0
    assert thong_ke["danh_muc_chuan_hoa"] == 0

def test_lam_sach_bang_rong() -> None:
    """Kiem tra lam_sach nem BangRongError neu DataFrame rong."""
    with pytest.raises(BangRongError):
        lam_sach(pd.DataFrame())

def test_lam_sach_bang_rong_nhieu_dang_va_so_sanh() -> None:
    """Kiem tra __repr__, __eq__ va lam sach voi bang dinh dang rong."""
    ch = CauHinh.tu_tep_yaml()
    b1 = BoLamSachYTe(ch)
    b2 = BoLamSachYTe(ch)
    assert b1 == b2
    assert "BoLamSachYTe" in repr(b1)

    df_rong = pd.DataFrame(
        {
            "Facility ID": ["100001", "100002"],
            "EDV": ["  HIGH ", "Not Available"],
            "OP_18b": ["180", "-5"],
            "Hospital Ownership": ["Proprietary", "Tribal"],
            "Hospital Type": ["Acute Care Hospitals", "Critical Access Hospitals"],
        }
    )
    sach = b1.lam_sach(df_rong)
    assert sach.loc[0, "EDV"] == "high"
    assert sach.loc[0, "OP_18b"] == 180.0
    assert pd.isna(sach.loc[1, "EDV"])
    assert pd.isna(sach.loc[1, "OP_18b"])

def test_tap_thong_ke_lam_sach_va_so_quy_tac() -> None:
    """Kiem tra phuong thuc dac biet cua TapThongKeLamSach va so_quy_tac_danh_muc."""
    tk1 = TapThongKeLamSach(
        gia_tri_thieu=9,
        ban_ghi_trung=1,
        kieu_sai=53,
        danh_muc_chuan_hoa=23,
    )
    tk2 = TapThongKeLamSach(9, 1, 53, 23)
    tk3 = TapThongKeLamSach(0, 0, 0, 0)

    assert len(tk1) == 86
    assert tk1 == tk2
    assert tk1 != tk3
    assert tk1 != "khong_phai_tap_thong_ke"
    assert repr(tk1).startswith("TapThongKeLamSach(")
    assert tk1.thanh_tu_dien() == {
        "gia_tri_thieu": 9,
        "ban_ghi_trung": 1,
        "kieu_sai": 53,
        "danh_muc_chuan_hoa": 23,
    }

    with pytest.raises(ValueError):
        TapThongKeLamSach(-1, 0, 0, 0)

    bo_ls = BoLamSachYTe(CauHinh.tu_tep_yaml())
    assert bo_ls.so_quy_tac_danh_muc > 0

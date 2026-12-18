"""Kiem thu don vi cho mo-dun tong hop va tra loi cau hoi nghien cuu."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from phan_tich_benh_vien import lam_sach, nap_du_lieu, tong_hop, tra_loi_cau_hoi
from phan_tich_benh_vien.cau_hinh import CauHinh
from phan_tich_benh_vien.lop_co_so import BangRongError, ThieuCotError
from phan_tich_benh_vien.phan_tich import PhanTichBenhVien

THU_MUC_DU_LIEU_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def _tao_du_lieu_ed_gia_lap() -> pd.DataFrame:
    """Tao DataFrame gia lap dang dai voi cac nhom EDV, Ownership, Type khac nhau."""
    dong_list = []
    du_lieu_bv = [
        ("F01", "low", 100.0, "Proprietary", "Acute Care Hospitals"),
        ("F02", "low", 110.0, "Proprietary", "Acute Care Hospitals"),
        ("F03", "very high", 120.0, "Proprietary", "Acute Care Hospitals"),
        ("F04", "very high", 130.0, "Proprietary", "Acute Care Hospitals"),
        ("F05", "low", 90.0, "Government - State", "Acute Care Hospitals"),
        ("F06", "low", 100.0, "Government - State", "Acute Care Hospitals"),
        ("F07", "very high", 210.0, "Government - State", "Acute Care Hospitals"),
        ("F08", "very high", 230.0, "Government - State", "Acute Care Hospitals"),
        ("F09", "medium", 150.0, "Proprietary", "Acute Care Hospitals"),
        ("F10", "high", 170.0, "Government - State", "Acute Care Hospitals"),
        ("F11", "low", 85.0, "Government - Local", "Critical Access Hospitals"),
        ("F12", "medium", 115.0, "Government - Local", "Critical Access Hospitals"),
    ]
    for fid, edv, op18b, so_huu, loai in du_lieu_bv:
        dong_list.append(
            {
                "Facility ID": fid,
                "Measure ID": "EDV",
                "Score": edv,
                "Score_so": float("nan"),
                "Hospital Ownership": so_huu,
                "Hospital Type": loai,
            }
        )
        dong_list.append(
            {
                "Facility ID": fid,
                "Measure ID": "OP_18b",
                "Score": str(op18b),
                "Score_so": op18b,
                "Hospital Ownership": so_huu,
                "Hospital Type": loai,
            }
        )
    return pd.DataFrame(dong_list)


def test_tong_hop_theo_edv_va_thu_tu() -> None:
    """Kiem tra tong_hop sap xep dung thu tu EDV va tinh chinh xac trung vi, IQR."""
    df = _tao_du_lieu_ed_gia_lap()

    kq = tong_hop(df, theo=["EDV"])
    assert kq["EDV"].tolist() == ["low", "medium", "high", "very high"]
    assert kq.loc[kq["EDV"] == "low", "so_benh_vien"].iloc[0] == 5
    assert kq.loc[kq["EDV"] == "low", "trung_vi"].iloc[0] == 100.0
    assert kq.loc[kq["EDV"] == "very high", "trung_vi"].iloc[0] == 170.0
    assert "iqr" in kq.columns
    assert "p90" in kq.columns
    assert "ty_le_vuot_nguong" in kq.columns


def test_tong_hop_theo_nhieu_cot_va_bang_rong() -> None:
    """Kiem tra tong_hop theo (Hospital Ownership, EDV) va xu ly bang dang rong."""
    df_dai = _tao_du_lieu_ed_gia_lap()
    kq_dai = tong_hop(df_dai, theo=["Hospital Ownership", "EDV"])
    assert len(kq_dai) >= 4

    df_rong = pd.DataFrame(
        {
            "Facility ID": ["A1", "A2"],
            "EDV": ["low", "very high"],
            "OP_18b": [80.0, 140.0],
            "Hospital Ownership": ["Nhom X", "Nhom X"],
            "Hospital Type": ["Loai Y", "Loai Y"],
        }
    )
    kq_rong = tong_hop(df_rong, theo=["EDV"])
    assert kq_rong["trung_vi"].tolist() == [80.0, 140.0]


def test_tong_hop_bang_rong_va_cot_khong_ton_tai() -> None:
    """Kiem tra cac ngoai le khi df rong, theo rong, hoac cot khong ton tai."""
    with pytest.raises(BangRongError):
        tong_hop(pd.DataFrame(), theo=["EDV"])

    df = _tao_du_lieu_ed_gia_lap()
    with pytest.raises(ValueError):
        tong_hop(df, theo=[])

    with pytest.raises(ThieuCotError):
        tong_hop(df, theo=["Cot Khong Ton Tai"])


def test_tra_loi_cau_hoi_khong_hardcode() -> None:
    """Kiem tra tra_loi_cau_hoi tinh dong chinh xac tren du lieu gia lap bat ky."""
    pt = PhanTichBenhVien(CauHinh.tu_tep_yaml())
    df = _tao_du_lieu_ed_gia_lap()

    ans = pt.tra_loi_cau_hoi(df)
    assert len(pt) == 12
    assert "PhanTichBenhVien" in repr(pt)

    tong_quan = ans["tong_quan"]
    assert isinstance(tong_quan, dict)
    assert tong_quan["tong_benh_vien_hop_le"] == 12
    assert tong_quan["trung_vi_low"] == 100.0
    assert tong_quan["trung_vi_very_high"] == 170.0
    assert tong_quan["tang_phut_low_len_very_high"] == 70.0
    assert "p90_low" in tong_quan
    assert "p90_very_high" in tong_quan
    assert "ty_le_vuot_nguong_low" in tong_quan
    assert "ty_le_vuot_nguong_very_high" in tong_quan
    assert tong_quan["nguong_cho_cao_phut"] == 180.0

    so_huu = ans["theo_so_huu"]
    assert isinstance(so_huu, dict)
    assert all("du_mau_so_sanh" in m for m in so_huu["nhom_chi_tiet"])
    diem_nhan = so_huu["diem_nhan"]
    assert diem_nhan["nhom_tang_it_nhat"]["nhom"] == "Proprietary"
    assert diem_nhan["nhom_tang_it_nhat"]["tang_phut"] == 20.0
    assert diem_nhan["nhom_tang_nhieu_nhat"]["nhom"] == "Government - State"
    assert diem_nhan["nhom_tang_nhieu_nhat"]["tang_phut"] == 125.0

    loai_hinh = ans["theo_loai_hinh"]
    assert isinstance(loai_hinh, dict)
    assert (
        "Critical Access Hospitals"
        in loai_hinh["diem_nhan"]["nhom_khong_co_qua_tai_cao"]
    )
    assert isinstance(ans["tom_tat_ket_luan"], str)
    assert len(ans["tom_tat_ket_luan"]) > 20


def test_tra_loi_cau_hoi_tren_du_lieu_mau_va_ca_bien() -> None:
    """Kiem tra tra_loi_cau_hoi tren du_lieu_mau va ca bien thieu cot bat buoc."""
    df_sach = lam_sach(nap_du_lieu(THU_MUC_DU_LIEU_MAU))
    ans = tra_loi_cau_hoi(df_sach)
    assert ans["tong_quan"]["tong_benh_vien_hop_le"] == 5
    assert ans["tong_quan"]["trung_vi_low"] == 105.0
    assert ans["tong_quan"]["trung_vi_very_high"] == 175.0
    assert ans["tong_quan"]["tang_phut_low_len_very_high"] == 70.0

    with pytest.raises(ThieuCotError):
        tra_loi_cau_hoi(pd.DataFrame({"Facility ID": ["01"], "State": ["CA"]}))

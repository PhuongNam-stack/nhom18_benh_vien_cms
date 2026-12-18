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

def test_nap_du_lieu_ke_thua_bo_nap_va_dac_biet(tmp_path: Path) -> None:
    """Kiem tra tinh ke thua BoNapCoSo, __repr__, __eq__ va @property."""
    tep_cs = tmp_path / "tam.csv"
    _tao_bang_chi_so_mau().to_csv(tep_cs, index=False, encoding = "utf-8")

    bo_nap_1 = BoNapBangChiSo(tep_cs)
    bo_nap_2 = BoNapBangChiSo(tep_cs)

    assert isinstance(bo_nap_1, BoNapCoSo)
    assert bo_nap_1.duong_dan == tep_cs
    assert bo_nap_1 == bo_nap_2
    assert "BoNapBangChiSo" in repr(bo_nap_1)

def test_nap_du_lieu_khu_trung_khoa_phai_khong_nhan_ban_dong(tmp_path: Path) -> None:
    """Kiem tra left merge khong nhan ban dong du bang phai trung Facility ID."""
    tep_cs = tmp_path / "Timely_and_Effective_Care-Hospital.csv"
    tep_bv = tmp_path / "Hospital_General_Information.csv"

    df_cs = _tao_bang_chi_so_mau()
    df_bv = _tao_bang_benh_vien_mau()
    df_cs.to_csv(tep_cs, index=False, encoding = "utf-8")
    df_bv.to_csv(tep_bv, index=False, encoding = "utf-8")

    bo_hop_nhat = BoHopNhatDuLieu(BoNapBangChiSo(tep_cs),BoNapThongTinBenhVien(tep_bv))

    assert len(bo_hop_nhat) == 0
    assert bool(bo_hop_nhat) is True
    
    df_hop = bo_hop_nhat.hop_nhat()

    assert len(df_hop) == len(df_cs)
    assert len(bo_hop_nhat) == len(df_cs)
    assert bo_hop_nhat.so_dong_khong_khop == 1
    assert "Hospital Ownership" in df_hop.columns
    assert "Facility Name_x" not in df_hop.columns
    assert df_hop.loc[df_hop["Facility ID"] == "010003", "Hospital Type"].isna().all()
    assert "BoHopNhatDuLieu" in repr(bo_hop_nhat)

def test_bo_nap_co_so_truu_tuong_va_cau_hinh_dac_biet(tmp_path: Path) -> None:
    """Kiem tra BoNapCoSo khong the khoi tao truc tiep, @kiem_cot va CauHinh."""
    tep = tmp_path / "tam.csv"
    tep.write_text("Facility ID\n01\n", encoding="utf-8")

    with pytest.raises(TypeError):
        BoNapCoSo(tep) 

    ch = CauHinh.tu_tep_yaml()
    assert "phan_tich" in ch
    assert ch["phan_tich"]["ma_edv"] == "EDV"
    assert ch.nguong_cho_cao_phut == 180.0
    assert ch.nguong_mau_toi_thieu >= 1
    assert "CauHinh(" in repr(ch)
    assert ch != "khong_phai_cau_hinh"

    with pytest.raises(KeyError):
        _ = ch["khoa_khong_ton_tai"]

    with pytest.raises(LoiCauHinhError):
        CauHinh({})

    @kiem_cot("Facility ID", "Score")
    def ham_kiem_thu(df: pd.DataFrame) -> int:
        """Docstring goc."""
        return len(df)

    assert ham_kiem_thu.__name__ == "ham_kiem_thu"
    assert ham_kiem_thu(pd.DataFrame({"Facility ID": ["01"], "Score": ["120"]})) == 1
    with pytest.raises(ThieuCotError):
        ham_kiem_thu(pd.DataFrame({"Facility ID": ["01"]}))

def test_nap_du_lieu_tu_thu_muc_du_lieu_mau() -> None:
    """Kiem tra nap_du_lieu tu thu muc du_lieu_mau khong can tep trong data/."""
    cac_tep_truoc = set(THU_MUC_DU_LIEU_MAU.iterdir())
    df_hop = nap_du_lieu(THU_MUC_DU_LIEU_MAU)

    assert len(df_hop) == 14
    assert "Hospital Ownership" in df_hop.columns
    assert "Hospital Type" in df_hop.columns
    assert set(THU_MUC_DU_LIEU_MAU.iterdir()) == cac_tep_truoc

def test_nap_du_lieu_mot_tep_csv_don_le(tmp_path: Path) -> None:
    """Kiem tra nap_du_lieu hoat dong voi 1 tep CSV don le."""
    tep = tmp_path / "tam.csv"
    df_mau = _tao_bang_chi_so_mau()
    df_mau.to_csv(tep, index=False, encoding="utf-8")

    df_doc = nap_du_lieu(tep)
    assert len(df_doc) == len(df_mau)
    assert list(df_doc.columns) == list(df_mau.columns)

def test_nap_du_lieu_bang_rong(tmp_path: Path) -> None:
    """Kiem tra phat sinh BangRongError khi tep CSV khong co dong nao."""
    tep_rong = tmp_path / "tam.csv"
    pd.DataFrame(columns=["Facility ID", "Condition", "Measure ID", "Score"]).to_csv(
        tep_rong, index=False, encoding="utf-8"
    )

    with pytest.raises(BangRongError) as exc_info:
        nap_du_lieu(tep_rong)
    assert isinstance(exc_info.value, LoiDuLieuBenhVienError)


def test_nap_du_lieu_thieu_cot(tmp_path: Path) -> None:
    """Kiem tra phat sinh ThieuCotError khi thieu cot bat buoc."""
    tep_thieu = tmp_path / "tam.csv"
    pd.DataFrame({"Facility ID": ["010001"], "Score": ["120"]}).to_csv(
        tep_thieu, index=False, encoding="utf-8"
    )

    with pytest.raises(ThieuCotError):
        BoNapBangChiSo(tep_thieu).doc_du_lieu()


def test_nap_du_lieu_cot_toan_thieu(tmp_path: Path) -> None:
    """Kiem tra phat sinh CotToanThieuError khi cot bat buoc toan NaN."""
    tep_nan = tmp_path / "toan_nan.csv"
    pd.DataFrame(
        {
            "Facility ID": ["010001", "010002"],
            "Condition": ["ED", "ED"],
            "Measure ID": ["OP_18b", "OP_18b"],
            "Score": [None, None],
        }
    ).to_csv(tep_nan, index=False, encoding="utf-8")

    with pytest.raises(CotToanThieuError):
        BoNapBangChiSo(tep_nan).doc_du_lieu()


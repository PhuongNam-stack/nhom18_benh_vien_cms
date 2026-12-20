"""Diem vao duy nhat cua chuong trinh phan tich du lieu benh vien CMS."""

from __future__ import annotations

import argparse
import json
import logging
import platform
import random
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

GOC_DU_AN = Path(__file__).resolve().parent
THU_MUC_SRC = GOC_DU_AN / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from phan_tich_benh_vien.bieu_do import BoVeBieuDo
from phan_tich_benh_vien.cau_hinh import CauHinh
from phan_tich_benh_vien.lam_sach import BoLamSachYTe
from phan_tich_benh_vien.lop_co_so import (
    LoiDuLieuBenhVienError,
    TepKhongTonTaiError,
)
from phan_tich_benh_vien.nap import BoHopNhatDuLieu
from phan_tich_benh_vien.phan_tich import PhanTichBenhVien


CAC_GIAI_DOAN = ("nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca")


def _tao_bo_phan_tich_tham_so() -> argparse.ArgumentParser:
    """Tao trinh phan tich tham so dong lenh bang argparse.

    Tham so:
        Khong co.

    Tra ve:
        Doi tuong ArgumentParser voi --giai-doan va --cau-hinh.

    Ngoai le:
        Khong phat sinh ngoai le.
    """
    parser = argparse.ArgumentParser(
        description="Chuong trinh phan tich thoi gian cho khoa cap cuu CMS (Nhom 18)."
    )
    parser.add_argument(
        "--giai-doan",
        choices=CAC_GIAI_DOAN,
        default="tat-ca",
        help="Chon giai doan chay: nap, lam-sach, phan-tich, bieu-do hoac tat-ca.",
    )
    parser.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Duong dan tep cau hinh YAML (mac dinh: cau_hinh.yaml).",
    )
    return parser


def _thiet_lap_nhat_ky(tep_nhat_ky: Path, che_do_ghi: str) -> logging.Logger:
    """Thiet lap logger chi ghi vao tep ket_qua/nhat_ky.log.

    Tham so:
        tep_nhat_ky: Duong dan tep log.
        che_do_ghi: 'w' cho tat-ca, 'a' cho tung giai doan le.

    Tra ve:
        Doi tuong Logger da cau hinh.

    Ngoai le:
        Khong phat sinh ngoai le.
    """
    tep_nhat_ky.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("pipeline_benh_vien")
    logger.setLevel(logging.INFO)
    for handler in logger.handlers:
        handler.close()
    logger.handlers.clear()
    logger.propagate = False

    dinh_dang = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    bo_ghi_tep = logging.FileHandler(tep_nhat_ky, mode=che_do_ghi, encoding="utf-8")
    bo_ghi_tep.setFormatter(dinh_dang)
    logger.addHandler(bo_ghi_tep)
    return logger


def _chuyen_duong_dan_tuong_doi(duong_dan: Path, goc: Path) -> str:
    """Chuyen Path thanh chuoi duong dan tuong doi tinh tu goc du an.

    Tham so:
        duong_dan: Duong dan tep hoac thu muc can chuyen doi.
        goc: Thu muc goc dung lam moc tinh duong dan tuong doi.

    Tra ve:
        Chuoi duong dan tuong doi dang POSIX; neu khong nam trong goc thi tra ve
        duong dan goc dang POSIX.

    Ngoai le:
        Khong phat sinh ngoai le.
    """
    try:
        return duong_dan.resolve().relative_to(goc.resolve()).as_posix()
    except ValueError:
        return duong_dan.as_posix()


def _xay_dung_ket_qua_tom_tat(bao_cao: dict[str, Any]) -> dict[str, Any]:
    """Trich xuat cac khoa vo huong va chuoi tra loi cau hoi cho tom_tat.json.

    Tham so:
        bao_cao: Tu dien ket qua phan tich tra ve tu PhanTichBenhVien.tra_loi_cau_hoi.

    Tra ve:
        Tu dien chi so tong hop va nhan dinh da chuan hoa de ghi vao tom_tat.json.

    Ngoai le:
        KeyError: Neu bao_cao thieu cac khoa bat buoc trong cau truc tong hop.
    """
    tong_quan = bao_cao["tong_quan"]
    so_huu_dn = bao_cao["theo_so_huu"]["diem_nhan"]
    loai_hinh_ct = bao_cao["theo_loai_hinh"]["nhom_chi_tiet"]
    loai_hinh_dn = bao_cao["theo_loai_hinh"]["diem_nhan"]

    ket_qua: dict[str, Any] = {
        "so_benh_vien_hop_le": tong_quan["tong_benh_vien_hop_le"],
        "trung_vi_low_phut": tong_quan["trung_vi_low"],
        "trung_vi_very_high_phut": tong_quan["trung_vi_very_high"],
        "tang_low_len_very_high_phut": tong_quan["tang_phut_low_len_very_high"],
        "tang_phan_tram": tong_quan["tang_phan_tram_low_len_very_high"],
        "iqr_low_phut": tong_quan["iqr_low"],
        "iqr_very_high_phut": tong_quan["iqr_very_high"],
        "p90_low_phut": tong_quan["p90_low"],
        "p90_very_high_phut": tong_quan["p90_very_high"],
        "ty_le_vuot_180p_low": tong_quan["ty_le_vuot_nguong_low"],
        "ty_le_vuot_180p_very_high": tong_quan["ty_le_vuot_nguong_very_high"],
    }

    if "nhom_tang_it_nhat" in so_huu_dn:
        ket_qua["so_huu_tang_it_nhat"] = so_huu_dn["nhom_tang_it_nhat"]["nhom"]
        ket_qua["so_huu_tang_it_nhat_phut"] = so_huu_dn["nhom_tang_it_nhat"][
            "tang_phut"
        ]
    if "nhom_tang_nhieu_nhat" in so_huu_dn:
        ket_qua["so_huu_tang_nhieu_nhat"] = so_huu_dn["nhom_tang_nhieu_nhat"]["nhom"]
        ket_qua["so_huu_tang_nhieu_nhat_phut"] = so_huu_dn["nhom_tang_nhieu_nhat"][
            "tang_phut"
        ]
    if "kiem_soat_tot_nhat_very_high" in so_huu_dn:
        tot = so_huu_dn["kiem_soat_tot_nhat_very_high"]
        ket_qua["so_huu_kiem_soat_tot_nhat_very_high"] = tot["nhom"]
        ket_qua["so_huu_kiem_soat_tot_nhat_trung_vi_phut"] = tot["trung_vi"]
        ket_qua["so_huu_kiem_soat_tot_nhat_iqr_phut"] = tot["iqr"]

    ket_qua["loai_hinh_khong_co_qua_tai_cao"] = ", ".join(
        loai_hinh_dn.get("nhom_khong_co_qua_tai_cao", [])
    )
    for muc in loai_hinh_ct:
        if muc["nhom"] == "Acute Care Hospitals":
            ket_qua["acute_care_tang_phut"] = muc["tang_phut_low_len_very_high"]
            ket_qua["acute_care_trung_vi_very_high_phut"] = muc[
                "trung_vi_o_qua_tai_cao_nhat"
            ]
        elif muc["nhom"] == "Critical Access Hospitals":
            ket_qua["critical_access_so_benh_vien"] = muc["tong_benh_vien"]
            ket_qua["critical_access_trung_vi_low_phut"] = muc["trung_vi_theo_edv"].get(
                "low"
            )

    ket_qua["tom_tat_ket_luan"] = bao_cao["tom_tat_ket_luan"]
    return ket_qua


class QuyTrinhDuAn:
    """Lop dieu phoi quy trinh xu ly du lieu mot chieu bang quan he chua.

    Ket hop CauHinh, BoLamSachYTe, PhanTichBenhVien, BoVeBieuDo va Logger
    de thuc thi tung giai doan hoac toan bo pipeline tai lap.
    """

    def __init__(
        self,
        cau_hinh: CauHinh,
        logger: logging.Logger | None = None,
        goc_du_an: Path | None = None,
    ) -> None:
        """Khoi tao quy trinh dieu phoi du an tu doi tuong CauHinh.

        Tham so:
            cau_hinh: Doi tuong CauHinh da nap tu cau_hinh.yaml.
            logger: Doi tuong Logger ghi nhat ky; neu None se tu dong tao.
            goc_du_an: Thu muc goc de tinh duong dan tuong doi khi xuat JSON.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        self._cau_hinh: CauHinh = cau_hinh
        self._bo_lam_sach: BoLamSachYTe = BoLamSachYTe(cau_hinh)
        self._bo_phan_tich: PhanTichBenhVien = PhanTichBenhVien(cau_hinh)
        self._bo_ve: BoVeBieuDo = BoVeBieuDo(cau_hinh)
        self._goc_du_an: Path = (
            goc_du_an if goc_du_an is not None else cau_hinh.giai_quyet_duong_dan(".")
        )
        if logger is None:
            muc_ra = cau_hinh.lay_muc("dau_ra")
            tep_log = cau_hinh.giai_quyet_duong_dan(
                muc_ra.get("tep_nhat_ky", "ket_qua/nhat_ky.log")
            )
            self._logger: logging.Logger = _thiet_lap_nhat_ky(tep_log, che_do_ghi="a")
        else:
            self._logger = logger
        self._thoi_gian_bat_dau: float = time.perf_counter()

    @property
    def cau_hinh(self) -> CauHinh:
        """Tra ve doi tuong CauHinh dang dieu phoi.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong CauHinh cua quy trinh du an.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return self._cau_hinh

    def chay_nap(self) -> pd.DataFrame:
        """Thuc thi giai doan nap va hop nhat du lieu tho.

        Tham so:
            Khong co.

        Tra ve:
            DataFrame da hop nhat tu 2 nguon CSV va luu xuong data/interim/.

        Ngoai le:
            TepKhongTonTaiError, LoiDuLieuBenhVienError: Neu nguon khong hop le.
        """
        t0 = time.perf_counter()
        bat_dau = datetime.now().isoformat(timespec="seconds")
        muc_dl = self._cau_hinh.lay_muc("du_lieu")
        thu_muc_goc = self._cau_hinh.giai_quyet_duong_dan(
            muc_dl.get("thu_muc_goc", "data/raw")
        )
        tep_hop_nhat = self._cau_hinh.giai_quyet_duong_dan(
            muc_dl.get("tep_hop_nhat", "data/interim/du_lieu_hop_nhat.csv")
        )

        self._logger.info(
            "[nap] Bat dau giai doan nap | thu_muc=%s",
            _chuyen_duong_dan_tuong_doi(thu_muc_goc, self._goc_du_an),
        )

        bo_hop_nhat = BoHopNhatDuLieu.tu_thu_muc(thu_muc_goc, cau_hinh=self._cau_hinh)
        self._logger.info(
            "[nap] Nhan dien nguon CSV: bang_chi_so=%s | bang_benh_vien=%s",
            _chuyen_duong_dan_tuong_doi(
                bo_hop_nhat.bo_nap_chi_so.duong_dan, self._goc_du_an
            ),
            _chuyen_duong_dan_tuong_doi(
                bo_hop_nhat.bo_nap_bang_benh_vien.duong_dan, self._goc_du_an
            ),
        )

        df_tho = bo_hop_nhat.hop_nhat()
        so_bv_tho = (
            int(df_tho[self._cau_hinh.khoa_ghep].nunique())
            if self._cau_hinh.khoa_ghep in df_tho.columns
            else 0
        )
        self._logger.info(
            "[nap] Doc & left-merge theo '%s': %d dong, %d cot, "
            "%d benh vien, khong_khop=%d",
            self._cau_hinh.khoa_ghep,
            len(df_tho),
            df_tho.shape[1],
            so_bv_tho,
            bo_hop_nhat.so_dong_khong_khop,
        )

        tep_hop_nhat.parent.mkdir(parents=True, exist_ok=True)
        df_tho.to_csv(tep_hop_nhat, index=False)
        self._logger.info(
            "[nap] Luu tep trung gian: %s",
            _chuyen_duong_dan_tuong_doi(tep_hop_nhat, self._goc_du_an),
        )

        self._logger.info(
            "[nap] Hoan thanh | bat_dau=%s | dong_vao=%d | dong_ra=%d | "
            "dong_bi_loai=0 | khong_khop=%d | ly_do=left merge theo '%s' da khu "
            "trung khoa phai | thoi_gian=%.2fs",
            bat_dau,
            len(df_tho),
            len(df_tho),
            bo_hop_nhat.so_dong_khong_khop,
            self._cau_hinh.khoa_ghep,
            time.perf_counter() - t0,
        )
        sys.stdout.write("[xong] nap\n")
        return df_tho

    def chay_lam_sach(
        self,
        df_tho: pd.DataFrame | None = None,
    ) -> tuple[pd.DataFrame, dict[str, int], int]:
        """Thuc thi giai doan lam sach du lieu va thong ke khuyet tat.

        Tham so:
            df_tho: DataFrame tho truyen truc tiep; neu None se doc tu tep interim.

        Tra ve:
            Bo ba (df_sach, thong_ke_lam_sach, so_dong_tho).

        Ngoai le:
            TepKhongTonTaiError, LoiDuLieuBenhVienError: Neu thieu tep hoac bang rong.
        """
        t0 = time.perf_counter()
        bat_dau = datetime.now().isoformat(timespec="seconds")
        muc_dl = self._cau_hinh.lay_muc("du_lieu")
        tep_hop_nhat = self._cau_hinh.giai_quyet_duong_dan(
            muc_dl.get("tep_hop_nhat", "data/interim/du_lieu_hop_nhat.csv")
        )
        tep_sach = self._cau_hinh.giai_quyet_duong_dan(
            muc_dl.get("tep_sach", "data/processed/du_lieu_sach.csv")
        )
        tep_ed = self._cau_hinh.giai_quyet_duong_dan(
            muc_dl.get("tep_ed_benh_vien", "data/processed/du_lieu_ed_benh_vien.csv")
        )

        self._logger.info("[lam-sach] Bat dau giai doan lam-sach")

        if df_tho is None:
            if not tep_hop_nhat.is_file():
                raise TepKhongTonTaiError(
                    f"Khong tim thay tep trung gian '{tep_hop_nhat}'. "
                    "Hay chay --giai-doan nap truoc."
                )
            df_tho = pd.read_csv(tep_hop_nhat, dtype=str, keep_default_na=True)
            nguon_vao = _chuyen_duong_dan_tuong_doi(tep_hop_nhat, self._goc_du_an)
        else:
            nguon_vao = "bo_nho_tu_giai_doan_nap"

        self._logger.info(
            "[lam-sach] Nhan du lieu tho: %d dong, %d cot (nguon=%s)",
            len(df_tho),
            df_tho.shape[1],
            nguon_vao,
        )

        df_sach = self._bo_lam_sach.lam_sach(df_tho)
        thong_ke_ls = self._bo_lam_sach.thong_ke_lam_sach(df_tho, df_sach)
        self._logger.info(
            "[lam-sach] Lam sach & chuan hoa: gia_tri_thieu=%d | "
            "ban_ghi_trung=%d | kieu_sai=%d | danh_muc_chuan_hoa=%d",
            thong_ke_ls["gia_tri_thieu"],
            thong_ke_ls["ban_ghi_trung"],
            thong_ke_ls["kieu_sai"],
            thong_ke_ls["danh_muc_chuan_hoa"],
        )

        tep_sach.parent.mkdir(parents=True, exist_ok=True)
        df_sach.to_csv(tep_sach, index=False)

        tep_tk_ls = tep_hop_nhat.parent / "thong_ke_lam_sach.json"
        tep_tk_ls.parent.mkdir(parents=True, exist_ok=True)
        with tep_tk_ls.open("w", encoding="utf-8") as tep_tk:
            json.dump(
                {"so_dong_tho": len(df_tho), "thong_ke_lam_sach": thong_ke_ls},
                tep_tk,
                ensure_ascii=False,
            )
        self._logger.info(
            "[lam-sach] Luu bang sach (%d dong, %d cot) tai %s",
            len(df_sach),
            df_sach.shape[1],
            _chuyen_duong_dan_tuong_doi(tep_sach, self._goc_du_an),
        )

        muc_pt = self._cau_hinh.lay_muc("phan_tich")
        muc_ls = self._cau_hinh.lay_muc("lam_sach")
        anh_xa_nhom = muc_ls.get("nhom_so_huu", {})
        bang_ed = self._bo_phan_tich.chuan_bi_bang_ed(
            df_sach,
            ma_edv=str(muc_pt.get("ma_edv", "EDV")),
            ma_cho_ed=str(muc_pt.get("ma_cho_ed", "OP_18b")),
            thu_tu_edv=self._cau_hinh.thu_tu_edv,
            khoa_ghep=self._cau_hinh.khoa_ghep,
            anh_xa_nhom_so_huu=(
                anh_xa_nhom if isinstance(anh_xa_nhom, dict) else None
            ),
        )
        bang_ed.to_csv(tep_ed, index=False)
        self._logger.info(
            "[lam-sach] Trich bang ED cap benh vien: %d benh vien -> %s",
            len(bang_ed),
            _chuyen_duong_dan_tuong_doi(tep_ed, self._goc_du_an),
        )

        so_bi_loai = max(0, len(df_tho) - len(df_sach))
        self._logger.info(
            "[lam-sach] Hoan thanh | bat_dau=%s | dong_vao=%d | dong_ra=%d | "
            "dong_bi_loai=%d | ly_do=thieu khoa chinh hoac trung (Facility ID, "
            "Measure ID) | thoi_gian=%.2fs",
            bat_dau,
            len(df_tho),
            len(df_sach),
            so_bi_loai,
            time.perf_counter() - t0,
        )
        sys.stdout.write("[xong] lam-sach\n")
        return df_sach, thong_ke_ls, len(df_tho)

    def _doc_df_sach_tu_tep(self) -> pd.DataFrame:
        """Doc tep du_lieu_sach.csv da luu tu giai doan lam sach."""
        muc_dl = self._cau_hinh.lay_muc("du_lieu")
        tep_sach = self._cau_hinh.giai_quyet_duong_dan(
            muc_dl.get("tep_sach", "data/processed/du_lieu_sach.csv")
        )
        if not tep_sach.is_file():
            raise TepKhongTonTaiError(
                f"Khong tim thay tep da lam sach '{tep_sach}'. "
                "Hay chay --giai-doan lam-sach truoc."
            )
        return pd.read_csv(
            tep_sach,
            dtype={self._cau_hinh.khoa_ghep: str, "ZIP Code": str, "Score": str},
            low_memory=False,
        )

    def chay_phan_tich(
        self,
        df_sach: pd.DataFrame | None = None,
        thong_ke_ls: dict[str, int] | None = None,
        so_dong_tho: int | None = None,
    ) -> tuple[pd.DataFrame, list[str]]:
        """Thuc thi giai doan tong hop bang CSV va cap nhat ket_qua/tom_tat.json.

        Tham so:
            df_sach: DataFrame da lam sach; neu None se doc tu tep processed.
            thong_ke_ls: Tu dien thong ke lam sach (4 khoa).
            so_dong_tho: So dong tho truoc lam sach.

        Tra ve:
            Cap (df_sach, danh_sach_duong_dan_bang).

        Ngoai le:
            TepKhongTonTaiError, LoiDuLieuBenhVienError: Neu thieu tep hoac bang rong.
        """
        t0 = time.perf_counter()
        bat_dau = datetime.now().isoformat(timespec="seconds")
        muc_dl = self._cau_hinh.lay_muc("du_lieu")
        muc_ra = self._cau_hinh.lay_muc("dau_ra")
        muc_da = self._cau_hinh.lay_muc("du_an")

        tep_hop_nhat = self._cau_hinh.giai_quyet_duong_dan(
            muc_dl.get("tep_hop_nhat", "data/interim/du_lieu_hop_nhat.csv")
        )
        thu_muc_bang = self._cau_hinh.giai_quyet_duong_dan(
            muc_ra.get("thu_muc_bang", "ket_qua/bang")
        )
        tep_tom_tat = self._cau_hinh.giai_quyet_duong_dan(
            muc_ra.get("tep_tom_tat", "ket_qua/tom_tat.json")
        )

        self._logger.info("[phan-tich] Bat dau giai doan phan-tich")

        if df_sach is None:
            df_sach = self._doc_df_sach_tu_tep()

        tep_tk_ls = tep_hop_nhat.parent / "thong_ke_lam_sach.json"
        if so_dong_tho is None or thong_ke_ls is None:
            if tep_tk_ls.is_file():
                with tep_tk_ls.open("r", encoding="utf-8") as tep_tk:
                    du_lieu_tk = json.load(tep_tk)
                so_dong_tho = int(du_lieu_tk["so_dong_tho"])
                thong_ke_ls = dict(du_lieu_tk["thong_ke_lam_sach"])
            elif tep_hop_nhat.is_file():
                df_tho_doc = pd.read_csv(tep_hop_nhat, dtype=str, keep_default_na=True)
                so_dong_tho = len(df_tho_doc)
                thong_ke_ls = self._bo_lam_sach.thong_ke_lam_sach(df_tho_doc, df_sach)
            else:
                so_dong_tho = len(df_sach)
                thong_ke_ls = {
                    "gia_tri_thieu": 0,
                    "ban_ghi_trung": 0,
                    "kieu_sai": 0,
                    "danh_muc_chuan_hoa": 0,
                }

        thu_muc_bang.mkdir(parents=True, exist_ok=True)
        bang_edv = self._bo_phan_tich.tong_hop(df_sach, theo=["EDV"])
        bang_so_huu = self._bo_phan_tich.tong_hop(
            df_sach, theo=["Hospital Ownership", "EDV"]
        )
        bang_loai_hinh = self._bo_phan_tich.tong_hop(
            df_sach, theo=["Hospital Type", "EDV"]
        )

        tep_bang = [
            thu_muc_bang / "tong_hop_edv.csv",
            thu_muc_bang / "tong_hop_so_huu.csv",
            thu_muc_bang / "tong_hop_loai_hinh.csv",
        ]
        bang_edv.to_csv(tep_bang[0], index=False)
        bang_so_huu.to_csv(tep_bang[1], index=False)
        bang_loai_hinh.to_csv(tep_bang[2], index=False)

        ds_bang = [_chuyen_duong_dan_tuong_doi(p, self._goc_du_an) for p in tep_bang]
        self._logger.info(
            "[phan-tich] Xuat 3 bang CSV: %s (%d dong) | %s (%d dong) | "
            "%s (%d dong)",
            ds_bang[0],
            len(bang_edv),
            ds_bang[1],
            len(bang_so_huu),
            ds_bang[2],
            len(bang_loai_hinh),
        )

        bao_cao = self._bo_phan_tich.tra_loi_cau_hoi(df_sach)
        tq = bao_cao["tong_quan"]
        so_bv_hop_le = int(tq["tong_benh_vien_hop_le"])
        so_bv_tong = (
            int(df_sach[self._cau_hinh.khoa_ghep].nunique())
            if self._cau_hinh.khoa_ghep in df_sach.columns
            else len(df_sach)
        )
        so_bv_loai = max(0, so_bv_tong - so_bv_hop_le)
        self._logger.info(
            "[phan-tich] Tra loi cau hoi: %d/%d benh vien hop le | "
            "trung_vi low=%sp -> very high=%sp (tang +%sp, +%s%%)",
            so_bv_hop_le,
            so_bv_tong,
            tq["trung_vi_low"],
            tq["trung_vi_very_high"],
            tq["tang_phut_low_len_very_high"],
            tq["tang_phan_tram_low_len_very_high"],
        )

        thu_muc_hinh = self._cau_hinh.giai_quyet_duong_dan(
            muc_ra.get("thu_muc_hinh", "ket_qua/hinh")
        )
        ds_hinh_hien_co = (
            [
                _chuyen_duong_dan_tuong_doi(p, self._goc_du_an)
                for p in sorted(thu_muc_hinh.glob("*.png"))
            ]
            if thu_muc_hinh.is_dir()
            else []
        )

        tom_tat: dict[str, Any] = {
            "nhom": str(muc_da.get("nhom", "18")),
            "thanh_vien": list(muc_da.get("thanh_vien", [])),
            "cau_hoi": str(muc_da.get("cau_hoi", "")),
            "nguon_du_lieu": list(muc_dl.get("nguon_du_lieu", [])),
            "so_dong_tho": int(so_dong_tho),
            "so_dong_sach": int(len(df_sach)),
            "thong_ke_lam_sach": thong_ke_ls,
            "ket_qua": _xay_dung_ket_qua_tom_tat(bao_cao),
            "hinh": ds_hinh_hien_co,
            "bang": ds_bang,
            "seed": self._cau_hinh.seed,
            "phien_ban_python": platform.python_version(),
            "thoi_gian_chay_giay": round(
                time.perf_counter() - self._thoi_gian_bat_dau, 2
            ),
        }

        tep_tom_tat.parent.mkdir(parents=True, exist_ok=True)
        with tep_tom_tat.open("w", encoding="utf-8") as tep_json:
            json.dump(tom_tat, tep_json, ensure_ascii=False, indent=2)
        self._logger.info(
            "[phan-tich] Ghi tep tom tat: %s",
            _chuyen_duong_dan_tuong_doi(tep_tom_tat, self._goc_du_an),
        )

        self._logger.info(
            "[phan-tich] Hoan thanh | bat_dau=%s | dong_vao=%d (benh_vien=%d) | "
            "dong_ra=%d | dong_bi_loai=%d | ly_do=benh vien khong co dong thoi "
            "EDV va OP_18b hop le | thoi_gian=%.2fs",
            bat_dau,
            len(df_sach),
            so_bv_tong,
            so_bv_hop_le,
            so_bv_loai,
            time.perf_counter() - t0,
        )
        sys.stdout.write("[xong] phan-tich\n")
        return df_sach, ds_bang

    def chay_bieu_do(self, df_sach: pd.DataFrame | None = None) -> list[Path]:
        """Thuc thi giai doan ve cac bieu do PNG va xuat/cap nhat ket_qua/tom_tat.json.

        Tham so:
            df_sach: DataFrame da lam sach; neu None se doc tu tep processed.

        Tra ve:
            Danh sach cac doi tuong Path toi cac tep PNG da tao.

        Ngoai le:
            TepKhongTonTaiError, LoiDuLieuBenhVienError: Neu thieu tep hoac bang rong.
        """
        t0 = time.perf_counter()
        bat_dau = datetime.now().isoformat(timespec="seconds")
        muc_dl = self._cau_hinh.lay_muc("du_lieu")
        muc_ra = self._cau_hinh.lay_muc("dau_ra")
        muc_da = self._cau_hinh.lay_muc("du_an")
        thu_muc_hinh = self._cau_hinh.giai_quyet_duong_dan(
            muc_ra.get("thu_muc_hinh", "ket_qua/hinh")
        )
        tep_tom_tat = self._cau_hinh.giai_quyet_duong_dan(
            muc_ra.get("tep_tom_tat", "ket_qua/tom_tat.json")
        )

        self._logger.info("[bieu-do] Bat dau giai doan bieu-do")

        if df_sach is None:
            df_sach = self._doc_df_sach_tu_tep()

        self._logger.info(
            "[bieu-do] Ve bieu do tu %d dong sach (dpi=%d)",
            len(df_sach),
            self._cau_hinh.dpi_bieu_do,
        )
        cac_hinh = self._bo_ve.ve_bieu_do(df_sach, thu_muc_hinh)
        ds_hinh = [_chuyen_duong_dan_tuong_doi(p, self._goc_du_an) for p in cac_hinh]
        for hinh in ds_hinh:
            self._logger.info("[bieu-do] Da luu hinh: %s", hinh)

        if tep_tom_tat.is_file():
            with tep_tom_tat.open("r", encoding="utf-8") as tep_doc:
                du_lieu_json: dict[str, Any] = json.load(tep_doc)
        else:
            du_lieu_json = {
                "nhom": str(muc_da.get("nhom", "18")),
                "thanh_vien": list(muc_da.get("thanh_vien", [])),
                "cau_hoi": str(muc_da.get("cau_hoi", "")),
                "nguon_du_lieu": list(muc_dl.get("nguon_du_lieu", [])),
                "so_dong_sach": int(len(df_sach)),
                "seed": self._cau_hinh.seed,
                "phien_ban_python": platform.python_version(),
            }

        du_lieu_json["hinh"] = ds_hinh
        du_lieu_json["thoi_gian_chay_giay"] = round(
            time.perf_counter() - self._thoi_gian_bat_dau, 2
        )
        tep_tom_tat.parent.mkdir(parents=True, exist_ok=True)
        with tep_tom_tat.open("w", encoding="utf-8") as tep_ghi:
            json.dump(du_lieu_json, tep_ghi, ensure_ascii=False, indent=2)
        self._logger.info(
            "[bieu-do] Cap nhat danh sach hinh vao %s",
            _chuyen_duong_dan_tuong_doi(tep_tom_tat, self._goc_du_an),
        )

        self._logger.info(
            "[bieu-do] Hoan thanh | bat_dau=%s | dong_vao=%d | dong_ra=%d bieu do "
            "PNG | dong_bi_loai=0 | ly_do=ve day du %d bieu do PNG o %d DPI | "
            "thoi_gian=%.2fs",
            bat_dau,
            len(df_sach),
            len(cac_hinh),
            len(cac_hinh),
            self._cau_hinh.dpi_bieu_do,
            time.perf_counter() - t0,
        )
        sys.stdout.write("[xong] bieu-do\n")
        return cac_hinh

    def chay(self, giai_doan: str = "tat-ca") -> int:
        """Dieu phoi chay mot giai doan don le hoac toan bo pipeline mot chieu.

        Tham so:
            giai_doan: Mot trong cac gia tri nap, lam-sach, phan-tich, bieu-do, tat-ca.

        Tra ve:
            Ma thoat 0 neu thanh cong, 2 neu giai doan khong hop le.

        Ngoai le:
            Chuyen tiep loi nghiep vu hoac I/O cho tang CLI xu ly an toan.
        """
        self._thoi_gian_bat_dau = time.perf_counter()
        if giai_doan == "nap":
            self.chay_nap()
        elif giai_doan == "lam-sach":
            self.chay_lam_sach()
        elif giai_doan == "phan-tich":
            self.chay_phan_tich()
        elif giai_doan == "bieu-do":
            self.chay_bieu_do()
        elif giai_doan == "tat-ca":
            df_tho = self.chay_nap()
            df_sach, thong_ke_ls, so_dong_tho = self.chay_lam_sach(df_tho=df_tho)
            self.chay_phan_tich(
                df_sach=df_sach,
                thong_ke_ls=thong_ke_ls,
                so_dong_tho=so_dong_tho,
            )
            self.chay_bieu_do(df_sach=df_sach)
        else:
            sys.stderr.write(f"Loi: Giai doan khong hop le '{giai_doan}'.\n")
            return 2
        return 0

    def __repr__(self) -> str:
        """Bieu dien chuoi chinh thuc cua doi tuong QuyTrinhDuAn.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta QuyTrinhDuAn va doi tuong cau hinh.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        ten_lop = type(self).__name__
        return f"{ten_lop}(cau_hinh={self._cau_hinh!r})"


def chay_pipeline(
    giai_doan: str = "tat-ca",
    duong_dan_cau_hinh: str | Path | None = None,
) -> int:
    """Thuc thi quy trinh xu ly du lieu theo giai doan duoc chon.

    Tham so:
        giai_doan: Mot trong cac gia tri nap, lam-sach, phan-tich, bieu-do, tat-ca.
        duong_dan_cau_hinh: Duong dan toi tep cau_hinh.yaml (mac dinh o goc du an).

    Tra ve:
        Ma thoat 0 neu thanh cong, khac 0 neu co loi.

    Ngoai le:
        Khong de ngoai le truy vet tran ra man hinh; ghi log va tra ma loi.
    """
    logger: logging.Logger | None = None
    try:
        duong_dan_cfg = (
            Path(duong_dan_cau_hinh)
            if duong_dan_cau_hinh is not None
            else GOC_DU_AN / "cau_hinh.yaml"
        )
        cau_hinh = CauHinh.tu_tep_yaml(duong_dan_cfg)
        random.seed(cau_hinh.seed)
        np.random.seed(cau_hinh.seed)

        muc_ra = cau_hinh.lay_muc("dau_ra")
        tep_nhat_ky = cau_hinh.giai_quyet_duong_dan(
            muc_ra.get("tep_nhat_ky", "ket_qua/nhat_ky.log")
        )
        logger = _thiet_lap_nhat_ky(
            tep_nhat_ky, che_do_ghi="w" if giai_doan == "tat-ca" else "a"
        )
        quy_trinh = QuyTrinhDuAn(
            cau_hinh=cau_hinh,
            logger=logger,
            goc_du_an=GOC_DU_AN,
        )
        return quy_trinh.chay(giai_doan=giai_doan)
    except (FileNotFoundError, LoiDuLieuBenhVienError, ValueError, OSError) as loi:
        if logger is not None:
            logger.error("Loi thuc thi giai doan '%s': %s", giai_doan, loi)
        sys.stderr.write(f"Loi thuc thi giai doan '{giai_doan}': {loi}\n")
        return 1


def main() -> int:
    """Ham chinh phan tich tham so dong lenh va chay chuong trinh.

    Tham so:
        Khong co.

    Tra ve:
        Ma thoat chuong trinh (0 neu thanh cong).

    Ngoai le:
        Khong phat sinh ngoai le ra ngoai.
    """
    bo_phan_tich = _tao_bo_phan_tich_tham_so()
    tham_so = bo_phan_tich.parse_args()
    return chay_pipeline(
        giai_doan=tham_so.giai_doan,
        duong_dan_cau_hinh=tham_so.cau_hinh,
    )


if __name__ == "__main__":
    raise SystemExit(main())
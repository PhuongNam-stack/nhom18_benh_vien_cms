"""Diem vao duy nhat cua chuong trinh phan tich du lieu benh vien CMS."""

from __future__ import annotations

import argparse
import logging
import sys
import time
from pathlib import Path

import pandas as pd

GOC_DU_AN = Path(__file__).resolve().parent
THU_MUC_SRC = GOC_DU_AN / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from phan_tich_benh_vien.bieu_do import BoVeBieuDo  # noqa: E402
from phan_tich_benh_vien.cau_hinh import CauHinh  # noqa: E402
from phan_tich_benh_vien.lam_sach import BoLamSachYTe  # noqa: E402
from phan_tich_benh_vien.phan_tich import PhanTichBenhVien  # noqa: E402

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
    """Chuyen Path thanh chuoi duong dan tuong doi tinh tu goc du an."""
    try:
        return duong_dan.resolve().relative_to(goc.resolve()).as_posix()
    except ValueError:
        return duong_dan.as_posix()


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
        """Tra ve doi tuong CauHinh dang dieu phoi."""
        return self._cau_hinh

    def _doc_df_sach_tu_tep(self) -> pd.DataFrame:
        """Doc tep du_lieu_sach.csv da luu tu giai doan lam sach."""
        muc_dl = self._cau_hinh.lay_muc("du_lieu")
        tep_sach = self._cau_hinh.giai_quyet_duong_dan(
            muc_dl.get("tep_sach", "data/processed/du_lieu_sach.csv")
        )
        if not tep_sach.is_file():
            raise FileNotFoundError(
                f"Khong tim thay tep da lam sach '{tep_sach}'. "
                "Hay chay --giai-doan lam-sach truoc."
            )
        return pd.read_csv(
            tep_sach,
            dtype={self._cau_hinh.khoa_ghep: str, "ZIP Code": str, "Score": str},
            low_memory=False,
        )

    def __repr__(self) -> str:
        """Bieu dien chuoi chinh thuc cua doi tuong QuyTrinhDuAn."""
        ten_lop = type(self).__name__
        return f"{ten_lop}(cau_hinh={self._cau_hinh!r})"
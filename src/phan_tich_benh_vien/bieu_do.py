"""Mo-dun truc quan hoa du lieu thoi gian cho khoa cap cuu ."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import pandas as pd
import seaborn as sns

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError
from .phan_tich import PhanTichBenhVien


class BoVeBieuDo:
    """Lop tao va xuat cac bieu do PNG do phan giai cao cho bai toan EDV va OP_18b.

    Ap dung quan he chua (composition) voi CauHinh de lay thu tu EDV, nguong cho cao
    va do phan giai DPI.
    """

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        self._cau_hinh: CauHinh = (
            cau_hinh if cau_hinh is not None else CauHinh.tu_tep_yaml()
        )
        self._phan_tich: PhanTichBenhVien = PhanTichBenhVien(self._cau_hinh)

    @property
    def cau_hinh(self) -> CauHinh:
        return self._cau_hinh

    @staticmethod
    def _thiet_lap_phong_cach() -> None:
        sns.set_theme(style="whitegrid", context="notebook")
        plt.rcParams["axes.edgecolor"] = "#CCCCCC"
        plt.rcParams["axes.linewidth"] = 0.8

    @staticmethod
    def _luu_hinh(fig: plt.Figure, duong_dan: Path, dpi: int) -> Path:
        fig.savefig(duong_dan, dpi=max(150, dpi), bbox_inches="tight")
        plt.close(fig)
        return duong_dan

    def ve_bieu_do(
        self,
        df: pd.DataFrame,
        thu_muc_ra: str | Path,
    ) -> list[Path]:
        if df.empty:
            raise BangRongError("Khong the ve bieu do tren DataFrame rong.")

        muc_pt = self._cau_hinh.lay_muc("phan_tich")
        ma_edv = str(muc_pt.get("ma_edv", "EDV"))
        ma_cho_ed = str(muc_pt.get("ma_cho_ed", "OP_18b"))
        thu_tu = self._cau_hinh.thu_tu_edv
        dpi = self._cau_hinh.dpi_bieu_do

        bang_ed = self._phan_tich.chuan_bi_bang_ed(
            df,
            ma_edv=ma_edv,
            ma_cho_ed=ma_cho_ed,
            thu_tu_edv=thu_tu,
            khoa_ghep=self._cau_hinh.khoa_ghep,
        )
        if bang_ed.empty:
            raise BangRongError("Khong co du lieu EDV va OP_18b hop le de ve bieu do.")

        thu_muc_dich = Path(thu_muc_ra)
        thu_muc_dich.mkdir(parents=True, exist_ok=True)
        self._thiet_lap_phong_cach()

        thu_tu_co_mat = [
            muc for muc in thu_tu if muc in set(bang_ed[ma_edv].astype(str).unique())
        ]

        danh_sach_tep = [
            self._ve_bieu_do_tong_quan_edv(
                bang_ed, thu_muc_dich, ma_edv, ma_cho_ed, thu_tu_co_mat, dpi
            ),
            self._ve_bieu_do_so_huu(
                bang_ed, thu_muc_dich, ma_edv, thu_tu_co_mat, dpi
            ),
            self._ve_bieu_do_loai_hinh(
                bang_ed, thu_muc_dich, ma_edv, ma_cho_ed, thu_tu_co_mat, dpi
            ),
            self._ve_heatmap_kiem_soat(
                bang_ed, thu_muc_dich, ma_edv, thu_tu_co_mat, dpi
            ),
        ]
        return danh_sach_tep

    def __repr__(self) -> str:
        ten_lop = type(self).__name__
        return f"{ten_lop}(dpi={self._cau_hinh.dpi_bieu_do})"


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    return BoVeBieuDo().ve_bieu_do(df, thu_muc_ra)

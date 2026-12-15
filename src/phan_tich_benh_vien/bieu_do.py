"""Mo-dun truc quan hoa du lieu thoi gian cho khoa cap cuu theo quy mo luu luong."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError


class BoVeBieuDo:
    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        self._cau_hinh: CauHinh = (
            cau_hinh if cau_hinh is not None else CauHinh.tu_tep_yaml()
        )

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

    @staticmethod
    def _chuan_hoa_ma_bv(series: pd.Series) -> pd.Series:
        s = series.astype(str).str.strip()
        return s.map(lambda x: x.lstrip("0") or "0" if x.isdigit() else x)

    @classmethod
    def _bo_sung_thong_tin_benh_vien(
        cls,
        df: pd.DataFrame,
        kg: str,
        df_benh_vien: pd.DataFrame | None = None,
    ) -> pd.DataFrame:
        if kg not in df.columns:
            return df

        phu_cols = ["Hospital Type", "Hospital Ownership", "State"]
        thieu_cot = [c for c in phu_cols if c not in df.columns]
        thieu_gia_tri = [
            c
            for c in phu_cols
            if c in df.columns
            and (
                df[c].isna().all()
                or df[c].dropna().astype(str).str.strip().eq("").all()
            )
        ]
        if not thieu_cot and not thieu_gia_tri:
            return df

        nguon = df_benh_vien
        if nguon is None:
            tep_mac_dinh = Path("data/raw/Hospital_General_Information.csv")
            if tep_mac_dinh.exists():
                nguon = pd.read_csv(tep_mac_dinh, dtype=str)

        if nguon is None or nguon.empty or kg not in nguon.columns:
            return df

        cot_can_lay = [c for c in phu_cols if c in nguon.columns]
        if not cot_can_lay:
            return df

        bang_phu = nguon[[kg, *cot_can_lay]].copy()
        bang_phu["_ma_bv_key"] = cls._chuan_hoa_ma_bv(bang_phu[kg])
        bang_phu = bang_phu.drop(columns=[kg]).drop_duplicates("_ma_bv_key")

        ket_qua = df.copy()
        ket_qua["_ma_bv_key"] = cls._chuan_hoa_ma_bv(ket_qua[kg])
        ket_qua = ket_qua.merge(
            bang_phu, on="_ma_bv_key", how="left", suffixes=("", "_bv")
        )

        for c in cot_can_lay:
            c_bv = f"{c}_bv"
            if c_bv in ket_qua.columns:
                if c in ket_qua.columns:
                    ket_qua[c] = ket_qua[c].fillna(ket_qua[c_bv])
                else:
                    ket_qua[c] = ket_qua[c_bv]
                ket_qua = ket_qua.drop(columns=[c_bv])

        return ket_qua.drop(columns=["_ma_bv_key"])

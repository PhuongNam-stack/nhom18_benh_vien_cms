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

    @staticmethod
    def _lay_bang(
        df: pd.DataFrame, edv: str, cho: str, kg: str
    ) -> pd.DataFrame:
        if "Measure ID" in df.columns and "Score" in df.columns:
            ed_df = df[df["Measure ID"].astype(str) == edv][[kg, "Score"]].rename(
                columns={"Score": edv}
            )
            col = "Score_so" if "Score_so" in df.columns else "Score"
            cho_df = df[df["Measure ID"].astype(str) == cho][[kg, col]].rename(
                columns={col: cho}
            )
            return ed_df.merge(cho_df, on=kg, how="inner")

        if {edv, cho}.issubset(df.columns):
            cols = [kg, edv, cho] if kg in df.columns else [edv, cho]
            return df[cols].copy()

        return pd.DataFrame()

    @classmethod
    def _chuan_bi_bang_ed(
        cls,
        df: pd.DataFrame,
        edv: str,
        cho: str,
        thu_tu: list[str],
        kg: str,
        df_benh_vien: pd.DataFrame | None = None,
    ) -> pd.DataFrame:
        if df.empty:
            return pd.DataFrame()

        df_day_du = cls._bo_sung_thong_tin_benh_vien(df, kg, df_benh_vien)
        bang = cls._lay_bang(df_day_du, edv, cho, kg)
        if bang.empty:
            return pd.DataFrame()

        bang[edv] = bang[edv].astype(str).str.strip()
        bang[cho] = pd.to_numeric(bang[cho], errors="coerce")
        bang = bang.dropna(subset=[edv, cho]).loc[lambda d: d[edv].isin(thu_tu)]

        phu_cols = [
            c
            for c in ("Hospital Type", "Hospital Ownership", "State")
            if c in df_day_du.columns
        ]
        if (
            not bang.empty
            and phu_cols
            and kg in df_day_du.columns
            and kg in bang.columns
        ):
            bang = bang.merge(
                df_day_du[[kg, *phu_cols]].drop_duplicates(kg),
                on=kg,
                how="left",
            )

        return bang

    @staticmethod
    def _tong_hop_nhom(
        bang: pd.DataFrame,
        nhom: list[str],
        cho: str,
        kg: str,
    ) -> pd.DataFrame:
        rows: list[dict[str, object]] = []
        for keys, grp in bang.groupby(nhom, observed=False):
            ks = keys if isinstance(keys, tuple) else (keys,)
            s = pd.to_numeric(grp[cho], errors="coerce").dropna()
            if not s.empty:
                rows.append(
                    {
                        **dict(zip(nhom, ks)),
                        "so_benh_vien": (
                            int(grp[kg].nunique()) if kg in grp.columns else len(s)
                        ),
                        "trung_vi": float(s.median()),
                        "iqr": float(s.quantile(0.75) - s.quantile(0.25)),
                    }
                )
        return pd.DataFrame(rows)

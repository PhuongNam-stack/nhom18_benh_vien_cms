"""Mô-đun trực quan hóa thời gian chờ khoa cấp cứu theo quy mô lưu lượng."""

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
    """Tạo và lưu 4 biểu đồ PNG phân tích thời gian chờ cấp cứu theo lưu lượng."""

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Khởi tạo bộ vẽ biểu đồ với cấu hình tùy chọn hoặc đọc từ YAML."""
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.tu_tep_yaml()

    @property
    def cau_hinh(self) -> CauHinh:
        """Trả về đối tượng cấu hình đang sử dụng."""
        return self._cau_hinh

    @staticmethod
    def _thiet_lap_phong_cach() -> None:
        """Thiết lập theme Seaborn và viền trục mặc định cho biểu đồ."""
        sns.set_theme(style="whitegrid", context="notebook")
        plt.rcParams["axes.edgecolor"] = "#CCCCCC"

    @staticmethod
    def _luu_hinh(fig: plt.Figure, duong_dan: Path, dpi: int) -> Path:
        """Lưu figure ra file PNG với DPI tối thiểu 150 và giải phóng bộ nhớ."""
        fig.savefig(duong_dan, dpi=max(150, dpi), bbox_inches="tight")
        plt.close(fig)
        return duong_dan

    @staticmethod
    def _lay_bang(df: pd.DataFrame, edv: str, cho: str, kg: str) -> pd.DataFrame:
        """Trích xuất bảng ghép quy mô lưu lượng và thời gian chờ từ bảng dữ liệu."""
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
            return df[[kg, edv, cho]].copy()

        return pd.DataFrame()

    @classmethod
    def _chuan_bi_bang_ed(
        cls,
        df: pd.DataFrame,
        edv: str,
        cho: str,
        thu_tu: list[str],
        kg: str,
    ) -> pd.DataFrame:
        """Làm sạch kiểu dữ liệu, lọc nhóm lưu lượng hợp lệ và ghép thuộc tính bệnh viện."""
        if df.empty:
            return pd.DataFrame()

        bang = cls._lay_bang(df, edv, cho, kg)
        if bang.empty:
            return pd.DataFrame()

        bang[edv] = bang[edv].astype(str).str.strip()
        bang[cho] = pd.to_numeric(bang[cho], errors="coerce")
        bang = bang.dropna(subset=[edv, cho]).loc[lambda d: d[edv].isin(thu_tu)]

        phu_cols = [
            c for c in ("Hospital Type", "Hospital Ownership", "State") if c in df.columns
        ]
        if not bang.empty and phu_cols:
            bang = bang.merge(df[[kg, *phu_cols]].drop_duplicates(kg), on=kg, how="left")

        return bang

    @staticmethod
    def _tong_hop_nhom(
        bang: pd.DataFrame,
        nhom: list[str],
        cho: str,
        kg: str,
    ) -> pd.DataFrame:
        """Tính số bệnh viện, trung vị và khoảng tứ phân vị (IQR) theo từng nhóm."""
        rows = []
        for keys, grp in bang.groupby(nhom, observed=False):
            ks = keys if isinstance(keys, tuple) else (keys,)
            s = pd.to_numeric(grp[cho], errors="coerce").dropna()
            if not s.empty:
                rows.append(
                    {
                        **dict(zip(nhom, ks)),
                        "so_benh_vien": int(grp[kg].nunique()) if kg in grp.columns else len(s),
                        "trung_vi": float(s.median()),
                        "iqr": float(s.quantile(0.75) - s.quantile(0.25)),
                    }
                )
        return pd.DataFrame(rows)

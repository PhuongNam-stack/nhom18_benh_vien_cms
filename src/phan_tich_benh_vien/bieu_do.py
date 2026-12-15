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
    def _thong_ke_nhom(series: pd.Series) -> tuple[int, float, float]:
        s = pd.to_numeric(series, errors="coerce").dropna()
        if s.empty:
            return 0, float("nan"), float("nan")
        return int(len(s)), float(s.median()), float(s.quantile(0.75) - s.quantile(0.25))

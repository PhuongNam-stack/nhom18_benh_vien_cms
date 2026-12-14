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

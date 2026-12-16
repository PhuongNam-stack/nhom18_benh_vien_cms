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

    def _ve_bieu_do_tong_quan_edv(
        self,
        bang_ed: pd.DataFrame,
        thu_muc_ra: Path,
        ma_edv: str,
        ma_cho_ed: str,
        thu_tu_co_mat: list[str],
        dpi: int,
    ) -> Path:
        """Ve bieu do phan phoi OP_18b theo tung muc luu luong EDV."""
        fig, ax = plt.subplots(figsize=(10.5, 6.2))
        nguong = self._cau_hinh.nguong_cho_cao_phut

        du_lieu_nhom = [
            bang_ed.loc[bang_ed[ma_edv].astype(str) == muc, ma_cho_ed]
            .dropna()
            .to_numpy(dtype="float64")
            for muc in thu_tu_co_mat
        ]
        vi_tri = list(range(len(thu_tu_co_mat)))
        bang_mau = sns.color_palette("YlOrRd", n_colors=max(1, len(thu_tu_co_mat)))

        bp = ax.boxplot(
            du_lieu_nhom,
            positions=vi_tri,
            widths=0.52,
            orientation="vertical",
            patch_artist=True,
            showfliers=True,
            flierprops={
                "marker": "o",
                "markersize": 2.5,
                "alpha": 0.35,
                "markerfacecolor": "#666666",
                "markeredgecolor": "none",
            },
            medianprops={"color": "#1D1D1D", "linewidth": 2.0},
            whiskerprops={"color": "#555555", "linewidth": 1.1},
            capprops={"color": "#555555", "linewidth": 1.1},
        )
        for hop, mau in zip(bp["boxes"], bang_mau):
            hop.set_facecolor(mau)
            hop.set_edgecolor("#444444")
            hop.set_linewidth(1.0)

        thong_ke = self._phan_tich.tong_hop(bang_ed, [ma_edv])
        trung_vi_theo_muc: dict[str, float] = {}
        y_max = float(bang_ed[ma_cho_ed].max())
        ax.set_ylim(bottom=0, top=max(y_max * 1.32, nguong * 1.18, 10.0))

        trung_vi_x: list[int] = []
        trung_vi_y: list[float] = []
        for idx, muc in enumerate(thu_tu_co_mat):
            dong = thong_ke[thong_ke[ma_edv] == muc]
            if dong.empty:
                continue
            tv = float(dong["trung_vi"].iloc[0])
            iqr_val = float(dong["iqr"].iloc[0])
            n_val = int(dong["so_benh_vien"].iloc[0])
            trung_vi_theo_muc[muc] = tv
            trung_vi_x.append(idx)
            trung_vi_y.append(tv)
            ax.text(
                idx,
                y_max * 1.01,
                f"n={n_val}\nMed={tv:.1f}\nIQR={iqr_val:.1f}",
                ha="center",
                va="bottom",
                fontsize=8.5,
                bbox={
                    "boxstyle": "round,pad=0.25",
                    "facecolor": "#FFF8E7",
                    "edgecolor": "#D6C49A",
                    "alpha": 0.92,
                },
            )

        if len(trung_vi_x) >= 2:
            ax.plot(
                trung_vi_x,
                trung_vi_y,
                color="#8B0000",
                marker="D",
                markersize=5.5,
                linewidth=2.0,
                label="Đường nối trung vị OP_18b",
                zorder=5,
            )

        ax.axhline(
            nguong,
            color="#2B6CB0",
            linestyle="--",
            linewidth=1.3,
            label=f"Ngưỡng chờ cao ({nguong:.0f} phút)",
        )

        if len(thu_tu_co_mat) >= 2:
            muc_dau = thu_tu_co_mat[0]
            muc_cuoi = thu_tu_co_mat[-1]
            if muc_dau in trung_vi_theo_muc and muc_cuoi in trung_vi_theo_muc:
                tv_dau = trung_vi_theo_muc[muc_dau]
                tv_cuoi = trung_vi_theo_muc[muc_cuoi]
                chenh = tv_cuoi - tv_dau
                phan_tram = (chenh / tv_dau * 100.0) if tv_dau > 0 else 0.0
                ax.text(
                    0.02,
                    0.94,
                    f"Mức tăng {muc_dau} -> {muc_cuoi}: "
                    f"{chenh:+.1f} phút ({phan_tram:+.1f}%)",
                    transform=ax.transAxes,
                    va="top",
                    fontsize=9.0,
                    fontweight="bold",
                    color="#7B1E1E",
                    bbox={
                        "boxstyle": "round,pad=0.3",
                        "facecolor": "#FDECEC",
                        "edgecolor": "#E0A0A0",
                    },
                )

        ax.set_xticks(vi_tri)
        ax.set_xticklabels(thu_tu_co_mat)
        ax.legend(loc="lower right", fontsize=8.5, framealpha=0.92)
        ax.set_title(
            "Phân bố thời gian chờ cấp cứu (OP_18b) theo quy mô lưu lượng (EDV)",
            fontsize=13,
            fontweight="bold",
            pad=14,
        )
        ax.set_xlabel("Quy mô lưu lượng khoa cấp cứu (EDV)", fontsize=11)
        ax.set_ylabel("Thời gian chờ trung vị OP_18b (phút)", fontsize=11)
        return self._luu_hinh(fig, thu_muc_ra / "01_thoi_gian_cho_theo_edv.png", dpi)
    def __repr__(self) -> str:
        ten_lop = type(self).__name__
        return f"{ten_lop}(dpi={self._cau_hinh.dpi_bieu_do})"


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    return BoVeBieuDo().ve_bieu_do(df, thu_muc_ra)

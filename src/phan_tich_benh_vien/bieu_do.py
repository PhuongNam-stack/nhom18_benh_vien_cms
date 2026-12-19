"""Mo-dun truc quan hoa du lieu thoi gian cho khoa cap cuu."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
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
        """Khoi tao bo ve bieu do voi doi tuong cau hinh.

        Tham so:
            cau_hinh: Doi tuong CauHinh; neu None se nap tu cau_hinh.yaml.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            TepKhongTonTaiError: Neu khong tim thay tep cau_hinh.yaml mac dinh.
        """
        self._cau_hinh: CauHinh = (
            cau_hinh if cau_hinh is not None else CauHinh.tu_tep_yaml()
        )
        self._phan_tich: PhanTichBenhVien = PhanTichBenhVien(self._cau_hinh)

    @property
    def cau_hinh(self) -> CauHinh:
        """Tra ve doi tuong CauHinh dang su dung.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong CauHinh cua bo ve bieu do.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return self._cau_hinh

    @staticmethod
    def _thiet_lap_phong_cach() -> None:
        """Ap dung phong cach chung cho cac bieu do de dam bao tinh tham my.

        Tham so:
            Khong co.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        sns.set_theme(style="whitegrid", context="notebook")
        plt.rcParams["axes.edgecolor"] = "#CCCCCC"
        plt.rcParams["axes.linewidth"] = 0.8

    @staticmethod
    def _luu_hinh(fig: plt.Figure, duong_dan: Path, dpi: int) -> Path:
        """Luu Figure thanh tep PNG va giai phong bo nho.

        Tham so:
            fig: Doi tuong matplotlib Figure can xuat.
            duong_dan: Duong dan tep PNG dich.
            dpi: Do phan giai muc tieu (tu dong nang toi thieu len 150).

        Tra ve:
            Duong dan Path toi tep PNG da luu.

        Ngoai le:
            OSError: Neu khong ghi duoc tep ra dia.
        """
        fig.savefig(duong_dan, dpi=max(150, dpi), bbox_inches="tight")
        plt.close(fig)
        return duong_dan

    def ve_bieu_do(
        self,
        df: pd.DataFrame,
        thu_muc_ra: str | Path,
    ) -> list[Path]:
        """Ve bo 4 bieu do PNG do phan giai cao phuc vu phan tich EDV va OP_18b.

        Tham so:
            df: DataFrame da lam sach hoac bang ED cap benh vien.
            thu_muc_ra: Duong dan thu muc luu cac tep PNG dau ra.

        Tra ve:
            Danh sach Path toi 4 tep bieu do PNG da tao.

        Ngoai le:
            BangRongError: Neu df rong hoac khong co ban ghi EDV/OP_18b hop le.
            ThieuCotError: Neu thieu cot bat buoc de trich xuat EDV va OP_18b.
        """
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
        """Ve bieu do phan phoi OP_18b theo tung muc luu luong EDV.

        Tham so:
            bang_ed: Bang du lieu ED cap benh vien da chuan bi.
            thu_muc_ra: Thu muc luu tep 01_thoi_gian_cho_theo_edv.png.
            ma_edv: Ten cot phan loai quy mo luu luong EDV.
            ma_cho_ed: Ten cot thoi gian cho OP_18b.
            thu_tu_co_mat: Danh sach cac muc EDV xuat hien trong du lieu.
            dpi: Do phan giai anh PNG.

        Tra ve:
            Duong dan Path toi tep bieu do tong quan EDV.
        """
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
            widths=0.51,
            orientation="vertical",
            patch_artist=True,
            showfliers=True,
            flierprops={
                "marker": "o",
                "markersize": 5,
                "alpha": 0.5,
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

    def _ve_bieu_do_so_huu(
        self,
        bang_ed: pd.DataFrame,
        thu_muc_ra: Path,
        ma_edv: str,
        thu_tu_co_mat: list[str],
        dpi: int,
    ) -> Path:
        """Ve bieu do quy dao va muc tang thoi gian cho theo Hospital Ownership.

        Tham so:
            bang_ed: Bang du lieu ED cap benh vien da chuan bi.
            thu_muc_ra: Thu muc luu tep 02_muc_tang_theo_so_huu.png.
            ma_edv: Ten cot phan loai quy mo luu luong EDV.
            thu_tu_co_mat: Danh sach cac muc EDV xuat hien trong du lieu.
            dpi: Do phan giai anh PNG.

        Tra ve:
            Duong dan Path toi tep bieu do theo hinh thuc so huu.
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6.5))

        if "Hospital Ownership" not in bang_ed.columns:
            ax1.text(0.5, 0.5, "Khong co cot Hospital Ownership", ha="center")
            ax2.axis("off")
            return self._luu_hinh(fig, thu_muc_ra / "02_muc_tang_theo_so_huu.png", dpi)

        bang_nhom = self._phan_tich.tong_hop(bang_ed, ["Hospital Ownership", ma_edv])
        pivot_tv = bang_nhom.pivot(
            index="Hospital Ownership", columns=ma_edv, values="trung_vi"
        )
        cot_ton_tai = [c for c in thu_tu_co_mat if c in pivot_tv.columns]
        pivot_tv = pivot_tv[cot_ton_tai]

        for nhom, dong in pivot_tv.iterrows():
            dong_hop_le = dong.dropna()
            if dong_hop_le.empty:
                continue
            ax1.plot(
                dong_hop_le.index.tolist(),
                dong_hop_le.values.tolist(),
                marker="o",
                linewidth=2,
                label=str(nhom),
            )

        ax1.set_title(
            "Trung vị OP_18b qua các mức EDV theo hình thức sở hữu",
            fontsize=11.5,
            fontweight="bold",
        )
        ax1.set_xlabel("Quy mô EDV", fontsize=10.5)
        ax1.set_ylabel("Thời gian chờ trung vị (phút)", fontsize=10.5)
        _, y_max = ax1.get_ylim()
        ax1.set_ylim(0, max(y_max * 1.32, 10.0))
        ax1.legend(
            loc="upper left",
            ncol=2,
            fontsize=7.0,
            framealpha=0.92,
            title="Hospital Ownership",
            title_fontsize=8.0,
        )

        muc_thap = thu_tu_co_mat[0]
        muc_cao_nhat = thu_tu_co_mat[-1]
        if muc_thap in pivot_tv.columns and muc_cao_nhat in pivot_tv.columns:
            delta_s = (pivot_tv[muc_cao_nhat] - pivot_tv[muc_thap]).dropna().sort_values()
        else:
            delta_s = pd.Series(dtype="float64")

        if not delta_s.empty:
            trung_vi_delta = float(delta_s.median())
            mau_sac = [
                "#2A9D8F" if gt < trung_vi_delta else "#E76F51"
                for gt in delta_s.values
            ]
            bars = ax2.barh(
                delta_s.index.tolist(),
                delta_s.values.tolist(),
                color=mau_sac,
                edgecolor="#333333",
                linewidth=0.5,
            )
            ax2.axvline(0, color="#444444", linewidth=0.9, linestyle="--")
            for bar in bars:
                rong = bar.get_width()
                ax2.text(
                    rong + (1.5 if rong >= 0 else -1.5),
                    bar.get_y() + bar.get_height() / 2,
                    f"{rong:+.1f}p",
                    va="center",
                    ha="left" if rong >= 0 else "right",
                    fontsize=8.5,
                )
            x_min, x_max = ax2.get_xlim()
            ax2.set_xlim(min(0.0, x_min), x_max + 22)
            ax2.legend(
                handles=[
                    Patch(
                        facecolor="#2A9D8F",
                        edgecolor="#333333",
                        label=f"Tăng thấp (< {trung_vi_delta:.1f} phút)",
                    ),
                    Patch(
                        facecolor="#E76F51",
                        edgecolor="#333333",
                        label=f"Tăng cao (>= {trung_vi_delta:.1f} phút)",
                    ),
                ],
                loc="lower right",
                fontsize=8.0,
                framealpha=0.92,
                title="Phân nhóm mức tăng",
                title_fontsize=8.5,
            )
        else:
            ax2.text(
                0.5,
                0.5,
                f"Khong du du lieu so sanh {muc_thap} -> {muc_cao_nhat}",
                ha="center",
                va="center",
            )

        ax2.set_title(
            f"Mức tăng trung vị OP_18b ({muc_thap} -> {muc_cao_nhat})",
            fontsize=11.5,
            fontweight="bold",
        )
        ax2.set_xlabel("Chênh lệch thời gian chờ (phút)", fontsize=10.5)
        ax2.set_ylabel("Hình thức sở hữu", fontsize=10.5)

        fig.suptitle(
            "So sánh mức tăng thời gian chờ cấp cứu giữa các hình thức sở hữu",
            fontsize=13.5,
            fontweight="bold",
            y=1.02,
        )
        fig.tight_layout()
        return self._luu_hinh(fig, thu_muc_ra / "02_muc_tang_theo_so_huu.png", dpi)

    def _ve_bieu_do_loai_hinh(
        self,
        bang_ed: pd.DataFrame,
        thu_muc_ra: Path,
        ma_edv: str,
        ma_cho_ed: str,
        thu_tu_co_mat: list[str],
        dpi: int,
    ) -> Path:
        """Ve bieu do phan bo OP_18b va co cau luu luong theo Hospital Type.

        Tham so:
            bang_ed: Bang du lieu ED cap benh vien da chuan bi.
            thu_muc_ra: Thu muc luu tep 03_phan_bo_va_kiem_soat_theo_loai_hinh.png.
            ma_edv: Ten cot phan loai quy mo luu luong EDV.
            ma_cho_ed: Ten cot thoi gian cho OP_18b.
            thu_tu_co_mat: Danh sach cac muc EDV xuat hien trong du lieu.
            dpi: Do phan giai anh PNG.

        Tra ve:
            Duong dan Path toi tep bieu do theo loai hinh benh vien.
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        nguong = self._cau_hinh.nguong_cho_cao_phut

        if "Hospital Type" not in bang_ed.columns:
            ax1.text(0.5, 0.5, "Khong co cot Hospital Type", ha="center")
            ax2.axis("off")
            return self._luu_hinh(
                fig, thu_muc_ra / "03_phan_bo_va_kiem_soat_theo_loai_hinh.png", dpi
            )

        ds_loai_hinh = sorted(bang_ed["Hospital Type"].dropna().unique().tolist())
        bang_mau = sns.color_palette("Set2", n_colors=max(1, len(ds_loai_hinh)))
        so_nhom = max(1, len(ds_loai_hinh))
        do_rong_cum = 0.72
        do_rong_hop = do_rong_cum / so_nhom

        tay_cam_chu_giai: list[Patch] = []
        for idx_lh, (loai_hinh, mau) in enumerate(zip(ds_loai_hinh, bang_mau)):
            du_lieu_lh: list[object] = []
            vi_tri_lh: list[float] = []
            lech = (idx_lh - (so_nhom - 1) / 2.0) * do_rong_hop
            for idx_edv, muc in enumerate(thu_tu_co_mat):
                mang = (
                    bang_ed.loc[
                        (bang_ed["Hospital Type"] == loai_hinh)
                        & (bang_ed[ma_edv].astype(str) == muc),
                        ma_cho_ed,
                    ]
                    .dropna()
                    .to_numpy(dtype="float64")
                )
                if len(mang) > 0:
                    du_lieu_lh.append(mang)
                    vi_tri_lh.append(idx_edv + lech)

            if du_lieu_lh:
                bp = ax1.boxplot(
                    du_lieu_lh,
                    positions=vi_tri_lh,
                    widths=do_rong_hop * 0.85,
                    orientation="vertical",
                    patch_artist=True,
                    showfliers=False,
                    medianprops={"color": "#1D1D1D", "linewidth": 1.6},
                    whiskerprops={"color": "#555555", "linewidth": 1.0},
                    capprops={"color": "#555555", "linewidth": 1.0},
                )
                for hop in bp["boxes"]:
                    hop.set_facecolor(mau)
                    hop.set_edgecolor("#444444")
                    hop.set_linewidth(0.8)
            tay_cam_chu_giai.append(
                Patch(facecolor=mau, edgecolor="#444444", label=str(loai_hinh))
            )

        tay_cam_chu_giai.append(
            Line2D(
                [0],
                [0],
                color="#C53030",
                linestyle="--",
                linewidth=1.1,
                label=f"Ngưỡng chờ cao ({nguong:.0f} phút)",
            )
        )
        ax1.axhline(
            nguong,
            color="#C53030",
            linestyle="--",
            linewidth=1.1,
            alpha=0.8,
        )
        ax1.set_xticks(range(len(thu_tu_co_mat)))
        ax1.set_xticklabels(thu_tu_co_mat)
        ax1.set_title(
            "Phân bố OP_18b theo EDV và loại hình bệnh viện",
            fontsize=11.5,
            fontweight="bold",
        )
        ax1.set_xlabel("Quy mô EDV", fontsize=10.5)
        ax1.set_ylabel("Thời gian chờ OP_18b (phút)", fontsize=10.5)
        _, y_max_1 = ax1.get_ylim()
        ax1.set_ylim(0, max(y_max_1 * 1.15, nguong * 1.1, 10.0))
        ax1.legend(
            handles=tay_cam_chu_giai,
            title="Hospital Type",
            fontsize=8,
            title_fontsize=9,
            loc="upper left",
        )

        dem_nhom = (
            bang_ed.groupby(["Hospital Type", ma_edv], observed=True)
            .size()
            .unstack(fill_value=0)
        )
        cot_co_mat = [c for c in thu_tu_co_mat if c in dem_nhom.columns]
        dem_nhom = dem_nhom[cot_co_mat]
        dem_nhom.plot(
            kind="bar",
            stacked=True,
            colormap="YlOrRd",
            edgecolor="#333333",
            linewidth=0.5,
            ax=ax2,
        )
        ax2.set_title(
            "Cơ cấu quy mô EDV theo từng loại hình bệnh viện",
            fontsize=11.5,
            fontweight="bold",
        )
        ax2.set_xlabel("Loại hình bệnh viện", fontsize=10.5)
        ax2.set_ylabel("Số lượng bệnh viện", fontsize=10.5)
        for nhan in ax2.get_xticklabels():
            nhan.set_rotation(15)
            nhan.set_horizontalalignment("right")
        ax2.legend(title="Mức EDV", fontsize=8.5, title_fontsize=9)

        fig.suptitle(
            "Khác biệt về cấu trúc quy mô và kiểm soát thời gian chờ theo Hospital Type",
            fontsize=13.5,
            fontweight="bold",
            y=1.02,
        )
        fig.tight_layout()
        return self._luu_hinh(
            fig, thu_muc_ra / "03_phan_bo_va_kiem_soat_theo_loai_hinh.png", dpi
        )

    def _ve_heatmap_kiem_soat(
        self,
        bang_ed: pd.DataFrame,
        thu_muc_ra: Path,
        ma_edv: str,
        thu_tu_co_mat: list[str],
        dpi: int,
    ) -> Path:
        """Ve ban do nhiet Trung vi va IQR cua OP_18b theo Ownership x EDV.

        Tham so:
            bang_ed: Bang du lieu ED cap benh vien da chuan bi.
            thu_muc_ra: Thu muc luu tep 04_kiem_soat_qua_tai_heatmap.png.
            ma_edv: Ten cot phan loai quy mo luu luong EDV.
            thu_tu_co_mat: Danh sach cac muc EDV xuat hien trong du lieu.
            dpi: Do phan giai anh PNG.

        Tra ve:
            Duong dan Path toi tep heatmap kiem soat qua tai.
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6.5))

        if "Hospital Ownership" not in bang_ed.columns:
            ax1.text(0.5, 0.5, "Khong co cot Hospital Ownership", ha="center")
            ax2.axis("off")
            return self._luu_hinh(
                fig, thu_muc_ra / "04_kiem_soat_qua_tai_heatmap.png", dpi
            )

        bang_nhom = self._phan_tich.tong_hop(bang_ed, ["Hospital Ownership", ma_edv])
        pivot_tv = bang_nhom.pivot(
            index="Hospital Ownership", columns=ma_edv, values="trung_vi"
        )
        pivot_iqr = bang_nhom.pivot(
            index="Hospital Ownership", columns=ma_edv, values="iqr"
        )
        cot_co_mat = [c for c in thu_tu_co_mat if c in pivot_tv.columns]
        pivot_tv = pivot_tv[cot_co_mat]
        pivot_iqr = pivot_iqr[cot_co_mat]

        sns.heatmap(
            pivot_tv,
            annot=True,
            fmt=".1f",
            cmap="YlOrRd",
            linewidths=0.5,
            cbar_kws={"label": "Phút"},
            ax=ax1,
        )
        ax1.set_title("Trung vị thời gian chờ OP_18b (phút)", fontsize=11.5, fontweight="bold")
        ax1.set_xlabel("Quy mô EDV", fontsize=10.5)
        ax1.set_ylabel("Hình thức sở hữu", fontsize=10.5)

        sns.heatmap(
            pivot_iqr,
            annot=True,
            fmt=".1f",
            cmap="PuBu",
            linewidths=0.5,
            cbar_kws={"label": "IQR (phút)"},
            ax=ax2,
        )
        ax2.set_title(
            "Độ phân tán IQR (khả năng kiểm soát đồng đều)",
            fontsize=11.5,
            fontweight="bold",
        )
        ax2.set_xlabel("Quy mô EDV", fontsize=10.5)
        ax2.set_ylabel("")
        ax2.set_yticklabels([])

        fig.suptitle(
            "Bản đồ nhiệt mức chờ và khả năng kiểm soát quá tải theo hình thức sở hữu",
            fontsize=13.5,
            fontweight="bold",
            y=1.02,
        )
        fig.tight_layout()
        return self._luu_hinh(
            fig, thu_muc_ra / "04_kiem_soat_qua_tai_heatmap.png", dpi
        )

    def __repr__(self) -> str:
        """Bieu dien chuoi chinh thuc cua doi tuong BoVeBieuDo.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta BoVeBieuDo va DPI xuat anh.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        ten_lop = type(self).__name__
        return f"{ten_lop}(dpi={self._cau_hinh.dpi_bieu_do})"


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve va luu cac bieu do PNG do phan giai cao vao thu_muc_ra.

    Tham so:
        df: DataFrame da lam sach hoac bang ED cap benh vien.
        thu_muc_ra: Duong dan thu muc dich luu cac tep PNG.

    Tra ve:
        Danh sach cac doi tuong Path toi cac tep PNG da tao.

    Ngoai le:
        BangRongError: Neu df rong hoac khong co du lieu EDV/OP_18b hop le.
        ThieuCotError: Neu thieu cot bat buoc.
    """
    return BoVeBieuDo().ve_bieu_do(df, thu_muc_ra)
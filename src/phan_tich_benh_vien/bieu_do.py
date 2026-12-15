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
        """Làm sạch kiểu dữ liệu, lọc nhóm lưu lượng hợp lệ và ghép thuộc tính bệnh viện."""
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
            s = grp[cho].dropna()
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

    def _ve_bieu_do_tong_quan_edv(
        self,
        bang: pd.DataFrame,
        ra: Path,
        edv: str,
        cho: str,
        kg: str,
        co_mat: list[str],
        dpi: int,
    ) -> Path:
        fig, ax = plt.subplots(figsize=(10.5, 6.2))
        nguong = self._cau_hinh.nguong_cho_cao_phut

        du_lieu_nhom = [
            bang.loc[bang[edv].astype(str) == muc, cho]
            .dropna()
            .to_numpy(dtype="float64")
            for muc in co_mat
        ]
        vi_tri = list(range(len(co_mat)))
        bang_mau = sns.color_palette("YlOrRd", n_colors=max(1, len(co_mat)))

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

        thong_ke = self._tong_hop_nhom(bang, [edv], cho, kg)
        trung_vi_theo_muc: dict[str, float] = {}
        y_max = float(bang[cho].max()) if not bang.empty else 0.0
        ax.set_ylim(bottom=0, top=max(y_max * 1.32, nguong * 1.18, 10.0))

        trung_vi_x: list[int] = []
        trung_vi_y: list[float] = []
        for idx, muc in enumerate(co_mat):
            dong = thong_ke[thong_ke[edv].astype(str) == muc]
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

        if len(co_mat) >= 2:
            muc_dau = co_mat[0]
            muc_cuoi = co_mat[-1]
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
        ax.set_xticklabels(co_mat)
        ax.legend(loc="lower right", fontsize=8.5, framealpha=0.92)
        ax.set_title(
            "Phân bố thời gian chờ cấp cứu (OP_18b) theo quy mô lưu lượng (EDV)",
            fontsize=13,
            fontweight="bold",
            pad=14,
        )
        ax.set_xlabel("Quy mô lưu lượng khoa cấp cứu (EDV)", fontsize=11)
        ax.set_ylabel("Thời gian chờ trung vị OP_18b (phút)", fontsize=11)
        return self._luu_hinh(fig, ra / "01_thoi_gian_cho_theo_edv.png", dpi)

    def _ve_faceted_boxplot_loai_hinh(
        self,
        bang: pd.DataFrame,
        ra: Path,
        edv: str,
        cho: str,
        co_mat: list[str],
        dpi: int,
    ) -> Path:
        """Vẽ cụm biểu đồ hộp theo từng loại hình bệnh viện và nhóm lưu lượng."""
        loai = (
            bang["Hospital Type"].fillna("Không rõ")
            if "Hospital Type" in bang.columns
            else None
        )
        ds = sorted(loai.unique().tolist()) if loai is not None else ["Không rõ"]
        so_cot = max(1, len(ds))
        fig, axes = plt.subplots(
            1, so_cot, figsize=(min(24.0, 5.5 * so_cot), 4.5), squeeze=False
        )

        for i, l in enumerate(ds):
            ax = axes[0][i]
            sub = bang[loai == l] if loai is not None else bang
            vals = [
                sub.loc[sub[edv] == m, cho].dropna().to_numpy(dtype="float64")
                for m in co_mat
            ]
            bp = ax.boxplot(vals, tick_labels=co_mat, patch_artist=True)
            for p in bp["boxes"]:
                p.set_facecolor("#c6dbef")
                p.set_edgecolor("#08519c")
            ax.set_title(str(l), color="#08306b")
            ax.set_ylabel("Thời gian chờ (phút)")

        fig.suptitle(
            "Thời gian chờ cấp cứu theo loại hình bệnh viện và quy mô lưu lượng",
            fontsize=13,
            fontweight="bold",
            y=1.02,
        )
        fig.tight_layout()
        return self._luu_hinh(
            fig, ra / "02_faceted_boxplot_loai_hinh_edv.png", dpi
        )

    def _ve_heatmap_trung_vi_so_huu(
        self,
        bang: pd.DataFrame,
        ra: Path,
        edv: str,
        cho: str,
        kg: str,
        co_mat: list[str],
        dpi: int,
    ) -> Path:
        """Vẽ bản đồ nhiệt trung vị thời gian chờ theo hình thức sở hữu và lưu lượng."""
        fig, ax = plt.subplots(figsize=(9.5, 6.4))
        da_ve = False

        if "Hospital Ownership" in bang.columns:
            sub = bang.copy()
            sub["Hospital Ownership"] = (
                sub["Hospital Ownership"].fillna("").astype(str).str.strip()
            )
            sub = sub[sub["Hospital Ownership"] != ""]
            if not sub.empty:
                tk = self._tong_hop_nhom(sub, ["Hospital Ownership", edv], cho, kg)
                if not tk.empty:
                    piv = tk.pivot(
                        index="Hospital Ownership", columns=edv, values="trung_vi"
                    )
                    cols = [c for c in co_mat if c in piv.columns]
                    matran = piv[cols] if cols else piv
                    if not matran.empty and not matran.isna().all().all():
                        sns.heatmap(
                            matran,
                            annot=True,
                            fmt=".1f",
                            cmap="YlOrRd",
                            linewidths=0.5,
                            linecolor="#FFFFFF",
                            cbar_kws={"label": "Trung vị thời gian chờ (phút)"},
                            ax=ax,
                        )
                        da_ve = True

        if not da_ve:
            ax.text(
                0.5,
                0.5,
                "Không có dữ liệu hợp lệ cho Hospital Ownership & EDV",
                ha="center",
                va="center",
                transform=ax.transAxes,
                fontsize=11,
                color="#555555",
            )
            ax.set_xticks([])
            ax.set_yticks([])

        ax.set_xlabel("Nhóm quy mô lưu lượng bệnh nhân", fontsize=10.5)
        ax.set_ylabel("Hình thức sở hữu bệnh viện", fontsize=10.5)
        ax.set_title(
            "Trung vị thời gian chờ cấp cứu theo hình thức sở hữu và quy mô lưu lượng",
            fontsize=12.5,
            fontweight="bold",
        )
        fig.tight_layout()
        return self._luu_hinh(
            fig, ra / "03_heatmap_trung_vi_so_huu_edv.png", dpi
        )

    def _ve_dumbbell_chenh_lech_state(
        self,
        bang: pd.DataFrame,
        ra: Path,
        edv: str,
        cho: str,
        kg: str,
        co_mat: list[str],
        dpi: int,
    ) -> Path:
        fig, ax = plt.subplots(figsize=(10.5, 6.8))

        if "State" in bang.columns and len(co_mat) >= 2:
            thap, cao = co_mat[0], co_mat[-1]
            tk = self._tong_hop_nhom(
                bang.dropna(subset=["State"]), ["State", edv], cho, kg
            )
            piv = tk.pivot(index="State", columns=edv, values="trung_vi")

            if {thap, cao}.issubset(piv.columns):
                ss = (
                    piv[[thap, cao]]
                    .dropna()
                    .assign(diff=lambda d: d[cao] - d[thap])
                )
                if not ss.empty:
                    top_idx = (
                        ss["diff"].abs().sort_values(ascending=False).head(15).index
                    )
                    ss = ss.reindex(top_idx).iloc[::-1]
                    ys = np.arange(len(ss))

                    for y, (_, r) in enumerate(ss.iterrows()):
                        mau = "#C53030" if r["diff"] >= 0 else "#2B6CB0"
                        ax.plot([r[thap], r[cao]], [y, y], color=mau, linewidth=2.4)
                        ax.text(
                            max(r[thap], r[cao]) + 4.0,
                            y,
                            f"{r['diff']:+.1f}p",
                            va="center",
                            color=mau,
                        )

                    ax.scatter(
                        ss[thap], ys, color="#3182BD", label=f"Lưu lượng {thap}"
                    )
                    ax.scatter(
                        ss[cao], ys, color="#D53E4F", label=f"Lưu lượng {cao}"
                    )
                    ax.set_yticks(ys)
                    ax.set_yticklabels(ss.index.astype(str))
                    ax.legend(loc="lower right")

        ax.set_xlabel("Thời gian chờ trung vị (phút)", fontsize=10.5)
        ax.set_ylabel("Khu vực / Tiểu bang", fontsize=10.5)
        ax.set_title(
            "Chênh lệch trung vị thời gian chờ cấp cứu giữa hai nhóm lưu lượng theo khu vực",
            fontsize=12.5,
            fontweight="bold",
        )
        return self._luu_hinh(
            fig, ra / "04_dumbbell_chenh_lech_edv_theo_state.png", dpi
        )

    def ve_bieu_do(
        self,
        df: pd.DataFrame,
        thu_muc_ra: str | Path,
        df_benh_vien: pd.DataFrame | None = None,
    ) -> list[Path]:
        """Tạo và lưu đủ 4 biểu đồ phân tích thời gian chờ cấp cứu theo lưu lượng.

        Tham số:
            df: DataFrame dữ liệu đã qua bước làm sạch.
            thu_muc_ra: Thư mục đích để lưu các tệp ảnh PNG.
            df_benh_vien: DataFrame thông tin bệnh viện bổ sung (tùy chọn).

        Trả về:
            Danh sách đường dẫn các tệp biểu đồ PNG đã xuất.

        Ngoại lệ:
            BangRongError: Nếu DataFrame đầu vào rỗng hoặc không có dữ liệu hợp lệ.
        """
        if df.empty:
            raise BangRongError("DataFrame rỗng.")

        mp = self._cau_hinh.lay_muc("phan_tich")
        edv = str(mp.get("ma_edv", "EDV"))
        cho = str(mp.get("ma_cho_ed", "OP_18b"))
        kg = str(getattr(self._cau_hinh, "khoa_ghep", "Facility ID"))
        tt = list(self._cau_hinh.thu_tu_edv)
        dpi = int(self._cau_hinh.dpi_bieu_do)

        bang = self._chuan_bi_bang_ed(df, edv, cho, tt, kg, df_benh_vien)
        if bang.empty:
            raise BangRongError("Không có dữ liệu hợp lệ để vẽ biểu đồ.")

        ra = Path(thu_muc_ra)
        ra.mkdir(parents=True, exist_ok=True)
        self._thiet_lap_phong_cach()
        co_mat = [m for m in tt if m in set(bang[edv].astype(str).unique())]

        return [
            self._ve_bieu_do_tong_quan_edv(bang, ra, edv, cho, kg, co_mat, dpi),
            self._ve_faceted_boxplot_loai_hinh(bang, ra, edv, cho, co_mat, dpi),
            self._ve_heatmap_trung_vi_so_huu(bang, ra, edv, cho, kg, co_mat, dpi),
            self._ve_dumbbell_chenh_lech_state(
                bang, ra, edv, cho, kg, co_mat, dpi
            ),
        ]

    def __repr__(self) -> str:
        """Trả về chuỗi biểu diễn cấu hình DPI của bộ vẽ biểu đồ."""
        ten_lop = type(self).__name__
        return f"{ten_lop}(dpi={self._cau_hinh.dpi_bieu_do})"


def ve_bieu_do(
    df: pd.DataFrame,
    thu_muc_ra: str | Path,
    df_benh_vien: pd.DataFrame | None = None,
) -> list[Path]:
    """Hàm tiện ích khởi tạo BoVeBieuDo mặc định và xuất 4 biểu đồ PNG.

    Tham số:
        df: DataFrame dữ liệu đã qua bước làm sạch.
        thu_muc_ra: Thư mục đích để lưu các tệp ảnh PNG.
        df_benh_vien: DataFrame thông tin bệnh viện bổ sung (tùy chọn).

    Trả về:
        Danh sách đường dẫn các tệp biểu đồ PNG đã xuất.

    Ngoại lệ:
        BangRongError: Nếu DataFrame đầu vào rỗng hoặc không có dữ liệu hợp lệ.
    """
    return BoVeBieuDo().ve_bieu_do(df, thu_muc_ra, df_benh_vien)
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

    def _ve_bieu_do_tong_quan_edv(
        self, bang: pd.DataFrame, cho: str, edv: str, co_mat: list[str],
        nguong: float, thu_muc: Path, dpi: int,
    ) -> Path:
        """Vẽ biểu đồ hộp phân bố thời gian chờ kèm đường nối trung vị và ngưỡng."""
        fig, ax = plt.subplots(figsize=(10.5, 6.2))
        vals = [bang.loc[bang[edv] == m, cho].to_numpy(dtype="float64") for m in co_mat]
        bp = ax.boxplot(vals, positions=range(len(co_mat)), widths=0.52, patch_artist=True)
        for box, mau in zip(bp["boxes"], sns.color_palette("YlOrRd", n_colors=max(1, len(co_mat)))):
            box.set_facecolor(mau)
        y_max = float(bang[cho].max())
        ax.set_ylim(0, max(y_max * 1.32, nguong * 1.18, 10.0))
        ax.axhline(nguong, color="#2B6CB0", linestyle="--", label=f"Ngưỡng chờ cao ({nguong:.0f} phút)")
        ax.set_xticks(range(len(co_mat)))
        ax.set_xticklabels(co_mat)
        ax.set_xlabel("Nhóm quy mô lưu lượng bệnh nhân", fontsize=10.5)
        ax.set_ylabel("Thời gian chờ (phút)", fontsize=10.5)
        ax.set_title("Phân bố thời gian chờ cấp cứu theo quy mô lưu lượng", fontsize=13, fontweight="bold")
        ax.legend(loc="lower right", fontsize=8.5)
        return self._luu_hinh(fig, thu_muc / "01_thoi_gian_cho_theo_edv.png", dpi)

    def _ve_faceted_boxplot_loai_hinh(
        self, bang: pd.DataFrame, cho: str, edv: str, co_mat: list[str], thu_muc: Path, dpi: int,
    ) -> Path:
        """Vẽ cụm biểu đồ hộp theo từng loại hình bệnh viện và nhóm lưu lượng."""
        loai = bang["Hospital Type"].fillna("Không rõ") if "Hospital Type" in bang.columns else pd.Series("Không rõ", index=bang.index)
        ds_loai = sorted(loai.unique().tolist())
        fig, axes = plt.subplots(1, len(ds_loai), figsize=(5.5 * len(ds_loai), 4.5), squeeze=False)
        for i, l in enumerate(ds_loai):
            ax = axes[0][i]
            sub = bang[loai == l]
            vals = [sub.loc[sub[edv] == m, cho].to_numpy(dtype="float64") for m in co_mat]
            bp = ax.boxplot(vals, tick_labels=co_mat, patch_artist=True)
            for p in bp["boxes"]:
                p.set_facecolor("#c6dbef")
                p.set_edgecolor("#08519c")
            ax.set_title(str(l), color="#08306b")
            ax.set_ylabel("Thời gian chờ (phút)")
        fig.suptitle("Thời gian chờ cấp cứu theo loại hình bệnh viện và quy mô lưu lượng", fontsize=13, fontweight="bold", y=1.02)
        fig.tight_layout()
        return self._luu_hinh(fig, thu_muc / "02_faceted_boxplot_loai_hinh_edv.png", dpi)

    def _ve_heatmap_trung_vi_so_huu(
        self, bang: pd.DataFrame, cho: str, edv: str, co_mat: list[str],
        kg: str, thu_muc: Path, dpi: int,
    ) -> Path:
        """Vẽ bản đồ nhiệt trung vị thời gian chờ theo hình thức sở hữu và lưu lượng."""
        col_sh = "Hospital Ownership" if "Hospital Ownership" in bang.columns else "_so_huu"
        du_lieu = bang.assign(**{col_sh: "Kh?ng r?"}) if col_sh == "_so_huu" else bang
        tk = self._tong_hop_nhom(du_lieu, [col_sh, edv], cho, kg)
        piv = tk.pivot(index=col_sh, columns=edv, values="trung_vi") if not tk.empty else pd.DataFrame()
        cols = [c for c in co_mat if not piv.empty and c in piv.columns]
        fig, ax = plt.subplots(figsize=(8.8, 6.2))
        if cols:
            sns.heatmap(piv[cols], annot=True, fmt=".1f", cmap="YlOrRd", ax=ax)
        ax.set_xlabel("Nhóm quy mô lưu lượng bệnh nhân", fontsize=10.5)
        ax.set_ylabel("Hình thức sở hữu bệnh viện", fontsize=10.5)
        ax.set_title("Trung vị thời gian chờ cấp cứu theo hình thức sở hữu và quy mô lưu lượng", fontsize=12.5, fontweight="bold")
        return self._luu_hinh(fig, thu_muc / "03_heatmap_trung_vi_so_huu_edv.png", dpi)

    def _ve_dumbbell_chenh_lech_state(
        self, bang: pd.DataFrame, cho: str, edv: str, co_mat: list[str],
        kg: str, thu_muc: Path, dpi: int,
    ) -> Path:
        """Vẽ chênh lệch trung vị thời gian chờ giữa hai nhóm lưu lượng theo khu vực."""
        fig, ax = plt.subplots(figsize=(10.5, 6.8))
        if "State" in bang.columns and len(co_mat) >= 2:
            thap, cao = co_mat[0], co_mat[-1]
            tk = self._tong_hop_nhom(bang, ["State", edv], cho, kg)
            piv = tk.pivot(index="State", columns=edv, values="trung_vi") if not tk.empty else pd.DataFrame()
            if {thap, cao}.issubset(piv.columns):
                ss = piv[[thap, cao]].dropna().assign(diff=lambda d: d[cao] - d[thap])
                top_idx = ss["diff"].abs().sort_values(ascending=False).head(15).index
                ss = ss.reindex(top_idx).iloc[::-1]
                ys = np.arange(len(ss))
                for y, (_, r) in enumerate(ss.iterrows()):
                    mau = "#C53030" if r["diff"] >= 0 else "#2B6CB0"
                    ax.plot([r[thap], r[cao]], [y, y], color=mau, linewidth=2.4)
                    ax.text(max(r[thap], r[cao]) + 4.0, y, f"{r['diff']:+.1f}p", va="center", color=mau)
                ax.scatter(ss[thap], ys, color="#3182BD", label=f"Lưu lượng {thap}")
                ax.scatter(ss[cao], ys, color="#D53E4F", label=f"Lưu lượng {cao}")
                ax.set_yticks(ys)
                ax.set_yticklabels(ss.index.astype(str))
        ax.set_xlabel("Thời gian chờ trung vị (phút)", fontsize=10.5)
        ax.set_ylabel("Khu vực / Tiểu bang", fontsize=10.5)
        ax.set_title("Chênh lệch trung vị thời gian chờ cấp cứu giữa hai nhóm lưu lượng theo khu vực", fontsize=12.5, fontweight="bold")
        if ax.get_legend_handles_labels()[0]:
            ax.legend(loc="lower right")
        return self._luu_hinh(fig, thu_muc / "04_dumbbell_chenh_lech_edv_theo_state.png", dpi)

    def ve_bieu_do(self, df: pd.DataFrame, thu_muc_dau_ra: Path | str = "kq") -> list[Path]:
        """Kiểm tra đầu vào, chuẩn bị dữ liệu và xuất đủ 4 biểu đồ PNG."""
        if df is None or df.empty:
            raise BangRongError("Bảng dữ liệu vẽ biểu đồ đang rỗng.")
        self._thiet_lap_phong_cach()
        muc_pt = self._cau_hinh.lay_muc("phan_tich")
        edv = str(muc_pt.get("ma_edv", "EDV"))
        cho = str(muc_pt.get("ma_cho_ed", "OP_18b"))
        kg = str(self._cau_hinh.khoa_ghep)
        thu_tu = list(self._cau_hinh.thu_tu_edv)
        bang = self._chuan_bi_bang_ed(df, edv, cho, thu_tu, kg)
        co_mat = [m for m in thu_tu if m in set(bang[edv].unique())] if not bang.empty else []
        thu_muc = Path(thu_muc_dau_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        dpi = int(self._cau_hinh.dpi_bieu_do)
        nguong = float(self._cau_hinh.nguong_cho_cao_phut)
        return [
            self._ve_bieu_do_tong_quan_edv(bang, cho, edv, co_mat, nguong, thu_muc, dpi),
            self._ve_faceted_boxplot_loai_hinh(bang, cho, edv, co_mat, thu_muc, dpi),
            self._ve_heatmap_trung_vi_so_huu(bang, cho, edv, co_mat, kg, thu_muc, dpi),
            self._ve_dumbbell_chenh_lech_state(bang, cho, edv, co_mat, kg, thu_muc, dpi),
        ]

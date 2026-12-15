"""Mo-dun tong hop thong ke mo ta va phan tich tra loi cau hoi nghien cuu."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, ThieuCotError


def _phan_vi_25(s: pd.Series) -> float:
    """Tinh phan vi thu 25 (Q1) bang NumPy."""
    return float(np.percentile(s.to_numpy(dtype="float64"), 25))


def _phan_vi_75(s: pd.Series) -> float:
    """Tinh phan vi thu 75 (Q3) bang NumPy."""
    return float(np.percentile(s.to_numpy(dtype="float64"), 75))


def _phan_vi_90(s: pd.Series) -> float:
    """Tinh phan vi thu 90 (P90) bang NumPy."""
    return float(np.percentile(s.to_numpy(dtype="float64"), 90))


class PhanTichBenhVien:
    """Lop thuc hien tong hop mo ta va phan tich thoi gian cho khoa cap cuu.

    Ap dung quan he chua (composition) voi CauHinh de doc nguong mau, thu tu EDV,
    nguong cho cao va ten ma chi so can phan tich.
    """

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Khoi tao bo phan tich benh vien voi cau hinh he thong.

        Tham so:
            cau_hinh: Doi tuong CauHinh; neu None se nap tu cau_hinh.yaml.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            FileNotFoundError: Neu khong tim thay tep cau_hinh.yaml mac dinh.
        """
        self._cau_hinh: CauHinh = (
            cau_hinh if cau_hinh is not None else CauHinh.tu_tep_yaml()
        )
        self._so_benh_vien_hop_le: int = 0

    @property
    def cau_hinh(self) -> CauHinh:
        """Tra ve doi tuong CauHinh dang su dung.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong CauHinh cua bo phan tich.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return self._cau_hinh

    @property
    def thu_tu_edv(self) -> tuple[str, ...]:
        """Tra ve thu tu chuan cua cac muc quy mo khoa cap cuu (EDV).

        Tham so:
            Khong co.

        Tra ve:
            Tuple thu tu cac muc EDV tu thap den rat cao.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return tuple(self._cau_hinh.thu_tu_edv)

    @property
    def nguong_cho_cao_phut(self) -> float:
        """Tra ve nguong thoi gian cho cao (phut) dung tinh ty le vuot nguong.

        Tham so:
            Khong co.

        Tra ve:
            Gia tri nguong tinh bang phut.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return self._cau_hinh.nguong_cho_cao_phut

    @staticmethod
    def chuan_bi_bang_ed(
        df: pd.DataFrame,
        ma_edv: str = "EDV",
        ma_cho_ed: str = "OP_18b",
        thu_tu_edv: tuple[str, ...] | list[str] = (
            "low",
            "medium",
            "high",
            "very high",
        ),
        khoa_ghep: str = "Facility ID",
        anh_xa_nhom_so_huu: dict[str, str] | None = None,
    ) -> pd.DataFrame:
        """Chuan bi bang cap benh vien gom EDV va thoi gian cho OP_18b (phut).

        Ho tro ca DataFrame dang dai (co 'Measure ID' va 'Score') lan DataFrame
        dang rong (da co san hai cot 'EDV' va 'OP_18b').

        Tham so:
            df: DataFrame da lam sach hoac ban sao tu bang chi so hop nhat.
            ma_edv: Ma chi so quy mo khoa cap cuu (mac dinh 'EDV').
            ma_cho_ed: Ma chi so thoi gian cho trung vi (mac dinh 'OP_18b').
            thu_tu_edv: Thu tu cac muc EDV hop le.
            khoa_ghep: Ten cot dinh danh benh vien.
            anh_xa_nhom_so_huu: Tu dien gom Hospital Ownership thanh nhom lon.

        Tra ve:
            DataFrame moi benh vien mot dong voi cot 'EDV' (Categorical co thu tu)
            va cot so thuc ma_cho_ed (vi du 'OP_18b').

        Ngoai le:
            BangRongError: Neu df dau vao rong.
            ThieuCotError: Neu thieu cot can thiet de trich xuat EDV va OP_18b.
        """
        if df.empty:
            raise BangRongError("Khong the phan tich tren DataFrame rong.")

        thu_tu = list(thu_tu_edv)

        if ma_edv in df.columns and ma_cho_ed in df.columns:
            bang_ed = df.copy()
            bang_ed[ma_edv] = (
                bang_ed[ma_edv]
                .astype("object")
                .where(bang_ed[ma_edv].notna(), np.nan)
            )
            mask_str = bang_ed[ma_edv].notna()
            bang_ed.loc[mask_str, ma_edv] = (
                bang_ed.loc[mask_str, ma_edv]
                .astype(str)
                .str.strip()
                .str.lower()
            )
            bang_ed[ma_cho_ed] = pd.to_numeric(
                bang_ed[ma_cho_ed], errors="coerce"
            ).astype("float64")
        elif "Measure ID" in df.columns and "Score" in df.columns:
            if khoa_ghep not in df.columns:
                raise ThieuCotError(
                    f"Thieu cot dinh danh benh vien: {khoa_ghep}"
                )

            loc_ed = df[df["Measure ID"].isin([ma_edv, ma_cho_ed])].copy()
            if loc_ed.empty:
                raise BangRongError(
                    f"Khong tim thay du lieu cua '{ma_edv}' hoac '{ma_cho_ed}'."
                )

            bang_edv = (
                loc_ed[loc_ed["Measure ID"] == ma_edv][[khoa_ghep, "Score"]]
                .drop_duplicates(subset=[khoa_ghep], keep="first")
                .rename(columns={"Score": ma_edv})
            )
            bang_edv[ma_edv] = (
                bang_edv[ma_edv]
                .astype("object")
                .where(bang_edv[ma_edv].notna(), np.nan)
            )
            mask_edv_hop_le = bang_edv[ma_edv].notna()
            bang_edv.loc[mask_edv_hop_le, ma_edv] = (
                bang_edv.loc[mask_edv_hop_le, ma_edv]
                .astype(str)
                .str.strip()
                .str.lower()
            )

            cot_gia_tri = (
                "Score_so" if "Score_so" in loc_ed.columns else "Score"
            )
            bang_cho = (
                loc_ed[loc_ed["Measure ID"] == ma_cho_ed][
                    [khoa_ghep, cot_gia_tri]
                ]
                .drop_duplicates(subset=[khoa_ghep], keep="first")
                .rename(columns={cot_gia_tri: ma_cho_ed})
            )
            bang_cho[ma_cho_ed] = pd.to_numeric(
                bang_cho[ma_cho_ed], errors="coerce"
            ).astype("float64")

            cot_bo_sung = [
                cot
                for cot in df.columns
                if cot
                not in {
                    "Condition",
                    "Measure ID",
                    "Measure Name",
                    "Score",
                    "Score_so",
                    "Sample",
                    "Footnote",
                    "Start Date",
                    "End Date",
                    ma_edv,
                    ma_cho_ed,
                }
            ]
            thong_tin_bv = df[cot_bo_sung].drop_duplicates(
                subset=[khoa_ghep], keep="first"
            )

            bang_ed = (
                thong_tin_bv.merge(bang_edv, on=khoa_ghep, how="inner")
                .merge(bang_cho, on=khoa_ghep, how="inner")
            )
        else:
            raise ThieuCotError(
                "DataFrame phai co ('Measure ID', 'Score') hoac "
                "('EDV', 'OP_18b')."
            )

        bang_ed = bang_ed[
            bang_ed[ma_edv].isin(thu_tu) & bang_ed[ma_cho_ed].notna()
        ].copy()
        bang_ed[ma_edv] = pd.Categorical(
            bang_ed[ma_edv], categories=thu_tu, ordered=True
        )
        if (
            anh_xa_nhom_so_huu
            and "Hospital Ownership" in bang_ed.columns
            and "nhom_so_huu" not in bang_ed.columns
        ):
            goc = bang_ed["Hospital Ownership"].astype("object")
            bang_ed["nhom_so_huu"] = goc.map(anh_xa_nhom_so_huu).fillna(goc)
        return bang_ed.reset_index(drop=True)

    @staticmethod
    def _tinh_thong_ke_nhom(
        df_lam_viec: pd.DataFrame,
        theo: list[str],
        cot_muc_tieu: str,
        nguong_cho_cao: float = 180.0,
    ) -> pd.DataFrame:
        """Tinh cac chi so thong ke mo ta vector hoa theo nhom cho cot so."""
        cac_cot_thong_ke = [
            "so_benh_vien",
            "trung_vi",
            "trung_binh",
            "do_lech_chuan",
            "q25",
            "q75",
            "iqr",
            "p90",
            "ty_le_vuot_nguong",
            "min",
            "max",
        ]
        hop_le = df_lam_viec.dropna(subset=theo + [cot_muc_tieu]).copy()
        if hop_le.empty:
            return pd.DataFrame(columns=theo + cac_cot_thong_ke)

        hop_le["_vuot_nguong"] = (
            hop_le[cot_muc_tieu] >= nguong_cho_cao
        ).astype("float64") * 100.0

        nhom = hop_le.groupby(theo, observed=True, sort=True)
        ket_qua = nhom.agg(
            so_benh_vien=(cot_muc_tieu, "count"),
            trung_vi=(cot_muc_tieu, "median"),
            trung_binh=(cot_muc_tieu, "mean"),
            do_lech_chuan=(cot_muc_tieu, "std"),
            q25=(cot_muc_tieu, _phan_vi_25),
            q75=(cot_muc_tieu, _phan_vi_75),
            p90=(cot_muc_tieu, _phan_vi_90),
            ty_le_vuot_nguong=("_vuot_nguong", "mean"),
            min=(cot_muc_tieu, "min"),
            max=(cot_muc_tieu, "max"),
        ).reset_index()

        ket_qua["iqr"] = ket_qua["q75"] - ket_qua["q25"]
        ket_qua["ty_le_vuot_nguong"] = ket_qua["ty_le_vuot_nguong"].round(2)
        ket_qua["so_benh_vien"] = ket_qua["so_benh_vien"].astype(int)

        thu_tu_cot = theo + cac_cot_thong_ke
        ket_qua = (
            ket_qua[thu_tu_cot].sort_values(by=theo).reset_index(drop=True)
        )
        for cot in theo:
            if isinstance(ket_qua[cot].dtype, pd.CategoricalDtype):
                ket_qua[cot] = ket_qua[cot].astype(str)
        return ket_qua

    def tong_hop(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tong hop thong ke mo ta theo nhom cot.

        Tham so:
            df: DataFrame dau vao (da lam sach hoac bang ED cap benh vien).
            theo: Danh sach ten cot dung de gom nhom thong ke.

        Tra ve:
            DataFrame thong ke mo ta gom cac cot nhom va cac chi so thong ke.

        Ngoai le:
            BangRongError: Neu df rong.
            ValueError: Neu tham so 'theo' rong.
            ThieuCotError: Neu co cot trong 'theo' khong ton tai trong du lieu.
        """
        if df.empty:
            raise BangRongError("Khong the tong hop tren DataFrame rong.")
        if not theo:
            raise ValueError("Danh sach cot gom nhom 'theo' khong duoc rong.")

        muc_pt = self._cau_hinh.lay_muc("phan_tich")
        muc_ls = self._cau_hinh.lay_muc("lam_sach")
        ma_edv = str(muc_pt.get("ma_edv", "EDV"))
        ma_cho_ed = str(muc_pt.get("ma_cho_ed", "OP_18b"))
        khoa_ghep = self._cau_hinh.khoa_ghep
        anh_xa_nhom = muc_ls.get("nhom_so_huu", {})

        la_bang_ed_rong = ma_edv in df.columns and ma_cho_ed in df.columns
        la_bang_chi_so_ed = (
            "Measure ID" in df.columns
            and "Score" in df.columns
            and "Measure ID" not in theo
            and "Condition" not in theo
            and bool(df["Measure ID"].isin([ma_edv, ma_cho_ed]).any())
        )

        if la_bang_ed_rong or la_bang_chi_so_ed:
            df_lam_viec = self.chuan_bi_bang_ed(
                df,
                ma_edv=ma_edv,
                ma_cho_ed=ma_cho_ed,
                thu_tu_edv=self.thu_tu_edv,
                khoa_ghep=khoa_ghep,
                anh_xa_nhom_so_huu=(
                    anh_xa_nhom if isinstance(anh_xa_nhom, dict) else None
                ),
            )
            cot_muc_tieu = ma_cho_ed
        else:
            df_lam_viec = df.copy()
            if "Score_so" in df_lam_viec.columns:
                cot_muc_tieu = "Score_so"
            elif "Score" in df_lam_viec.columns:
                df_lam_viec["Score_so"] = pd.to_numeric(
                    df_lam_viec["Score"], errors="coerce"
                )
                cot_muc_tieu = "Score_so"
            else:
                cot_so_kha_dung = df_lam_viec.select_dtypes(
                    include=[np.number]
                ).columns.tolist()
                if not cot_so_kha_dung:
                    raise ThieuCotError(
                        "Khong tim thay cot chi so dang so de tong hop."
                    )
                cot_muc_tieu = cot_so_kha_dung[0]

        cot_thieu = [cot for cot in theo if cot not in df_lam_viec.columns]
        if cot_thieu:
            raise ThieuCotError(
                "Khong tim thay cot gom nhom trong du lieu: "
                + ", ".join(cot_thieu)
            )

        return self._tinh_thong_ke_nhom(
            df_lam_viec,
            list(theo),
            cot_muc_tieu,
            nguong_cho_cao=self.nguong_cho_cao_phut,
        )

    def _tom_tat_theo_chieu(
        self,
        bang_ed: pd.DataFrame,
        cot_chieu: str,
        ma_edv: str,
        ma_cho_ed: str,
        thu_tu_edv: tuple[str, ...],
        nguong_mau: int,
        nguong_cho_cao: float,
    ) -> dict[str, Any]:
        """Tong hop chi tiet muc tang va kiem soat cho theo mot chieu phan loai."""
        if cot_chieu not in bang_ed.columns:
            return {"nhom_chi_tiet": [], "diem_nhan": {}}

        hop_le = bang_ed.dropna(subset=[cot_chieu, ma_edv, ma_cho_ed]).copy()
        if hop_le.empty:
            return {"nhom_chi_tiet": [], "diem_nhan": {}}

        bang_nhom = self._tinh_thong_ke_nhom(
            hop_le,
            [cot_chieu, ma_edv],
            ma_cho_ed,
            nguong_cho_cao=nguong_cho_cao,
        )

        muc_thap = thu_tu_edv[0]
        muc_rat_cao = thu_tu_edv[-1]
        muc_cao = thu_tu_edv[-2] if len(thu_tu_edv) >= 2 else muc_rat_cao

        chi_tiet: list[dict[str, Any]] = []
        for ten_nhom, nhom_df in bang_nhom.groupby(cot_chieu, sort=True):
            trung_vi_map: dict[str, float] = {}
            iqr_map: dict[str, float] = {}
            p90_map: dict[str, float] = {}
            ty_le_map: dict[str, float] = {}
            so_luong_map: dict[str, int] = {}

            for dong in nhom_df.itertuples(index=False):
                muc = str(getattr(dong, ma_edv))
                trung_vi_map[muc] = round(float(dong.trung_vi), 2)
                iqr_map[muc] = round(float(dong.iqr), 2)
                p90_map[muc] = round(float(dong.p90), 2)
                ty_le_map[muc] = round(float(dong.ty_le_vuot_nguong), 2)
                so_luong_map[muc] = int(dong.so_benh_vien)

            tv_low = trung_vi_map.get(muc_thap)
            tv_vh = trung_vi_map.get(muc_rat_cao)
            tang_phut = (
                round(tv_vh - tv_low, 2)
                if tv_low is not None and tv_vh is not None
                else None
            )
            tang_phan_tram = (
                round((tv_vh - tv_low) / tv_low * 100.0, 2)
                if tv_low is not None and tv_vh is not None and tv_low > 0
                else None
            )

            muc_qua_tai = (
                muc_rat_cao if muc_rat_cao in trung_vi_map else muc_cao
            )
            du_mau_so_sanh = (
                so_luong_map.get(muc_thap, 0) >= nguong_mau
                and so_luong_map.get(muc_rat_cao, 0) >= nguong_mau
            )
            chi_tiet.append(
                {
                    "nhom": str(ten_nhom),
                    "tong_benh_vien": int(sum(so_luong_map.values())),
                    "du_mau_so_sanh": bool(du_mau_so_sanh),
                    "trung_vi_theo_edv": trung_vi_map,
                    "iqr_theo_edv": iqr_map,
                    "p90_theo_edv": p90_map,
                    "ty_le_vuot_nguong_theo_edv": ty_le_map,
                    "so_benh_vien_theo_edv": so_luong_map,
                    "tang_phut_low_len_very_high": tang_phut,
                    "tang_phan_tram_low_len_very_high": tang_phan_tram,
                    "trung_vi_o_qua_tai_cao_nhat": trung_vi_map.get(
                        muc_qua_tai
                    ),
                    "iqr_o_qua_tai_cao_nhat": iqr_map.get(muc_qua_tai),
                    "p90_o_qua_tai_cao_nhat": p90_map.get(muc_qua_tai),
                    "ty_le_vuot_nguong_o_qua_tai_cao_nhat": ty_le_map.get(
                        muc_qua_tai
                    ),
                }
            )

        co_ca_hai = [
            m for m in chi_tiet if m["tang_phut_low_len_very_high"] is not None
        ]
        du_mau = [m for m in co_ca_hai if m["du_mau_so_sanh"]]
        ung_vien_tang = du_mau if du_mau else co_ca_hai

        diem_nhan: dict[str, Any] = {}
        if ung_vien_tang:
            it_nhat = min(
                ung_vien_tang,
                key=lambda x: x["tang_phut_low_len_very_high"],
            )
            nhieu_nhat = max(
                ung_vien_tang,
                key=lambda x: x["tang_phut_low_len_very_high"],
            )
            diem_nhan["nhom_tang_it_nhat"] = {
                "nhom": it_nhat["nhom"],
                "tang_phut": it_nhat["tang_phut_low_len_very_high"],
            }
            diem_nhan["nhom_tang_nhieu_nhat"] = {
                "nhom": nhieu_nhat["nhom"],
                "tang_phut": nhieu_nhat["tang_phut_low_len_very_high"],
            }

        co_very_high = [
            m for m in chi_tiet if muc_rat_cao in m["trung_vi_theo_edv"]
        ]
        du_mau_vh = [
            m
            for m in co_very_high
            if m["so_benh_vien_theo_edv"].get(muc_rat_cao, 0) >= nguong_mau
        ]
        ung_vien_vh = du_mau_vh if du_mau_vh else co_very_high
        if ung_vien_vh:
            tot_nhat = min(
                ung_vien_vh,
                key=lambda x: (
                    x["trung_vi_theo_edv"][muc_rat_cao],
                    x["iqr_theo_edv"][muc_rat_cao],
                ),
            )
            cham_nhat = max(
                ung_vien_vh,
                key=lambda x: x["trung_vi_theo_edv"][muc_rat_cao],
            )
            diem_nhan["kiem_soat_tot_nhat_very_high"] = {
                "nhom": tot_nhat["nhom"],
                "trung_vi": tot_nhat["trung_vi_theo_edv"][muc_rat_cao],
                "iqr": tot_nhat["iqr_theo_edv"][muc_rat_cao],
                "p90": tot_nhat["p90_theo_edv"][muc_rat_cao],
                "ty_le_vuot_nguong": tot_nhat["ty_le_vuot_nguong_theo_edv"][
                    muc_rat_cao
                ],
                "so_benh_vien": tot_nhat["so_benh_vien_theo_edv"][
                    muc_rat_cao
                ],
            }
            diem_nhan["trung_vi_cao_nhat_very_high"] = {
                "nhom": cham_nhat["nhom"],
                "trung_vi": cham_nhat["trung_vi_theo_edv"][muc_rat_cao],
                "iqr": cham_nhat["iqr_theo_edv"][muc_rat_cao],
                "p90": cham_nhat["p90_theo_edv"][muc_rat_cao],
                "ty_le_vuot_nguong": cham_nhat["ty_le_vuot_nguong_theo_edv"][
                    muc_rat_cao
                ],
                "so_benh_vien": cham_nhat["so_benh_vien_theo_edv"][
                    muc_rat_cao
                ],
            }

        diem_nhan["nhom_khong_co_qua_tai_cao"] = [
            m["nhom"]
            for m in chi_tiet
            if muc_cao not in m["trung_vi_theo_edv"]
            and muc_rat_cao not in m["trung_vi_theo_edv"]
        ]

        return {"nhom_chi_tiet": chi_tiet, "diem_nhan": diem_nhan}

    def tra_loi_cau_hoi(self, df: pd.DataFrame) -> dict[str, object]:
        """Phan tich va tra loi day du cau hoi nghien cuu ve EDV va OP_18b.

        Tham so:
            df: DataFrame da lam sach hoac bang ED cap benh vien.

        Tra ve:
            Tu dien chua cac ket qua thong ke tong quan, so sanh theo hinh thuc
            so huu (Hospital Ownership), theo loai hinh (Hospital Type) va
            tom tat.

        Ngoai le:
            BangRongError: Neu df rong hoac khong co du lieu EDV/OP_18b hop le.
            ThieuCotError: Neu thieu cot bat buoc de trich xuat chi so cap cuu.
        """
        muc_pt = self._cau_hinh.lay_muc("phan_tich")
        muc_ls = self._cau_hinh.lay_muc("lam_sach")
        ma_edv = str(muc_pt.get("ma_edv", "EDV"))
        ma_cho_ed = str(muc_pt.get("ma_cho_ed", "OP_18b"))
        nguong_mau = self._cau_hinh.nguong_mau_toi_thieu
        nguong_cho_cao = self.nguong_cho_cao_phut
        thu_tu = self.thu_tu_edv
        anh_xa_nhom = muc_ls.get("nhom_so_huu", {})

        bang_ed = self.chuan_bi_bang_ed(
            df,
            ma_edv=ma_edv,
            ma_cho_ed=ma_cho_ed,
            thu_tu_edv=thu_tu,
            khoa_ghep=self._cau_hinh.khoa_ghep,
            anh_xa_nhom_so_huu=(
                anh_xa_nhom if isinstance(anh_xa_nhom, dict) else None
            ),
        )
        if bang_ed.empty:
            raise BangRongError(
                "Khong co benh vien nao co dong thoi EDV va OP_18b hop le."
            )

        self._so_benh_vien_hop_le = len(bang_ed)

        bang_tong_quan = self._tinh_thong_ke_nhom(
            bang_ed, [ma_edv], ma_cho_ed, nguong_cho_cao=nguong_cho_cao
        )
        ban_ghi_edv: list[dict[str, Any]] = []
        trung_vi_theo_muc: dict[str, float] = {}
        iqr_theo_muc: dict[str, float] = {}
        p90_theo_muc: dict[str, float] = {}
        ty_le_theo_muc: dict[str, float] = {}

        for dong in bang_tong_quan.itertuples(index=False):
            muc = str(getattr(dong, ma_edv))
            tv = round(float(dong.trung_vi), 2)
            iqr_val = round(float(dong.iqr), 2)
            p90_val = round(float(dong.p90), 2)
            ty_le_val = round(float(dong.ty_le_vuot_nguong), 2)

            trung_vi_theo_muc[muc] = tv
            iqr_theo_muc[muc] = iqr_val
            p90_theo_muc[muc] = p90_val
            ty_le_theo_muc[muc] = ty_le_val

            ban_ghi_edv.append(
                {
                    "edv": muc,
                    "so_benh_vien": int(dong.so_benh_vien),
                    "trung_vi": tv,
                    "trung_binh": round(float(dong.trung_binh), 2),
                    "do_lech_chuan": (
                        round(float(dong.do_lech_chuan), 2)
                        if pd.notna(dong.do_lech_chuan)
                        else None
                    ),
                    "q25": round(float(dong.q25), 2),
                    "q75": round(float(dong.q75), 2),
                    "iqr": iqr_val,
                    "p90": p90_val,
                    "ty_le_vuot_nguong": ty_le_val,
                    "min": round(float(dong.min), 2),
                    "max": round(float(dong.max), 2),
                }
            )

        muc_thap = thu_tu[0]
        muc_rat_cao = thu_tu[-1]
        tv_low = trung_vi_theo_muc.get(muc_thap)
        tv_vh = trung_vi_theo_muc.get(muc_rat_cao)
        tang_phut = (
            round(tv_vh - tv_low, 2)
            if tv_low is not None and tv_vh is not None
            else None
        )
        tang_phan_tram = (
            round((tv_vh - tv_low) / tv_low * 100.0, 2)
            if tv_low is not None and tv_vh is not None and tv_low > 0
            else None
        )

        tong_quan: dict[str, Any] = {
            "tong_benh_vien_hop_le": int(len(bang_ed)),
            "nguong_cho_cao_phut": nguong_cho_cao,
            "theo_edv": ban_ghi_edv,
            "trung_vi_low": tv_low,
            "trung_vi_very_high": tv_vh,
            "tang_phut_low_len_very_high": tang_phut,
            "tang_phan_tram_low_len_very_high": tang_phan_tram,
            "iqr_low": iqr_theo_muc.get(muc_thap),
            "iqr_very_high": iqr_theo_muc.get(muc_rat_cao),
            "p90_low": p90_theo_muc.get(muc_thap),
            "p90_very_high": p90_theo_muc.get(muc_rat_cao),
            "ty_le_vuot_nguong_low": ty_le_theo_muc.get(muc_thap),
            "ty_le_vuot_nguong_very_high": ty_le_theo_muc.get(muc_rat_cao),
        }

        kq_so_huu = self._tom_tat_theo_chieu(
            bang_ed,
            "Hospital Ownership",
            ma_edv,
            ma_cho_ed,
            thu_tu,
            nguong_mau,
            nguong_cho_cao,
        )
        kq_loai_hinh = self._tom_tat_theo_chieu(
            bang_ed,
            "Hospital Type",
            ma_edv,
            ma_cho_ed,
            thu_tu,
            nguong_mau,
            nguong_cho_cao,
        )

        tom_tat = self._tao_tom_tat_ket_luan(
            tong_quan=tong_quan,
            diem_nhan_so_huu=kq_so_huu["diem_nhan"],
            diem_nhan_loai_hinh=kq_loai_hinh["diem_nhan"],
        )

        return {
            "tong_quan": tong_quan,
            "theo_so_huu": kq_so_huu,
            "theo_loai_hinh": kq_loai_hinh,
            "tom_tat_ket_luan": tom_tat,
        }

    @staticmethod
    def _tao_tom_tat_ket_luan(
        tong_quan: dict[str, Any],
        diem_nhan_so_huu: dict[str, Any],
        diem_nhan_loai_hinh: dict[str, Any],
    ) -> str:
        """Tao chuoi tom tat ket luan tu cac chi so da tinh dong."""
        cac_cau: list[str] = []
        n_bv = tong_quan["tong_benh_vien_hop_le"]
        tv_low = tong_quan["trung_vi_low"]
        tv_vh = tong_quan["trung_vi_very_high"]
        tang = tong_quan["tang_phut_low_len_very_high"]
        phan_tram = tong_quan["tang_phan_tram_low_len_very_high"]

        if tv_low is not None and tv_vh is not None and tang is not None:
            cac_cau.append(
                f"Tren {n_bv} benh vien co du lieu EDV va OP_18b hop le, "
                f"thoi gian cho trung vi tang tu {tv_low} phut (muc low) len "
                f"{tv_vh} phut (muc very high), tuc tang them {tang} phut "
                f"(+{phan_tram}%)."
            )

        if "nhom_tang_it_nhat" in diem_nhan_so_huu:
            it_nhat = diem_nhan_so_huu["nhom_tang_it_nhat"]
            nhieu_nhat = diem_nhan_so_huu["nhom_tang_nhieu_nhat"]
            cac_cau.append(
                f"Theo hinh thuc so huu, nhom tang it nhat la "
                f"{it_nhat['nhom']} (+{it_nhat['tang_phut']} phut) trong khi "
                f"nhom tang manh nhat la {nhieu_nhat['nhom']} "
                f"(+{nhieu_nhat['tang_phut']} phut)."
            )

        if "kiem_soat_tot_nhat_very_high" in diem_nhan_so_huu:
            tot = diem_nhan_so_huu["kiem_soat_tot_nhat_very_high"]
            cac_cau.append(
                f"O muc qua tai very high, nhom {tot['nhom']} giu trung vi "
                f"thap nhat ({tot['trung_vi']} phut, IQR={tot['iqr']} phut)."
            )

        khong_cao = diem_nhan_loai_hinh.get("nhom_khong_co_qua_tai_cao", [])
        if khong_cao:
            cac_cau.append(
                "Theo loai hinh, cac nhom khong xuat hien o muc high/very "
                "high gom: " + ", ".join(khong_cao) + "."
            )

        return " ".join(cac_cau)

    def __len__(self) -> int:
        """Tra ve so benh vien hop le da duoc phan tich o lan gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen la so benh vien hop le (0 neu chua chay tra_loi_cau_hoi).

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return self._so_benh_vien_hop_le

    def __repr__(self) -> str:
        """Bieu dien chuoi chinh thuc cua doi tuong PhanTichBenhVien.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta PhanTichBenhVien va so benh vien da phan tich.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        ten_lop = type(self).__name__
        return (
            f"{ten_lop}(cau_hinh={self._cau_hinh!r}, "
            f"so_benh_vien_hop_le={self._so_benh_vien_hop_le})"
        )


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop cac chi so thong ke mo ta theo danh sach cot gom nhom.

    Tham so:
        df: DataFrame dau vao (da lam sach hoac bang ED cap benh vien).
        theo: Danh sach ten cot dung de gom nhom.

    Tra ve:
        DataFrame chua cac chi so thong ke mo ta theo tung nhom.

    Ngoai le:
        BangRongError: Neu df rong.
        ValueError: Neu 'theo' rong.
        ThieuCotError: Neu co cot trong 'theo' khong ton tai trong df.
    """
    return PhanTichBenhVien().tong_hop(df, theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Phan tich va tra loi day du cau hoi nghien cuu ve EDV va OP_18b.

    Tham so:
        df: DataFrame da lam sach hoac bang ED cap benh vien.

    Tra ve:
        Tu dien chua ket qua tong quan, so sanh theo so huu, loai hinh va
        tom tat.

    Ngoai le:
        BangRongError: Neu df rong hoac khong co du lieu EDV/OP_18b hop le.
        ThieuCotError: Neu thieu cot bat buoc.
    """
    return PhanTichBenhVien().tra_loi_cau_hoi(df)
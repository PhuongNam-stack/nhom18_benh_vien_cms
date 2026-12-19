"""Mo-dun lam sach du lieu y te va thong ke chat luong lam sach."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, LoiThongKeLamSachError

class TapThongKeLamSach:
    """Lop dong goi ket qua thong ke 4 nhom khuyet tat du lieu da xu ly."""

    def __init__(
        self,
        gia_tri_thieu: int = 0,
        ban_ghi_trung: int = 0,
        kieu_sai: int = 0,
        danh_muc_chuan_hoa: int = 0
    ) -> None:
        """Khoi tao bo thong ke voi 4 chi so nguyen khong am.
        
        Tham so:
            gia_tri_thieu: So o thieu hoac chuoi dai dien thieu phat hien o dau vao.
            ban_ghi_trung: So ban ghi trung lap da loai bo.
            kieu_sai: So o duoc chuyen doi kieu hoac loai vi sai mien gia tri.
            danh_muc_chuan_hoa: So o chuoi/danh muc duoc chuan hoa dinh dang.
            
        Tra ve:
            Khong co gia tri tra ve.
            
        Ngoai le:
            LoiThongKeLamSachError: Neu bat ky chi so nao nho hon 0.
        """

        cac_gia_tri = {
            "gia_tri_thieu": int(gia_tri_thieu),
            "ban_ghi_trung": int(ban_ghi_trung),
            "kieu_sai": int(kieu_sai),
            "danh_muc_chuan_hoa": int(danh_muc_chuan_hoa)
        }

        for ten, gt in cac_gia_tri.items():
            if gt < 0:
                raise LoiThongKeLamSachError(f"Chi so thong ke '{ten}' khong duoc am: {gt}")

        self._gia_tri_thieu: int = cac_gia_tri["gia_tri_thieu"]
        self._ban_ghi_trung: int = cac_gia_tri["ban_ghi_trung"]
        self._kieu_sai: int = cac_gia_tri["kieu_sai"]
        self._danh_muc_chuan_hoa: int = cac_gia_tri["danh_muc_chuan_hoa"]   

    @property 
    def gia_tri_thieu(self) -> int:
        """Tra ve so luong o gia tri thieu.
    
            Tham so:
                Khong co.
    
            Tra ve:
                So nguyen khong am bieu dien so o thieu da ghi nhan.
    
            Ngoai le:
                Khong phat sinh ngoai le.
            """
        return self._gia_tri_thieu

    @property
    def ban_ghi_trung(self) -> int:
        """Tra ve so luong ban ghi trung lap da khu.
        Tham so:
            Khong co.

        Tra ve:
            So nguyen khong am bieu dien so ban ghi trung da ghi nhan.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return self._ban_ghi_trung

    @property
    def kieu_sai(self) -> int:
        """Tra ve so luong o sai kieu hoac ngoai mien da xu ly.

            Tham so:
                Khong co.
    
            Tra ve:
                So nguyen khong am bieu dien so o sai kieu du lieu da ghi nhan.
    
            Ngoai le:
                Khong phat sinh ngoai le.
            """
        return self._kieu_sai

    @property
    def danh_muc_chuan_hoa(self) -> int:
        """Tra ve so luong o danh muc/chuoi da chuan hoa.
            Tham so:
                Khong co.
    
            Tra ve:
                So nguyen khong am bieu dien so o danh muc chua chuan hoa da ghi nhan.
    
            Ngoai le:
                Khong phat sinh ngoai le.
            """
        return self._danh_muc_chuan_hoa    

    def thanh_tu_dien(self) -> dict[str,int]:
        """Chuyen doi tuong thong ke thanh tu dien dung 4 khoa bat buoc.
        
        Tham so:
            Khong co tham so.
            
        Tra ve:
            Tu dien gom 4 khoa so nguyen: gia_tri_thieu, ban_ghi_trung,
            kieu_sai va danh_muc_chuan_hoa.
            
        Ngoai le:
            Khong phat sinh ngoai le.
        """

        return {
            "gia_tri_thieu": self._gia_tri_thieu,
            "ban_ghi_trung": self._ban_ghi_trung,
            "kieu_sai": self._kieu_sai,
            "danh_muc_chuan_hoa": self._danh_muc_chuan_hoa,
        }

    def __len__(self) -> int:
        """Tra ve tong so luong khuyet tat du lieu da ghi nhan qua 4 nhom.
        
        Tham so:
            Khong co tham so.
            
        Tra ve:
            Tong so nguyen cua 4 chi so thong ke.
            
        Ngoai le:
            Khong phat sinh ngoai le.
        """

        return (
            self._gia_tri_thieu
            + self._ban_ghi_trung
            + self._kieu_sai
            + self._danh_muc_chuan_hoa)

    def __eq__(self, k: object) -> bool:
        """So sanh bang theo noi dung giua hai TapThongKeLamSach.

        Tham so:
            k: Doi tuong can so sanh.

        Tra ve:
            True neu cung lop va cung ca 4 chi so; NotImplemented neu khac loai.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        if not isinstance(k, TapThongKeLamSach):
            return NotImplemented
        return (
            self._gia_tri_thieu == k._gia_tri_thieu
            and self._ban_ghi_trung == k._ban_ghi_trung
            and self._kieu_sai == k._kieu_sai
            and self._danh_muc_chuan_hoa == k._danh_muc_chuan_hoa
        )

    def __repr__(self) -> str:
        """Bieu dien chuoi go lai duoc cho doi tuong TapThongKeLamSach.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi bieu thuc khoi tao TapThongKeLamSach.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        ten_lop = type(self).__name__
        return (
            f"{ten_lop}(gia_tri_thieu={self._gia_tri_thieu}, "
            f"ban_ghi_trung={self._ban_ghi_trung}, "
            f"kieu_sai={self._kieu_sai}, "
            f"danh_muc_chuan_hoa={self._danh_muc_chuan_hoa})"
        )

class BoLamSachYTe:
    """Lop thuc hien lam sach va chuan hoa du lieu benh vien CMS.
    
    Su dung quan he chua (composition) voi doi tuong CauHinh de lay quy tac
    chuoi thieu, danh muc chuan, cot so va cot ngay thang.
    """

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Khoi tao bo lam voi do tuong cau hinh.
        
        Tham so:
            cau_hinh: Doi tuong CauHinh; neu None se tu dong nap tu cau_hinh.yaml.
            
        Tra ve:
            Khong co gia tri tra ve.
            
        Ngoai le:
            TepKhongTonTaiError: Neu khong tim thay tep cau_hinh.yaml mac dinh.
        """

        self._cau_hinh: CauHinh = (cau_hinh if cau_hinh is not None else CauHinh.tu_tep_yaml())

    @property 
    def cau_hinh(self) -> CauHinh:
        """Tra ve doi tuong CauHinh dang duoc su dung.
        
        Tham so:
            Khong co tham so dau vao.
            
        Tra ve:
            Doi tuong CauHinh cua bo lam sach.
            
        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return self._cau_hinh

    @property
    def so_quy_tac_danh_muc(self) -> int:
        """Tra ve tong so nhan chuan hoa danh muc khai bao trong cau hinh.

        Tham so:
            Khong co.

        Tra ve:
            Tong so quy tac cua Hospital Ownership va Hospital Type.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return (len(self._anh_xa_danh_muc("so_huu_chuan")) 
                + len(self._anh_xa_danh_muc("loai_hinh_chuan"))
        )

    @staticmethod
    def chuan_hoa_khoang_trang(chuoi: object) -> object:
        """Rut gon nhieu khoang trang lien tiep va bo khoang trang 2 dau.
        
        Tham so:
            chuoi: Gia tri can chuan hoa (neu la NaN/None se giu nguyen).
            
        Tra ve:
            Chuoi da chuan hoa hoac gia tri goc neu bi thieu.
            
        Ngoai le:
            Khong phat sinh ngoai le.
        """

        if pd.isna(chuoi):
            return np.nan
        return " ".join(str(chuoi).split())

    def _tap_chuoi_thieu_thuong(self) -> set[str]:
        """Lay tap cac chuoi dai dien gia tri thieu o dang chu thuong"""

        muc = self._cau_hinh.lay_muc("lam_sach")
        mac_dinh = ["Not Available", "Not Applicable", "N/A", "NA", "None", "Null", "--", ""]
        danh_sach = muc.get("chuoi_thieu", mac_dinh)
        return {str(gt).strip().lower() for gt in danh_sach}

    def _anh_xa_danh_muc(self, ten_khoa: str) -> dict[str, str]:
        """Tao bang anh xa tu chu thuong sang ten chuan trong cau hinh"""

        muc = self._cau_hinh.lay_muc("lam_sach")
        danh_sach = muc.get(ten_khoa, [])
        return {str(self.chuan_hoa_khoang_trang(gt)).lower(): str(gt) for gt in danh_sach}

    @staticmethod
    def _chuan_hoa_cot_chuoi(
        cot: pd.Series,
        chuoi_thieu: set[str],
    ) -> pd.Series:
        """Cat khoang trang va thay the chuoi thieu thanh NaN bang vector hoa .str."""
        da_cat = cot.astype("object").where(cot.notna(), np.nan)
        mask_hop_le = da_cat.notna()
        if not mask_hop_le.any():
            return da_cat

        gia_tri_sach = (
            da_cat[mask_hop_le]
            .astype(str)
            .str.strip()
            .str.replace(r"\s+", " ", regex=True))
        mask_thieu = gia_tri_sach.str.lower().isin(chuoi_thieu)
        gia_tri_sach = gia_tri_sach.where(~mask_thieu, np.nan)
        da_cat.loc[mask_hop_le] = gia_tri_sach
        return da_cat

    def _chuan_hoa_danh_muc(self, kq: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa gia tri cho cac cot danh muc va cot EDV theo phuong thuc vector hoa."""
        muc_ls = self._cau_hinh.lay_muc("lam_sach")
        muc_pt = self._cau_hinh.lay_muc("phan_tich")
        ma_edv = str(muc_pt.get("ma_edv", "EDV"))

        anh_xa_so_huu = self._anh_xa_danh_muc("so_huu_chuan")
        anh_xa_loai_hinh = self._anh_xa_danh_muc("loai_hinh_chuan")

        if "State" in kq.columns:
            mask = kq["State"].notna()
            kq.loc[mask, "State"] = kq.loc[mask, "State"].astype(str).str.upper()

        if "Emergency Services" in kq.columns:
            mask = kq["Emergency Services"].notna()
            es_goc = kq.loc[mask, "Emergency Services"].astype(str)
            es_lower = es_goc.str.lower()
            kq.loc[mask, "Emergency Services"] = np.where(
                es_lower == "yes",
                "Yes",
                np.where(es_lower == "no", "No", es_goc.str.title()),
            )

        if "Hospital Ownership" in kq.columns and anh_xa_so_huu:
            mask = kq["Hospital Ownership"].notna()
            goc = kq.loc[mask, "Hospital Ownership"].astype(str)
            kq.loc[mask, "Hospital Ownership"] = (
                goc.str.lower().map(anh_xa_so_huu).fillna(goc)
            )

        if "Hospital Type" in kq.columns and anh_xa_loai_hinh:
            mask = kq["Hospital Type"].notna()
            goc = kq.loc[mask, "Hospital Type"].astype(str)
            kq.loc[mask, "Hospital Type"] = (
                goc.str.lower().map(anh_xa_loai_hinh).fillna(goc)
            )

        if "ZIP Code" in kq.columns:
            kq["ZIP Code"] = kq["ZIP Code"].astype("object")
            mask = kq["ZIP Code"].notna()
            chuoi_zip = (
                kq.loc[mask, "ZIP Code"]
                .astype(str)
                .str.strip()
                .str.replace(r"^(\d+)\.0$", r"\1", regex=True)
            )
            la_so_ngan = chuoi_zip.str.isdigit() & (chuoi_zip.str.len() < 5)
            kq.loc[mask, "ZIP Code"] = np.where(
                la_so_ngan, chuoi_zip.str.zfill(5), chuoi_zip
            )

        if "EDV" in kq.columns:
            mask = kq["EDV"].notna()
            kq.loc[mask, "EDV"] = kq.loc[mask, "EDV"].astype(str).str.lower()

        if "Measure ID" in kq.columns and "Score" in kq.columns:
            mask_edv = kq["Measure ID"].eq(ma_edv) & kq["Score"].notna()
            kq.loc[mask_edv, "Score"] = (
                kq.loc[mask_edv, "Score"].astype(str).str.lower()
            )

        cot_danh_muc = muc_ls.get("cot_danh_muc", [])
        cot_bo_qua = (
            {"State", "Emergency Services"} 
            | set(muc_ls.get("cot_so", [])) 
            | set(muc_ls.get("cot_ngay", []))
        )

        for cot in cot_danh_muc:
            if cot in kq.columns and cot not in cot_bo_qua:
                kq[cot] = kq[cot].astype("object")
                mask = kq[cot].notna()
                kq.loc[mask, cot] = kq.loc[mask, cot].astype(str)

        return kq

    def _chuan_hoa_kieu_du_lieu(self, kq: pd.DataFrame) -> pd.DataFrame:
        """Chuyen doi kieu so, ngay thang va kiem tra mien gia tri hop le."""
        muc_ls = self._cau_hinh.lay_muc("lam_sach")
        muc_pt = self._cau_hinh.lay_muc("phan_tich")
        ma_edv = str(muc_pt.get("ma_edv", "EDV"))
        ma_cho_ed = str(muc_pt.get("ma_cho_ed", "OP_18b"))

        cot_so = set(muc_ls.get("cot_so", ["Sample", "Hospital overall rating"]))
        cot_khong_am = set(muc_ls.get("cot_khong_am", ["Sample"]))
        cot_ngay = set(muc_ls.get("cot_ngay", ["Start Date", "End Date"]))

        for cot in cot_so:
            if cot in kq.columns:
                kq[cot] = pd.to_numeric(kq[cot], errors="coerce").astype("float64")
                if cot in cot_khong_am:
                    kq.loc[kq[cot] < 0, cot] = np.nan

        mien_sao = muc_ls.get("mien_danh_gia_sao", [1, 5])
        sao_min, sao_max = float(mien_sao[0]), float(mien_sao[1])
        if "Hospital overall rating" in kq.columns:
            mask_ngoai_mien = (kq["Hospital overall rating"] < sao_min) | (
                kq["Hospital overall rating"] > sao_max
            )
            kq.loc[mask_ngoai_mien, "Hospital overall rating"] = np.nan

        for cot in cot_ngay:
            if cot in kq.columns and not pd.api.types.is_datetime64_any_dtype(
                kq[cot]
            ):
                kq[cot] = pd.to_datetime(kq[cot], format="mixed", errors="coerce")

        if "Measure ID" in kq.columns and "Score" in kq.columns:
            la_edv = kq["Measure ID"].eq(ma_edv)
            score_so = pd.to_numeric(
                kq["Score"].where(~la_edv), errors="coerce"
            ).astype("float64")

            tien_to_cho = str(muc_ls.get("tien_to_chi_so_cho", "OP_18"))
            la_chi_so_cho = kq["Measure ID"].astype(str).str.startswith(tien_to_cho)
            mask_am_cho = la_chi_so_cho & (score_so < 0)
            score_so = score_so.where(~mask_am_cho, np.nan)

            mask_khong_hop_le = (~la_edv) & kq["Score"].notna() & score_so.isna()
            kq.loc[mask_khong_hop_le, "Score"] = np.nan
            kq["Score_so"] = score_so

        if ma_cho_ed in kq.columns:
            kq[ma_cho_ed] = pd.to_numeric(
                kq[ma_cho_ed], errors="coerce"
            ).astype("float64")
            kq.loc[kq[ma_cho_ed] < 0, ma_cho_ed] = np.nan

        return kq
    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach DataFrame benh vien theo quy tac luy dang (idempotent).

        Ham tao ban sao doc lap, khong lam thay doi DataFrame dau vao va khong
        ghi tep tin ra dia. Goi hai lan lien tiep cho ket qua giong het nhau.

        Tham so:
            df: DataFrame dau vao can lam sach.

        Tra ve:
            DataFrame da duoc chuan hoa, khu trung va chuyen doi kieu dung.

        Ngoai le:
            BangRongError: Neu df dau vao rong.
        """
        if df.empty:
            raise BangRongError("Khong the lam sach DataFrame rong.")

        kq = df.copy(deep=True)
        chuoi_thieu = self._tap_chuoi_thieu_thuong()

        for cot in kq.columns:
            if pd.api.types.is_string_dtype(kq[cot]) or pd.api.types.is_object_dtype(kq[cot]):
                kq[cot] = self._chuan_hoa_cot_chuoi(kq[cot], chuoi_thieu)

        khoa_ghep = self._cau_hinh.khoa_ghep
        if khoa_ghep in kq.columns:
            kq = kq.dropna(subset=[khoa_ghep])

        kq = self._chuan_hoa_danh_muc(kq)
        kq = self._chuan_hoa_kieu_du_lieu(kq)

        if khoa_ghep in kq.columns and "Measure ID" in kq.columns:
            kq = kq.drop_duplicates(
                subset=[khoa_ghep, "Measure ID"], keep="first"
            )
        else:
            kq = kq.drop_duplicates(keep="first")

        return kq.reset_index(drop=True)

    def thong_ke_lam_sach(
        self,
        truoc: pd.DataFrame,
        sau: pd.DataFrame,
    ) -> dict[str, int]:
        """Thong ke so luong van de da duoc xu ly giua truoc va sau lam sach.

        Tham so:
            truoc: DataFrame truoc khi lam sach.
            sau: DataFrame sau khi lam sach.

        Tra ve:
            Tu dien gom dung 4 khoa so nguyen:
                - 'gia_tri_thieu'
                - 'ban_ghi_trung'
                - 'kieu_sai'
                - 'danh_muc_chuan_hoa'

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        chuoi_thieu = self._tap_chuoi_thieu_thuong()
        khoa_ghep = self._cau_hinh.khoa_ghep
        muc_pt = self._cau_hinh.lay_muc("phan_tich")
        ma_edv = str(muc_pt.get("ma_edv", "EDV"))

        gia_tri_thieu = 0
        for cot in truoc.columns:
            series = truoc[cot]
            so_nan = int(series.isna().sum())
            so_chuoi_thieu = 0
            if pd.api.types.is_string_dtype(series) or pd.api.types.is_object_dtype(
                series
            ):
                hop_le = series.dropna().astype(str).str.strip().str.lower()
                so_chuoi_thieu = int(hop_le.isin(chuoi_thieu).sum())
            gia_tri_thieu += so_nan + so_chuoi_thieu

        truoc_khop = truoc.copy()
        so_thieu_khoa = 0
        if khoa_ghep in truoc_khop.columns:
            s_khoa = self._chuan_hoa_cot_chuoi(truoc_khop[khoa_ghep], chuoi_thieu)
            mask_khoa = s_khoa.notna()
            so_thieu_khoa = int((~mask_khoa).sum())
            truoc_khop[khoa_ghep] = s_khoa
            truoc_khop = truoc_khop[mask_khoa]

        if khoa_ghep in truoc_khop.columns and "Measure ID" in truoc_khop.columns:
            truoc_khop["Measure ID"] = self._chuan_hoa_cot_chuoi(
                truoc_khop["Measure ID"], chuoi_thieu
            )
            truoc_khop = truoc_khop.drop_duplicates(
                subset=[khoa_ghep, "Measure ID"], keep="first"
            )
        else:
            truoc_khop = truoc_khop.drop_duplicates(keep="first")

        ban_ghi_trung = max(0, len(truoc) - so_thieu_khoa - len(sau))

        kieu_sai = 0
        danh_muc_chuan_hoa = 0

        if len(truoc_khop) == len(sau) and len(sau) > 0:
            t_idx = truoc_khop.reset_index(drop=True)
            s_idx = sau.reset_index(drop=True)

            cot_chung = [c for c in t_idx.columns if c in s_idx.columns]
            for cot in cot_chung:
                cot_t = t_idx[cot]
                cot_s = s_idx[cot]
                if not (
                    pd.api.types.is_string_dtype(cot_t)
                    or pd.api.types.is_object_dtype(cot_t)
                ):
                    continue

                t_str = cot_t.astype("object").where(cot_t.notna(), np.nan)
                mask_khac_nan = t_str.notna()
                if not mask_khac_nan.any():
                    continue

                t_clean_raw = t_str[mask_khac_nan].astype(str)
                mask_khong_sentinel = ~t_clean_raw.str.strip().str.lower().isin(
                    chuoi_thieu
                )
                idx_kiem_tra = t_clean_raw[mask_khong_sentinel].index

                if len(idx_kiem_tra) == 0:
                    continue

                kieu_thay_doi = pd.api.types.is_numeric_dtype(
                    cot_s
                ) or pd.api.types.is_datetime64_any_dtype(cot_s)

                if kieu_thay_doi:
                    kieu_sai += len(idx_kiem_tra)
                else:
                    s_tai_idx = cot_s.loc[idx_kiem_tra]
                    mask_bi_nan = s_tai_idx.isna()
                    kieu_sai += int(mask_bi_nan.sum())

                    idx_con_lai = idx_kiem_tra[~mask_bi_nan]
                    if len(idx_con_lai) > 0:
                        khac_nhau = (
                            t_str.loc[idx_con_lai].astype(str)
                            != cot_s.loc[idx_con_lai].astype(str)
                        )
                        danh_muc_chuan_hoa += int(khac_nhau.sum())

            if (
                "Measure ID" in s_idx.columns
                and "Score_so" in s_idx.columns
                and "Score" in t_idx.columns
                and "Score_so" not in t_idx.columns
            ):
                mask_so_score = s_idx["Measure ID"].ne(ma_edv) & t_idx[
                    "Score"
                ].notna()
                t_score_str = t_idx.loc[mask_so_score, "Score"].astype(str)
                khong_sentinel = ~t_score_str.str.strip().str.lower().isin(
                    chuoi_thieu
                )
                kieu_sai += int(khong_sentinel.sum())

        tap_thong_ke = TapThongKeLamSach(
            gia_tri_thieu=gia_tri_thieu,
            ban_ghi_trung=ban_ghi_trung,
            kieu_sai=kieu_sai,
            danh_muc_chuan_hoa=danh_muc_chuan_hoa,
        )
        return tap_thong_ke.thanh_tu_dien()

    def __repr__(self) -> str:
        """Bieu dien chuoi chinh thuc cua doi tuong BoLamSachYTe.
        
        Tham so:
            Khong co.
            
        Tra ve:
            Chuoi mo ta BoLamSachYTe va cau hinh.
            
        Ngoai le:
            Khong phat sinh ngoai le.
        """

        ten_lop = type(self).__name__
        return f"{ten_lop}(cau_hinh ={self._cau_hinh!r})"

    def __eq__(self, k:object) -> bool:
        """So sanh bang giua hai doi tuong BoLamSachYTe.
        
        Tham so:
            k: Doi tuong can so sanh.
            
        Tra ve:
            True neu cung lop va cung cau hinh; Not Implemented neu khac loai.
            
        Ngoai le:
            Khong phat sinh ngoai le.
        """
        if not isinstance(k, BoLamSachYTe):
            return NotImplemented
        return self._cau_hinh == k._cau_hinh

def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach va chuan hoa DataFrame benh vien theo tinh chat luy dang.

    Tham so:
        df: DataFrame dau vao can lam sach.

    Tra ve:
        DataFrame moi da duoc lam sach, khu trung va chuan hoa kieu du lieu.

    Ngoai le:
        BangRongError: Neu df dau vao rong.
    """
    return BoLamSachYTe().lam_sach(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thong ke so luong van de da duoc xu ly giua truoc va sau lam sach.

    Tham so:
        truoc: DataFrame truoc khi lam sach.
        sau: DataFrame sau khi lam sach.

    Tra ve:
        Tu dien co dung 4 khoa: 
            'gia_tri_thieu', 
            'ban_ghi_trung', 
            'kieu_sai', 
            'danh_muc_chuan_hoa'.

    Ngoai le:
        Khong phat sinh ngoai le.
    """
    return BoLamSachYTe().thong_ke_lam_sach(truoc, sau)
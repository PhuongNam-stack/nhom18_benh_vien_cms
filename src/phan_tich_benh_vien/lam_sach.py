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
            ValueError: Neu bat ky chi so nao nho hon 0.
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
            kieu_sai va danh_muc_chuan_hoa."""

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
            FileNotFoundError: Neu khong tim thay tep cau hinh.yaml mac dinh."""

        self._cau_hinh: CauHinh = (cau_hinh if cau_hinh is not None else CauHinh.tu_tep.yaml())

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
        return len(self._anh_xa_danh_muc("so_huu_chuan")) + len(self._anh_xa_danh_muc("loai_hinh_chuan"))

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
        return {str(self.chuan_khoang_trang(gt)).lower(): str(gt) for gt in danh_sach}

"""Mo-dun lam sach du lieu y te va thong ke chat luong lam sach."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError

class TapKeThongKeLamSach:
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
                raise ValueError(f"Chi so thong ke '{ten}' khong duoc am: {gt}")

        self._gia_tri_thieu: int = cac_gia_tri["gia_tri_thieu"]
        self._ban_ghi_trung: int = cac_gia_tri["ban_ghi_trung"]
        self._kieu_sai: int = cac_gia_tri["kieu_sai"]
        self._danh_muc_chuan_hoa: int = cac_gia_tri["danh_muc_chuan_hoa"]   


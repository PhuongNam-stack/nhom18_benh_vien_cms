"""Module nap va hop nhat du lieu tu 2 bang CMS cua benh vien"""

from pathlib import Path

import pandas as pd 

from .cau_hinh import CauHinh
from .lop_co_so import (
    BangRongError,
    BoNapCoSo,
    LoiKhoaGhepError,
    ThieuCotError
)

def _doc_csv_an_toan(duong_dan: Path) -> pd.DataFrame:
    """Doc du lieu tu tep CSV dang chuoi de giu nguyen ma dinh danh va phat hien bang rong.
    
    Tham so:
        duong_dan: Duong dan den tep CSV.
        
    Tra ve:
        DataFrame tho voi cac cot kieu chuoi (hoac NaN cho o rong).
        
    Ngoai le:
        BangRongError: Neu tep CSV dang rong hoac khong co dong du lieu nao. """

    try:
        df = pd.read_csv(duong_dan, dtype = str, keep_default_na = True, encoding = "utf-8-sig")
    except pd.errors.EmptyDataError as loi:
        raise BangRongError(f"Tep CSV rong, khong co du lieu {duong_dan}") from loi

    if df.empty:
        raise BangRongError(f"Bang du lieu rong, khong co ban ghi: {duong_dan}")

    return df

class BoNapBangChiSo(BoNapCoSo):
    """Bo nap du lieu cho bang chi so chat luong benh vien (Timely and Effective Care Hospital)."""

    COT_MAC_DINH: tuple[str, ...] = ("Facility ID", "Condition", "Measure ID", "Score")

    def __init__(
            self,
            duong_dan: str | Path,
            cot_bat_buoc: list[str] | tuple[str, ...] | None = None
        ) -> None:
        
        """Khoi tao bo nap bang chi so benh vien.
        
        Tham so:
            duong_dan: Duong dan den tep CSV bang chi so.
            cot_bat_buoc: Danh sach cot bat buoc; mac dinh dung COT_MAC_DINH
            
        Tra ve:
            Khong co gia tri tra ve.

        Ngoai le:
            FileNotFoundError: Neu tep duong_dan khong ton tai.
        """

        super().__init__(
            duong_dan = duong_dan,
            cot_bat_buoc = cot_bat_buoc if cot_bat_buoc is not None else self.COT_MAC_DINH
        )

    def doc_bang(self) -> pd.DataFrame:
        """Doc tep CSV bang chi so thang DataFrame chuoi.
        
        Tham so:
            Khong co
            
        Tra ve:
            DataFrame tho cua bang chi so benh vien.
            
        Ngoai le:
            BangRongError: Neu tep CSV dang rong.
        """

        return _doc_csv_an_toan(self.duong_dan)

    def kiem_tra_luoc_do(self, df: pd.DataFrame) -> None:
        """Kiem tra luoc do cot bat buoc tren bang chi so.
        
        Tham so:
            df: DataFrame vua duoc doc tu nguon.
            
        Tra ve:
            Khong tra ve gia tri 
            
        Ngoai le:
            BangRongError: Neu bang rong.
            ThieuCotError: Neu thieu cot bat buoc.
            CotToanThieuError: Neu cot bat buoc toan gia tri thieu.
        """
        
        self.kiem_tra_khung_du_lieu(df, self.cot_bat_buoc)

class BoNapThongTinBenhVien(BoNapCoSo):
    """Bo nap du lieu cho bang danh muc thong tin chung benh vien."""

    COT_MAC_DINH: tuple[str, ...] = ("Facility ID", "Hospital Type", "Hospital Ownership")

    def __init__(
        self,
        duong_dan: str | Path,
        cot_bat_buoc: list[str] | tuple[str, ...] | None = None
    ) -> None:
        """Khoi tao bo nap bang thong tin chung benh vien.
    
        Tham so:
            duong_dan: Duong dan den tep CSV danh muc benh vien.
            cot_bat_buoc: Danh sach cot bat buoc; mac dinh dung COT_MAC_DINH.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            FileNotFoundError: Neu tep duong_dan khong ton tai.
        """

        super().__init__(
            duong_dan=duong_dan,
            cot_bat_buoc=cot_bat_buoc if cot_bat_buoc is not None else self.COT_MAC_DINH
        )

    def doc_bang(self) -> pd.DataFrame:
            """Doc tep CSV danh muc benh vien thanh DataFrame chuoi.
    
            Tham so:
                Khong co.
    
            Tra ve:
                DataFrame tho cua bang thong tin benh vien.
    
            Ngoai le:
                BangRongError: Neu tep CSV rong.
            """
            return _doc_csv_an_toan(self.duong_dan)

    def kiem_tra_luoc_do(self, df: pd.DataFrame) -> None:
        """Kiem tra luoc do cot bat buoc tren bang danh muc benh vien.

        Tham so:
            df: DataFrame vua doc tu nguon CSV.

        Tra ve:
            Khong tra ve gia tri

        Ngoai le:
            BangRongError: Neu bang rong.
            ThieuCotError: Neu thieu cot bat buoc.
            CotToanThieuError: Neu cot bat buoc toan gia tri thieu.
        """
        self.kiem_tra_khung_du_lieu(df, self.cot_bat_buoc)    

class BoHopNhatDuLieu:
    """Lop thuc hien hop nhat bang chi so (trai) va danh muc benh vien (phai).

    Ap dung quan he chua (composition) voi hai doi tuong BoNapCoSo va khu trung
    khoa ghep o bang phai truoc khi left merge de dam bao khong nhan ban dong.
    """

    def __init__(
        self,
        bo_nap_chi_so: BoNapCoSo,
        bo_nap_benh_vien: BoNapCoSo,
        khoa_ghep: str = "Facility ID",
    ) -> None:
        """Khoi tao bo hop nhat tu hai bo nap du lieu doc lap.

        Tham so:
            bo_nap_chi_so: Bo nap bang chi so (bang trai).
            bo_nap_benh_vien: Bo nap bang danh muc benh vien (bang phai).
            khoa_ghep: Ten cot khoa dung de ghep hai bang.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            TypeError: Neu bo nap khong ke thua BoNapCoSo.
        """
        if not isinstance(bo_nap_chi_so, BoNapCoSo) or not isinstance(
            bo_nap_benh_vien, BoNapCoSo
        ):
            raise TypeError("Hai bo nap truyen vao phai ke thua BoNapCoSo.")
        
        self._bo_nap_chi_so: BoNapCoSo = bo_nap_chi_so
        self._bo_nap_benh_vien: BoNapCoSo = bo_nap_benh_vien
        self._khoa_ghep: str = khoa_ghep
        self._so_dong_gan_nhat: int = 0
        self._so_dong_khong_khop: int = 0

    @property
    def bo_nap_chi_so(self) -> BoNapCoSo:
        """Tra ve bo nap bang chi so (bang trai).

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong BoNapCoSo cua bang chi so.

        Ngoai le:
            Khong phat sinh ngoai le.
        """

        return self._bo_nap_chi_so

    @property
    def bo_nap_bang_benh_vien(self) -> BoNapCoSo:
        """Tra ve bo nap bang benh vien (bang phai).
        
        Tham so:
            Khong co tham so dau vao.
            
        Tra ve:
            Doi tuong BoNapCoSo cua bang benh vien.
        
        Ngoai le:
            Khong co ngoai le.
        """

        return self._bo_nap_benh_vien

    @property
    def khoa_ghep(self) -> str:
        """Tra ve ten cot khoa ghep giua hai bang.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi ten cot khoa ghep.

        Ngoai le:
            Khong phat sinh ngoai le.
        """

        return self._khoa_ghep   

    @property
    def so_dong_khong_khop(self) -> int:
        """Tra ve so dong bang trai khong tim thay khoa khop o bang phai.

        Tham so:
            Khong co

        Tra ve:
            So nguyen la so dong left_only o lan hop nhat gan nhat.

        Ngoai le:
            Khong phat sinh ngoai le
        """

        return self._so_dong_khong_khop  
    
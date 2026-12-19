"""Module nap va hop nhat du lieu tu 2 bang CMS cua benh vien"""
from __future__ import annotations
from pathlib import Path
import pandas as pd 

from .cau_hinh import CauHinh
from .lop_co_so import (
    BangRongError,
    BoNapCoSo,
    LoiKhoaGhepError,
    LoiKieuDuLieuError,
    TepKhongTonTaiError,
    ThieuCotError,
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
            TepKhongTonTaiError: Neu tep duong_dan khong ton tai.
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
            TepKhongTonTaiError: Neu tep duong_dan khong ton tai.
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
            LoiKieuDuLieuError: Neu bo nap khong ke thua BoNapCoSo.
        """
        if not isinstance(bo_nap_chi_so, BoNapCoSo) or not isinstance(
            bo_nap_benh_vien, BoNapCoSo
        ):
            raise LoiKieuDuLieuError("Hai bo nap truyen vao phai ke thua BoNapCoSo.")
        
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

    @staticmethod
    def _tim_cap_csv_trong_thu_muc(
        thu_muc_path: Path,
        cot_chi_so: tuple[str, ...],
        cot_benh_vien: tuple[str, ...],
    ) -> tuple[Path, Path]:
        """Tim hai tep CSV tuong ung bang chi so va bang benh vien theo header.

        Tham so:
            thu_muc_path: Thu muc chua cac tep CSV.
            cot_chi_so: Tap cot dac trung cua bang chi so
            cot_benh_vien: Tap cot dac trung cua bang danh muc benh vien.

        Tra ve:
            Cap duong dan (tep_chi_so, tep_benh_vien)

        Ngoai le:
            TepKhongTonTaiError: Neu khong tim du hai tep CSV phu hop.
        """
        tep_chi_so: Path | None = None
        tep_bv: Path | None = None

        for tep_csv in sorted(thu_muc_path.glob("*.csv")):
            try:
                tieu_de = set(pd.read_csv(tep_csv, nrows = 0, encoding ="utf-8-sig").columns)
            except pd.errors.EmptyDataError:
                continue

            if tep_chi_so is None and set(cot_chi_so).issubset(tieu_de):
                tep_chi_so = tep_csv
                continue
            if tep_bv is None and set(cot_benh_vien).issubset(tieu_de):
                tep_bv = tep_csv

        if tep_chi_so is None or tep_bv is None:
            raise TepKhongTonTaiError(
                f"Khong tim du 2 tep CSV CMS hop le trong thu muc: {thu_muc_path}"
            )
        return (tep_chi_so, tep_bv)

    @classmethod 
    def tu_thu_muc(
        cls,
        thu_muc: str | Path,
        cau_hinh: CauHinh | None = None
    ) -> BoHopNhatDuLieu:
        """Tu dong nhan dien hai tep CSV trong thu muc va tao BoHopNhatDuLieu.

        Tham so:
            thu_muc: Thu muc chua hai tep CSV nguon CMS.
            cau_hinh: Doi tuong CauHinh tuy chon de doc ten tep va cot bat buoc.

        Tra ve:
            Doi tuong BoHopNhatDuLieu san sang hop nhat.

        Ngoai le:
            TepKhongTonTaiError: Neu thu muc khong ton tai hoac thieu tep CSV phu hop.
        """
        thu_muc_path = Path(thu_muc)
        if not thu_muc_path.is_dir():
            raise TepKhongTonTaiError(f"Thu muc du lieu khong ton tai: {thu_muc_path}")

        ch = cau_hinh if cau_hinh is not None else CauHinh.tu_tep_yaml()
        cot_cfg = ch.lay_muc("cot_bat_buoc")

        cot_chi_so = tuple(cot_cfg.get("bang_chi_so", BoNapBangChiSo.COT_MAC_DINH))
        cot_benh_vien = tuple(cot_cfg.get("bang_benh_vien", BoNapThongTinBenhVien.COT_MAC_DINH))

        tep_chi_so_mac_dinh = thu_muc_path / ch.duong_dan_chi_so.name
        tep_bv_mac_dinh = thu_muc_path / ch.duong_dan_benh_vien.name

        if tep_chi_so_mac_dinh.is_file() and tep_bv_mac_dinh.is_file():
            tep_chi_so = tep_chi_so_mac_dinh
            tep_bv = tep_bv_mac_dinh
        else:
            tep_chi_so, tep_bv = cls._tim_cap_csv_trong_thu_muc(
                thu_muc_path, cot_chi_so, cot_benh_vien
            )

        bo_chi_so = BoNapBangChiSo(tep_chi_so, cot_bat_buoc=cot_chi_so)
        bo_bv = BoNapThongTinBenhVien(tep_bv, cot_bat_buoc=cot_benh_vien)
        return cls(bo_chi_so, bo_bv, khoa_ghep=ch.khoa_ghep)    

    @staticmethod
    def khu_trung_khoa_phai(
        df_phai: pd.DataFrame,
        khoa_ghep:str
    ) -> pd.DataFrame:
        """Loai bo cac dong trung khoa ghep o bang phai truoc khi left merge.

        Tham so:
            df_phai: DataFrame bang phai can khu trung khoa.
            khoa_ghep: Ten cot khoa chinh can giu duy nhat.

        Tra ve:
            Ban sao DataFrame bang phai chi giu ban ghi dau tien cho moi khoa hop le.

        Ngoai le:
            ThieuCotError: Neu bang phai khong co cot khoa_ghep.
        """
        if khoa_ghep not in df_phai.columns:
            raise ThieuCotError(f"Bang phai thieu cot khoa ghep: {khoa_ghep}")
        ket_qua = df_phai.dropna(subset=[khoa_ghep]).copy()
        ket_qua[khoa_ghep] = ket_qua[khoa_ghep].astype(str).str.strip()
        return ket_qua.drop_duplicates(subset=[khoa_ghep], keep="first").reset_index(
            drop=True
        )

    def hop_nhat(self) -> pd.DataFrame:
        """Doc va ghep trai hai bang theo khoa_ghep, giu nguyen so dong bang trai.

        Su dung chuan hoa khoa truoc khi noi, validate='many_to_one' va
        indicator=True de dem dong khong khop va ngan no dong im lang.

        Tham so:
            Khong co.

        Tra ve:
            DataFrame da hop nhat tu bang chi so va bang thong tin benh vien.

        Ngoai le:
            LoiDuLieuBenhVienError: Neu du lieu dau vao rong, thieu cot hoac no dong.
        """

        df_trai = self._bo_nap_chi_so.doc_du_lieu().copy()
        df_phai = self._bo_nap_benh_vien.doc_du_lieu().copy()

        if self._khoa_ghep not in df_trai.columns:
            raise ThieuCotError(f"Bang trai thieu cot khoa ghep {self._khoa_ghep}")

        mask_khoa_trai = df_trai[self._khoa_ghep].notna()
        df_trai.loc[mask_khoa_trai, self._khoa_ghep] = (
            df_trai.loc[mask_khoa_trai, self._khoa_ghep].astype(str).str.strip())

        df_phai_sach = self.khu_trung_khoa_phai(df_phai, self._khoa_ghep)
   
        cot_trung_ten = [
            cot
            for cot in df_phai_sach.columns
            if cot in df_trai.columns and cot != self._khoa_ghep
        ]
        if cot_trung_ten:
            df_phai_sach = df_phai_sach.drop(columns=cot_trung_ten)

        try:
            df_hop = df_trai.merge(
                df_phai_sach,
                on=self._khoa_ghep,
                how="left",
                validate="many_to_one",
                indicator=True,
            )
        except pd.errors.MergeError as loi:
            raise LoiKhoaGhepError(
                f"Khoa ghep '{self._khoa_ghep}' o bang phai khong duy nhat: {loi}"
            ) from loi

        if len(df_hop) != len(df_trai):
            raise LoiKhoaGhepError(
                f"Phep ghep lam thay doi so dong: {len(df_trai)} -> {len(df_hop)}"
            )

        self._so_dong_khong_khop = int((df_hop["_merge"] == "left_only").sum())
        df_hop = df_hop.drop(columns=["_merge"])
        self._so_dong_gan_nhat = len(df_hop)
        return df_hop 

    def __len__(self) -> int:
        """Tra ve so dong cua DataFrame sau lan hop nhat gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen la so ban ghi sau khi hop nhat (0 neu chua hop nhat).

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return self._so_dong_gan_nhat

    def __bool__(self) -> bool:
        """Dam bao doi tuong BoHopNhatDuLieu luon co gia tri logic True.

        Tranh bay ngam cua Bai 10: khi __len__() tra ve 0 truoc luc goi hop_nhat(),
        neu khong co __bool__() thi bool(bo_hop_nhat) se bi danh gia la False.

        Tham so:
            Khong co.

        Tra ve:
            Luon tra ve True cho doi tuong BoHopNhatDuLieu hop le.

        Ngoai le:
            Khong phat sinh ngoai le.
        """

        return True

    def __repr__(self) -> str:
        """Bieu dien chuoi chinh thuc cua doi tuong BoHopNhatDuLieu.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta hai bo nap va khoa ghep.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        ten_lop = type(self).__name__
        return (
            f"{ten_lop}(bo_nap_chi_so={self._bo_nap_chi_so!r}, "
            f"bo_nap_benh_vien={self._bo_nap_benh_vien!r}, "
            f"khoa_ghep={self._khoa_ghep!r})"
        )

    @classmethod
    def nap_tu_duong_dan(
        cls,
        duong_dan: str | Path,
        cau_hinh: CauHinh | None = None,
    ) -> pd.DataFrame:
        """Nap du lieu tu mot thu muc chua 2 tep CSV hoac tu mot tep CSV don le.

        Tham so:
            duong_dan: Duong dan den thu muc chua 2 tep du lieu hoac 1 tep CSV.
            cau_hinh: Doi tuong CauHinh tuy chon.

        Tra ve:
            DataFrame da doc (va da hop nhat neu duong_dan la thu muc).

        Ngoai le:
            TepKhongTonTaiError: Neu duong_dan khong ton tai.
            LoiDuLieuBenhVienError: Neu du lieu khong dat yeu cau luoc do.
        """
        thu_muc = Path(duong_dan)
        if not thu_muc.exists():
            raise TepKhongTonTaiError(f"Duong dan khong ton tai: {thu_muc}")

        if thu_muc.is_dir():
            bo_hop_nhat = cls.tu_thu_muc(thu_muc, cau_hinh=cau_hinh)
            return bo_hop_nhat.hop_nhat()

        try:
            cac_cot = set(
                pd.read_csv(thu_muc, nrows=0, encoding="utf-8-sig").columns
            )
        except pd.errors.EmptyDataError as loi:
            raise BangRongError(f"Tep CSV rong, khong co du lieu: {thu_muc}") from loi

        if set(BoNapBangChiSo.COT_MAC_DINH).issubset(cac_cot):
            return BoNapBangChiSo(thu_muc).doc_du_lieu()
        if set(BoNapThongTinBenhVien.COT_MAC_DINH).issubset(cac_cot):
            return BoNapThongTinBenhVien(thu_muc).doc_du_lieu()

        df_kiem_tra = _doc_csv_an_toan(thu_muc)
        BoNapCoSo.kiem_tra_khung_du_lieu(df_kiem_tra, ["Facility ID"])
        return df_kiem_tra


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap du lieu tu thu muc chua 2 tep CSV CMS hoac tu 1 tep CSV don le.

    Tham so:
        duong_dan: Duong dan toi thu muc chua 2 tep CSV CMS hoac 1 tep CSV.

    Tra ve:
        DataFrame da doc (va da left-merge theo Facility ID neu la thu muc).

    Ngoai le:
        TepKhongTonTaiError: Neu duong_dan khong ton tai hoac thieu tep CSV.
        LoiDuLieuBenhVienError: Neu du lieu vi pham luoc do.
    """
    return BoHopNhatDuLieu.nap_tu_duong_dan(duong_dan)
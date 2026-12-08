"""Mo-dun quan ly cau hinh cho he thong phan tich du lieu benh vien CMS."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import LoiCauHinhError, TepKhongTonTaiError


class CauHinh:
    """Lop dong goi va truy xuat cau hinh tu tep YAML.

    Thuoc tinh:
        du_lieu: Ban sao tu dien cau hinh da nap tu tep YAML.
        khoa_ghep: Ten cot khoa dung de ghep hai bang CMS.
    """

    MAC_DINH_TEN_TEP: str = "cau_hinh.yaml"

    def __init__(
        self,
        du_lieu_cau_hinh: dict[str, Any],
        thu_muc_goc_du_an: str | Path | None = None,
    ) -> None:
        """Khoi tao doi tuong CauHinh tu tu dien cau hinh.

        Tham so:
            du_lieu_cau_hinh: Tu dien chua cac nhom tham so cau hinh.
            thu_muc_goc_du_an: Thu muc goc du an; mac dinh la thu muc hien tai.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiCauHinhError: Neu du_lieu_cau_hinh khong phai dict hoac bi rong.
        """
        if not isinstance(du_lieu_cau_hinh, dict) or not du_lieu_cau_hinh:
            raise LoiCauHinhError("Du lieu cau hinh phai la tu dien khac rong.")
        self._du_lieu: dict[str, Any] = dict(du_lieu_cau_hinh)
        if thu_muc_goc_du_an is not None:
            self._thu_muc_goc = Path(thu_muc_goc_du_an).resolve()
        else:
            self._thu_muc_goc = Path.cwd().resolve()

    @classmethod
    def tu_tep_yaml(cls, duong_dan: str | Path | None = None) -> CauHinh:
        """Nap cau hinh tu tep YAML tren dia.

        Tham so:
            duong_dan: Duong dan den tep YAML; neu None se tim cau_hinh.yaml
                o thu muc goc du an.

        Tra ve:
            Doi tuong CauHinh da duoc khoi tao.

        Ngoai le:
            TepKhongTonTaiError: Neu tep YAML khong ton tai.
            LoiCauHinhError: Neu noi dung YAML khong hop le hoac rong.
        """
        if duong_dan is None:
            goc_du_an = Path(__file__).resolve().parents[2]
            tep_yaml = goc_du_an / cls.MAC_DINH_TEN_TEP
        else:
            tep_yaml = Path(duong_dan).resolve()
            goc_du_an = tep_yaml.parent

        if not tep_yaml.is_file():
            raise TepKhongTonTaiError(f"Khong tim thay tep cau hinh: {tep_yaml}")

        try:
            with tep_yaml.open("r", encoding="utf-8") as tep:
                noi_dung = yaml.safe_load(tep)
        except yaml.YAMLError as loi:
            raise LoiCauHinhError(
                f"Loi cu phap YAML trong tep '{tep_yaml}': {loi}"
            ) from loi

        if not isinstance(noi_dung, dict) or not noi_dung:
            raise LoiCauHinhError(f"Noi dung tep cau hinh khong hop le: {tep_yaml}")

        return cls(du_lieu_cau_hinh=noi_dung, thu_muc_goc_du_an=goc_du_an)

    def giai_quyet_duong_dan(self, duong_dan_tuong_doi: str | Path) -> Path:
        """Chuyen duong dan tuong doi trong cau hinh thanh duong dan tuyet doi.

        Tham so:
            duong_dan_tuong_doi: Duong dan tuong doi hoac tuyet doi.

        Tra ve:
            Doi tuong Path da chuan hoa.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        duong_dan = Path(duong_dan_tuong_doi)
        if duong_dan.is_absolute(): 
            return duong_dan
        return self._thu_muc_goc / duong_dan

    @property
    def du_lieu(self) -> dict[str, Any]:
        """Tra ve ban sao nong cua tu dien cau hinh.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien chua toan bo cau hinh.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return dict(self._du_lieu)

    @property
    def khoa_ghep(self) -> str:
        """Tra ve ten cot khoa dung de ghep hai bang CMS.

        Tham so:
            Khong co.

        Tra ve:
            Ten cot khoa ghep (mac dinh 'Facility ID').

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return str(self.lay_muc("du_lieu").get("khoa_ghep", "Facility ID"))

    @property
    def duong_dan_chi_so(self) -> Path:
        """Tra ve duong dan den tep CSV bang chi so benh vien.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong Path toi tep chi so.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        muc = self.lay_muc("du_lieu")
        return self.giai_quyet_duong_dan(
            muc.get("tep_chi_so", "data/raw/Timely_and_Effective_Care-Hospital.csv")
        )

    @property
    def duong_dan_benh_vien(self) -> Path:
        """Tra ve duong dan den tep CSV danh muc benh vien.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong Path toi tep danh muc benh vien.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        muc = self.lay_muc("du_lieu")
        return self.giai_quyet_duong_dan(
            muc.get("tep_benh_vien", "data/raw/Hospital_General_Information.csv")
        )

    @property
    def thu_tu_edv(self) -> list[str]:
        """Tra ve danh sach cac muc quy mo EDV theo thu tu tang dan.

        Tham so:
            Khong co.

        Tra ve:
            Danh sach chuoi thu tu EDV.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        muc = self.lay_muc("phan_tich")
        return list(muc.get("thu_tu_edv", ["low", "medium", "high", "very high"]))

    @property
    def nguong_cho_cao_phut(self) -> float:
        """Tra ve nguong thoi gian cho cao (phut) de danh gia qua tai.

        Tham so:
            Khong co.

        Tra ve:
            So thuc nguong cho cao tinh bang phut (mac dinh 180.0).

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        muc = self.lay_muc("phan_tich")
        return float(muc.get("nguong_cho_cao_phut", 180.0))

    @property
    def nguong_mau_toi_thieu(self) -> int:
        """Tra ve co mau toi thieu cho moi phan nhom so sanh.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen co mau toi thieu (mac dinh 5).

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        muc = self.lay_muc("phan_tich")
        return int(muc.get("nguong_mau_toi_thieu", 5))

    @property
    def dpi_bieu_do(self) -> int:
        """Tra ve do phan giai DPI dung khi xuat bieu do PNG.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen DPI (toi thieu 150).

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        muc = self.lay_muc("dau_ra")
        return max(150, int(muc.get("dpi_bieu_do", 200)))

    @property
    def seed(self) -> int:
        """Tra ve gia tri seed co dinh dung cho tinh tai lap.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen seed (mac dinh 20262).

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        muc = self.lay_muc("du_an")
        return int(muc.get("seed", 20262))

    def lay_muc(self, ten_muc: str) -> dict[str, Any]:
        """Lay mot nhom cau hinh con theo ten khoa.

        Tham so:
            ten_muc: Ten khoa cap cao nhat trong YAML (vi du: 'lam_sach').

        Tra ve:
            Tu dien cua nhom cau hinh tuong ung (hoac tu dien rong neu khong co).

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        gia_tri = self._du_lieu.get(ten_muc, {})
        return dict(gia_tri) if isinstance(gia_tri, dict) else {}

    def __getitem__(self, khoa: str) -> Any:
        """Truy cap mot nhom hoac khoa cau hinh bang cu phap ngoac vuong.

        Tham so:
            khoa: Ten khoa cap cao nhat trong cau hinh.

        Tra ve:
            Gia tri cau hinh (tra ban sao nong neu la dict hoac list).

        Ngoai le:
            KeyError: Neu khoa khong ton tai trong cau hinh.
        """
        if khoa not in self._du_lieu:
            raise KeyError(f"Khong tim thay khoa cau hinh: {khoa!r}")
        gia_tri = self._du_lieu[khoa]
        if isinstance(gia_tri, dict):
            return dict(gia_tri)
        if isinstance(gia_tri, list):
            return list(gia_tri)
        return gia_tri

    def __contains__(self, khoa: object) -> bool:
        """Kiem tra su ton tai cua mot khoa trong cau hinh qua toan tu 'in'.

        Tham so:
            khoa: Ten khoa can kiem tra.

        Tra ve:
            True neu khoa ton tai, nguoc lai False.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return khoa in self._du_lieu

    def __repr__(self) -> str:
        """Bieu dien chuoi chinh thuc cua doi tuong CauHinh.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta doi tuong CauHinh.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        ten_lop = type(self).__name__
        return (
            f"{ten_lop}(thu_muc_goc={self._thu_muc_goc!r}, "
            f"nhom={list(self._du_lieu.keys())!r})"
        )

    def __eq__(self, k: object) -> bool:
        """So sanh bang giua hai doi tuong CauHinh.

        Tham so:
            k: Doi tuong can so sanh.

        Tra ve:
            True neu cung lop va cung du lieu cau hinh; NotImplemented neu khac loai.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        if not isinstance(k, CauHinh):
            return NotImplemented
        return self._du_lieu == k._du_lieu and self._thu_muc_goc == k._thu_muc_goc
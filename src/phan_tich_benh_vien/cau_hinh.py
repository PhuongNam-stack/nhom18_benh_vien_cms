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

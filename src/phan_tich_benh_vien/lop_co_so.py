"""Mo-dun dinh nghia he thong ngoai le, bo trang tri va lop truu tuong BoNapCoSo."""

from __future__ import annotations

import functools
from abc import ABC, abstractmethod
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pandas as pd


class LoiDuLieuBenhVienError(Exception):
    """Ngoai le goc cho cac loi lien quan den du lieu benh vien CMS."""


class TepKhongTonTaiError(LoiDuLieuBenhVienError, FileNotFoundError):
    """Ngoai le khi duong dan tep du lieu khong ton tai."""


class BangRongError(LoiDuLieuBenhVienError):
    """Ngoai le khi bang du lieu nap vao khong co dong nao."""


class ThieuCotError(LoiDuLieuBenhVienError):
    """Ngoai le khi bang du lieu thieu mot hoac nhieu cot bat buoc."""


class CotToanThieuError(LoiDuLieuBenhVienError):
    """Ngoai le khi mot cot bat buoc bi thieu toan bo gia tri (100% NaN)."""


class LoiCauHinhError(LoiDuLieuBenhVienError, ValueError):
    """Ngoai le khi tep hoac noi dung cau hinh YAML khong hop le."""


class LoiKhoaGhepError(LoiDuLieuBenhVienError):
    """Ngoai le khi khoa ghep giua hai bang bi trung hoac gay no dong."""


class LoiThongKeLamSachError(LoiDuLieuBenhVienError, ValueError):
    """Ngoai le khi chi so thong ke lam sach khong hop le (vi du gia tri am)."""


class LoiKieuDuLieuError(LoiDuLieuBenhVienError, TypeError):
    """Ngoai le khi doi tuong truyen vao khong dung kieu mong doi."""


def kiem_cot(*cot_can: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Bo trang tri co tham so kiem tra cac cot bat buoc ngay o cua vao ham.

    Tham so:
        *cot_can: Danh sach ten cac cot bat buoc trong DataFrame dau vao.

    Tra ve:
        Ham trang tri boc ham muc tieu va bao toan ten, docstring qua wraps.

    Ngoai le:
        ThieuCotError: Neu DataFrame khac rong nhung thieu cot trong cot_can.
    """

    def trang_tri(f: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(f)
        def boc(*a: Any, **kw: Any) -> Any:
            df: pd.DataFrame | None = None
            if a and isinstance(a[0], pd.DataFrame):
                df = a[0]
            elif len(a) >= 2 and isinstance(a[1], pd.DataFrame):
                df = a[1]
            elif isinstance(kw.get("df"), pd.DataFrame):
                df = kw["df"]

            if df is not None and not df.empty:
                thieu = [c for c in cot_can if c not in df.columns]
                if thieu:
                    raise ThieuCotError(
                        f"{f.__name__} thieu cot: {', '.join(thieu)}"
                    )
            return f(*a, **kw)

        return boc

    return trang_tri


class BoNapCoSo(ABC):
    """Lop co so truu tuong cho cac bo nap du lieu tu tep tin.

    Thuoc tinh:
        duong_dan: Duong dan den tep du lieu nguon.
        cot_bat_buoc: Bo ten cac cot bat buoc phai co trong bang.
    """

    def __init__(
        self,
        duong_dan: str | Path,
        cot_bat_buoc: list[str] | tuple[str, ...] | None = None,
    ) -> None:
        """Khoi tao bo nap co so voi duong dan tep va danh sach cot bat buoc.

        Tham so:
            duong_dan: Duong dan den tep du lieu can doc.
            cot_bat_buoc: Danh sach ten cac cot bat buoc phai ton tai.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            TepKhongTonTaiError: Neu duong_dan khong ton tai hoac khong phai tep.
        """
        tep = Path(duong_dan)
        if not tep.is_file():
            raise TepKhongTonTaiError(f"Khong tim thay tep du lieu: {tep}")
        self._duong_dan: Path = tep
        self._cot_bat_buoc: tuple[str, ...] = (
            () if cot_bat_buoc is None else tuple(cot_bat_buoc)
        )

    @property
    def duong_dan(self) -> Path:
        """Tra ve duong dan tep du lieu nguon.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong Path cua tep nguon.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return self._duong_dan

    @property
    def cot_bat_buoc(self) -> tuple[str, ...]:
        """Tra ve bo cac ten cot bat buoc can kiem tra khi nap du lieu.

        Tham so:
            Khong co.

        Tra ve:
            Tuple chua ten cac cot bat buoc.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return self._cot_bat_buoc

    @staticmethod
    def kiem_tra_khung_du_lieu(
        df: pd.DataFrame,
        cot_bat_buoc: list[str] | tuple[str, ...],
    ) -> None:
        """Kiem tra tinh hop le co ban cua DataFrame sau khi doc.

        Tham so:
            df: DataFrame can kiem tra.
            cot_bat_buoc: Cac cot bat buoc phai co mat va khong toan thieu.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            BangRongError: Neu df co 0 dong.
            ThieuCotError: Neu thieu bat ky cot nao trong cot_bat_buoc.
            CotToanThieuError: Neu co cot bat buoc toan gia tri bi thieu (NaN).
        """
        if df.empty:
            raise BangRongError("Bang du lieu rong, khong co ban ghi nao.")

        cot_thieu = [cot for cot in cot_bat_buoc if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(
                f"Thieu cac cot bat buoc trong du lieu: {', '.join(cot_thieu)}"
            )

        cot_toan_nan = [cot for cot in cot_bat_buoc if df[cot].isna().all()]
        if cot_toan_nan:
            raise CotToanThieuError(
                "Cac cot bat buoc bi thieu toan bo gia tri: "
                f"{', '.join(cot_toan_nan)}"
            )

    @abstractmethod
    def doc_bang(self) -> pd.DataFrame:
        """Doc bang du lieu tho tu nguon tep tin.

        Tham so:
            Khong co.

        Tra ve:
            DataFrame tho doc duoc tu nguon.

        Ngoai le:
            BangRongError: Neu tep khong co ban ghi nao.
        """
        ...

    @abstractmethod
    def kiem_tra_luoc_do(self, df: pd.DataFrame) -> None:
        """Kiem tra luoc do va rang buoc du lieu tren bang da doc.

        Tham so:
            df: DataFrame vua doc tu nguon.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiDuLieuBenhVienError: Neu bang vi pham luoc do hoac khoa.
        """
        ...

    def doc_du_lieu(self) -> pd.DataFrame:
        """Phuong thuc khung doc bang roi kiem tra luoc do qua da hinh.

        Tham so:
            Khong co.

        Tra ve:
            DataFrame da duoc doc va xac thuc hop le.

        Ngoai le:
            LoiDuLieuBenhVienError: Neu du lieu vi pham rang buoc luoc do.
        """
        df = self.doc_bang()
        self.kiem_tra_luoc_do(df)
        return df

    def __repr__(self) -> str:
        """Bieu dien chuoi chinh thuc cua bo nap co so.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta ten lop va duong dan tep.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        ten_lop = type(self).__name__
        return (
            f"{ten_lop}(duong_dan={self._duong_dan!r}, "
            f"cot_bat_buoc={self._cot_bat_buoc!r})"
        )

    def __eq__(self, k: object) -> bool:
        """So sanh hai bo nap du lieu cung lop.

        Tham so:
            k: Doi tuong can so sanh.

        Tra ve:
            True neu cung lop, cung duong dan va cung danh sach cot bat buoc;
            NotImplemented neu khac loai.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        if type(self) is not type(k):
            return NotImplemented
        return (
            self._duong_dan.resolve() == k._duong_dan.resolve()
            and self._cot_bat_buoc == k._cot_bat_buoc
        )
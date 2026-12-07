"""Mo-dun dinh nghia he thong ngoai le, bo trang tri va lop truu tuong BoNapCoSo."""

from __future__ import annotations

import functools
from collections.abc import Callable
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
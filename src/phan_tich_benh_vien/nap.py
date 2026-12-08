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
    
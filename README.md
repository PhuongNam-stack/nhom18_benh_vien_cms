# Phân tích thời gian chờ khoa cấp cứu tại bệnh viện Hoa Kỳ (CMS) — Nhóm 18

## Câu hỏi phân tích

> Khi quy mô lưu lượng khoa cấp cứu (`EDV`) tăng từ mức thấp (`low`) lên rất cao (`very high`), thời gian chờ trung vị (`OP_18b`) tăng thêm bao nhiêu phút, và mức tăng cũng như khả năng kiểm soát thời gian chờ ở cùng mức quá tải khác nhau thế nào giữa các hình thức sở hữu (`Hospital Ownership`) và các loại hình bệnh viện (`Hospital Type`)?

## Nguồn dữ liệu

Dự án sử dụng **2 nguồn dữ liệu công khai** từ cổng dữ liệu y tế của Trung tâm Dịch vụ Medicare & Medicaid Hoa Kỳ (**CMS Provider Data Catalog** — <https://data.cms.gov/provider-data/topics/hospitals>). Dữ liệu thuộc giấy phép công khai của Chính phủ Hoa Kỳ (*Public Domain / U.S. Government Works*), được phép dùng cho mục đích học tập và không chứa thông tin định danh cá nhân.

| Nguồn dữ liệu | Tệp trong `data/raw/` | Kích thước | Số dòng × Số cột | Mô tả |
| :--- | :--- | :---: | :---: | :--- |
| Timely and Effective Care - Hospital | `data/raw/Timely_and_Effective_Care-Hospital.csv` | ~33 MB | 138.084 × 16 | Bảng chỉ số chất lượng chăm sóc kịp thời và hiệu quả (chứa `EDV`, `OP_18b`, `Sample`, `Start Date`, `End Date`) |
| Hospital General Information | `data/raw/Hospital_General_Information.csv` | ~1,4 MB | 5.419 × 38 | Danh mục thông tin chung của bệnh viện (chứa `Hospital Type`, `Hospital Ownership`, `Emergency Services`, `Hospital overall rating`) |

Hai bảng được hợp nhất bằng phép `left merge` theo khóa `Facility ID` (đã khử trùng khóa phải và giữ nguyên chữ số `0` ở đầu mã). Chi tiết ý nghĩa, đơn vị và miền giá trị của từng cột xem tại `tai_lieu/tu_dien_du_lieu.md`.

## Cách chạy

### 1. Chuẩn bị dữ liệu thô

Tải 2 tệp CSV từ CMS Provider Data Catalog (<https://data.cms.gov/provider-data/topics/hospitals>) — mục *Timely and Effective Care - Hospital* và *Hospital General Information* — rồi đặt đúng tên vào thư mục `data/raw/`:

- `data/raw/Timely_and_Effective_Care-Hospital.csv`
- `data/raw/Hospital_General_Information.csv`

*(Không sửa trực tiếp bất kỳ tệp nào trong `data/raw/`.)*

### 2. Tạo môi trường ảo và cài đặt thư viện

```bash
python3 -m venv .venv
source .venv/bin/activate        # Trên Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Chạy kiểm thử đơn vị (không cần mạng, không cần thư mục `data/`)

```bash
pytest -q
```

### 4. Chạy chương trình chính

Chạy toàn bộ pipeline (nạp → làm sạch → phân tích → vẽ biểu đồ):

```bash
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

Hoặc chạy riêng từng giai đoạn:

```bash
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

## Cấu trúc thư mục

```text
nhom18_benh_vien_cms/
|-- README.md                       # Bản mô tả dự án (8 mục bắt buộc)
|-- PHAN_CONG.md                    # Bảng phân công thành viên
|-- requirements.txt                # Danh sách thư viện, ghim phiên bản chính xác
|-- pyproject.toml                  # Cấu hình pytest (thêm src/ vào đường dẫn import)
|-- cau_hinh.yaml                   # Toàn bộ đường dẫn, ngưỡng, danh sách cột và seed
|-- chay.py                         # Điểm vào duy nhất của chương trình (CLI)
|-- .gitignore                      # Loại data/, .venv/, __pycache__/, ket_qua/
|-- data/
|   |-- raw/                        # Dữ liệu gốc CMS, CHỈ ĐỌC
|   |-- external/                   # Dữ liệu ngoài (dự án không cần nguồn ngoài bổ sung)
|   |-- interim/                    # Dữ liệu trung gian sinh ra từ mã
|   `-- processed/                  # Dữ liệu sạch dùng cho khâu phân tích
|-- src/
|   `-- phan_tich_benh_vien/
|       |-- __init__.py             # Xuất 6 hàm giao diện công khai bắt buộc
|       |-- cau_hinh.py             # Lớp CauHinh đọc và kiểm tra cau_hinh.yaml
|       |-- lop_co_so.py            # Lớp trừu tượng BoNapCoSo và hệ thống ngoại lệ
|       |-- nap.py                  # Các lớp nạp và hợp nhất dữ liệu CSV
|       |-- lam_sach.py             # Lớp làm sạch và thống kê làm sạch
|       |-- phan_tich.py            # Lớp tổng hợp thống kê và trả lời câu hỏi
|       `-- bieu_do.py              # Lớp vẽ và lưu 4 biểu đồ PNG
|-- tests/
|   |-- du_lieu_mau/                # Tệp dữ liệu mẫu nhỏ (< 100 KB) cho kiểm thử
|   |-- test_nap.py
|   |-- test_lam_sach.py
|   |-- test_phan_tich.py
|   `-- test_bieu_do.py
|-- notebooks/
|   `-- 1.0-khao-sat-ban-dau.ipynb  # Notebook khảo sát dữ liệu ban đầu
|-- ket_qua/
|   |-- hinh/                       # 4 biểu đồ kết quả định dạng PNG (200 DPI)
|   |-- bang/                       # Bảng tổng hợp kết quả định dạng CSV
|   |-- tom_tat.json                # Các số liệu chính (mã hóa UTF-8)
|   `-- nhat_ky.log                 # Nhật ký chạy pipeline bằng logging
`-- tai_lieu/
    |-- BAO_CAO.pdf                 # Báo cáo đồ án
    |-- SLIDE.pdf                   # Tệp trình chiếu bảo vệ
    `-- tu_dien_du_lieu.md          # Từ điển dữ liệu cho cả 2 bảng và các cột dẫn xuất
```

## Danh sách lớp

| Tên lớp | Tệp chứa | Trách nhiệm |
| :--- | :--- | :--- |
| `CauHinh` | `src/phan_tich_benh_vien/cau_hinh.py` | Đọc tệp `cau_hinh.yaml`, kiểm tra tính hợp lệ và cung cấp tham số, đường dẫn cho toàn bộ hệ thống. |
| `BoNapCoSo` | `src/phan_tich_benh_vien/lop_co_so.py` | Lớp trừu tượng (`abc.ABC`) định nghĩa giao diện chung cho các bộ nạp dữ liệu và kiểm tra lược đồ cơ bản. |
| `LoiDuLieuBenhVienError` | `src/phan_tich_benh_vien/lop_co_so.py` | Lớp ngoại lệ gốc kế thừa từ `Exception` cho toàn bộ lỗi nghiệp vụ của chương trình. |
| `TepKhongTonTaiError` | `src/phan_tich_benh_vien/lop_co_so.py` | Báo lỗi khi tệp dữ liệu đầu vào hoặc tệp cấu hình không tồn tại trên đĩa. |
| `BangRongError` | `src/phan_tich_benh_vien/lop_co_so.py` | Báo lỗi khi DataFrame đầu vào hoặc bảng sau khi lọc không có dòng dữ liệu nào. |
| `ThieuCotError` | `src/phan_tich_benh_vien/lop_co_so.py` | Báo lỗi khi bảng dữ liệu thiếu một hoặc nhiều cột bắt buộc theo cấu hình. |
| `CotToanThieuError` | `src/phan_tich_benh_vien/lop_co_so.py` | Báo lỗi khi một cột bắt buộc chứa toàn bộ giá trị thiếu (`NaN`). |
| `LoiCauHinhError` | `src/phan_tich_benh_vien/lop_co_so.py` | Báo lỗi khi nội dung tệp YAML sai cú pháp, rỗng hoặc thiếu khóa cấu hình hợp lệ. |
| `LoiKhoaGhepError` | `src/phan_tich_benh_vien/lop_co_so.py` | Báo lỗi khi không thể ghép hai bảng do khóa ghép không hợp lệ hoặc vi phạm ràng buộc. |
| `LoiThongKeLamSachError` | `src/phan_tich_benh_vien/lop_co_so.py` | Báo lỗi khi giá trị thống kê làm sạch không phải số nguyên không âm hoặc sai kiểu. |
| `LoiKieuDuLieuError` | `src/phan_tich_benh_vien/lop_co_so.py` | Báo lỗi khi đối tượng truyền vào không đúng kiểu mong đợi (ví dụ bộ nạp không kế thừa `BoNapCoSo`). |
| `BoNapBangChiSo` | `src/phan_tich_benh_vien/nap.py` | Lớp con của `BoNapCoSo`, chuyên đọc và kiểm tra lược đồ bảng chỉ số `Timely_and_Effective_Care-Hospital.csv`. |
| `BoNapThongTinBenhVien` | `src/phan_tich_benh_vien/nap.py` | Lớp con của `BoNapCoSo`, chuyên đọc và kiểm tra lược đồ bảng danh mục `Hospital_General_Information.csv`. |
| `BoHopNhatDuLieu` | `src/phan_tich_benh_vien/nap.py` | Khử trùng khóa phải và hợp nhất bảng chỉ số với danh mục bệnh viện bằng `left merge` theo `Facility ID`. |
| `TapThongKeLamSach` | `src/phan_tich_benh_vien/lam_sach.py` | Đóng gói và kiểm định 4 chỉ số thống kê làm sạch (`gia_tri_thieu`, `ban_ghi_trung`, `kieu_sai`, `danh_muc_chuan_hoa`). |
| `BoLamSachYTe` | `src/phan_tich_benh_vien/lam_sach.py` | Thực hiện toàn bộ quy trình làm sạch dữ liệu y tế (không sửa DataFrame gốc, đảm bảo tính lũy đẳng) và đếm thống kê làm sạch. |
| `PhanTichBenhVien` | `src/phan_tich_benh_vien/phan_tich.py` | Chuẩn bị bảng khoa cấp cứu, tổng hợp thống kê mô tả (trung vị, IQR, P90, tỷ lệ vượt ngưỡng) và trả lời câu hỏi nghiên cứu. |
| `BoVeBieuDo` | `src/phan_tich_benh_vien/bieu_do.py` | Tạo và lưu 4 biểu đồ phân tích PNG ở độ phân giải cao từ dữ liệu sạch và kết quả tổng hợp. |
| `QuyTrinhDuAn` | `chay.py` | Điều phối 4 giai đoạn của pipeline, ghi nhật ký `nhat_ky.log` và xuất tệp tổng hợp `ket_qua/tom_tat.json`. |

## Quyết định làm sạch dữ liệu

Số liệu dưới đây khớp với `thong_ke_lam_sach` trên bộ dữ liệu gốc (`so_dong_tho = 138.084`, `so_dong_sach = 138.084`):

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| :--- | :--- | :--- |
| **Giá trị thiếu dạng chuỗi** (`"Not Available"`, `"Not Applicable"`, `"N/A"`, `"--"`, `""`, ...) — **1.343.271 ô** được quy đổi | Quy đổi toàn bộ chuỗi thiếu theo danh sách trong `cau_hinh.yaml` về `NaN`; chỉ loại dòng nếu thiếu khóa chính (`Facility ID`, `Measure ID`), không `dropna()` trên toàn bảng. | Nếu xóa mọi dòng có `NaN` ở bất kỳ cột nào sẽ mất hơn 58% bảng, vì nhiều chỉ số không áp dụng cho mọi bệnh viện; giữ `NaN` giúp lọc chính xác khi tách riêng `EDV` và `OP_18b`. |
| **Bản ghi trùng và khóa ghép** — **0 dòng trùng** theo cặp `(Facility ID, Measure ID)` sau khi khử trùng khóa phải | Khử trùng bảng danh mục bệnh viện theo `Facility ID` trước khi `left merge` (`validate="many_to_one"`), sau đó kiểm tra trùng cặp `(Facility ID, Measure ID)` và giữ bản ghi đầu tiên. | Nếu không khử trùng khóa phải trước khi ghép sẽ gây nhân bản dòng một cách âm thầm và làm sai lệch mọi thống kê tổng hợp; giữ bước kiểm tra để đảm bảo đúng khi chạy trên dữ liệu khác. |
| **Sai kiểu dữ liệu và cột hỗn hợp** (`Score` lẫn nhãn `EDV` với số, `Sample`/`Hospital overall rating` dạng chuỗi, `Start Date`/`End Date` dạng chuỗi, `ZIP Code`/`Facility ID` mất chữ số `0` đầu) — **476.549 ô** được xử lý | Đọc `Facility ID` và `ZIP Code` dạng chuỗi (bỏ hậu tố `.0`, đệm `zfill(5)`); tách giá trị định lượng của `Score` sang `Score_so` (`float64`); ép `Sample >= 0` và `Hospital overall rating` trong `[1, 5]` (ngoài miền → `NaN`); chuyển cột ngày sang `datetime64`. | Nếu ép cả cột `Score` thành số sẽ mất nhãn `EDV` (`low` – `very high`); nếu để `ZIP Code`/`Facility ID` dạng số nguyên sẽ mất chữ số `0` đầu ở 352 – 854 bệnh viện, làm hỏng khóa ghép. |
| **Danh mục chưa chuẩn hóa** (khoảng trắng thừa, sai chữ hoa/thường ở `EDV`, `State`, `Hospital Type`, `Hospital Ownership`, `Emergency Services`) — **3.474 ô** được chuẩn hóa | Gộp khoảng trắng liên tiếp, chuẩn hóa `EDV` về chữ thường hợp lệ (`low`, `medium`, `high`, `very high`), `State` về chữ in hoa, và ánh xạ `Hospital Type`/`Hospital Ownership` về danh mục chuẩn trong `cau_hinh.yaml`. | Nếu không chuẩn hóa trước khi `groupby`, cùng một nhóm (ví dụ `"Very  High"` và `"very high"`, hoặc `"proprietary "` và `"Proprietary"`) sẽ bị tách thành nhiều nhóm khác nhau, làm sai lệch kết quả so sánh. |

## Kết quả chính

Kết quả tổng hợp trên **3.772 bệnh viện** có dữ liệu `EDV` và `OP_18b` hợp lệ (tương ứng đầu ra của `tra_loi_cau_hoi` và `ket_qua/tom_tat.json`):

- **Mức tăng chung theo quy mô `EDV`:**
  - `low` (`n = 1.608`): trung vị **120,0 phút** (IQR `36,0` phút, P90 `164,0` phút, tỷ lệ vượt ngưỡng `>= 180` phút: **5,04%**).
  - `medium` (`n = 911`): trung vị **166,0 phút** (IQR `52,0` phút, P90 `216,0` phút, tỷ lệ vượt ngưỡng: **37,54%**).
  - `high` (`n = 551`): trung vị **191,0 phút** (IQR `61,0` phút, P90 `252,0` phút, tỷ lệ vượt ngưỡng: **58,26%**).
  - `very high` (`n = 702`): trung vị **192,5 phút** (IQR `70,0` phút, P90 `269,0` phút, tỷ lệ vượt ngưỡng: **61,11%**).
  - Khi `EDV` tăng từ `low` lên `very high`, thời gian chờ trung vị tăng thêm **+72,5 phút (+60,42%)**; tỷ lệ bệnh viện vượt ngưỡng 180 phút tăng từ **5,04%** lên **61,11%**.
- **Theo hình thức sở hữu (`Hospital Ownership`):**
  - Nhóm tăng ít nhất (đủ mẫu so sánh): **Proprietary** (**+9,0 phút**); ở mức quá tải `very high` giữ trung vị thấp nhất (**137,5 phút**, IQR `52,5` phút, tỷ lệ vượt ngưỡng **18,37%**, `n = 98`).
  - Nhóm tăng mạnh nhất: **Government - State** (**+121,0 phút**); ở mức `very high` có trung vị cao nhất (**222,0 phút**, IQR `83,0` phút, P90 `291,0` phút, tỷ lệ vượt ngưỡng **80,95%**, `n = 21`).
- **Theo loại hình bệnh viện (`Hospital Type`):**
  - **Acute Care Hospitals** (`n = 2.704`): trung vị tăng từ **132,0 phút** (`low`) lên **193,0 phút** (`very high`), tức tăng **+61,0 phút / +46,21%**; tỷ lệ vượt ngưỡng ở mức `very high` là **61,29%**.
  - **Critical Access Hospitals** (`n = 1.039`): chỉ xuất hiện ở mức `low` (`114,0` phút, `n = 1.008`) và `medium` (`134,0` phút, `n = 31`), không có bệnh viện nào ở mức `high`/`very high`.
- **4 biểu đồ xuất ra trong `ket_qua/hinh/` (200 DPI):**
  - `ket_qua/hinh/01_thoi_gian_cho_theo_edv.png`
  - `ket_qua/hinh/02_muc_tang_theo_so_huu.png`
  - `ket_qua/hinh/03_phan_bo_va_kiem_soat_theo_loai_hinh.png`
  - `ket_qua/hinh/04_kiem_soat_qua_tai_heatmap.png`

## Môi trường

- **Phiên bản Python đã chạy thử:** `Python 3.13.15`
- **Hệ điều hành đã chạy thử:** `macOS 27.0.1`
- **Giá trị seed cố định:** `20262` (khai báo trong `cau_hinh.yaml`)
- **Thư viện chính** (ghim đầy đủ trong `requirements.txt`): `pandas==3.1.1`, `numpy==2.5.4`, `matplotlib==3.11.2`, `seaborn==0.13.2`, `PyYAML==6.0.3`, `pytest==9.2.0`

# Bảng Phân Công Công Việc – Nhóm 18

**Dự án:** Phân tích thời gian chờ khoa cấp cứu tại bệnh viện Hoa Kỳ (dữ liệu CMS)

---

## 1. Bảng tổng hợp phân công

| Thành viên | Họ tên | MSSV | Phần phụ trách | Tệp phụ trách |
| :--- | :--- | :--- | :--- | :--- |
| **Thành viên 1 (TV1)** | `HoangNam` | `24280085` | Hạ tầng lõi, cấu hình và điều phối chương trình chính (CLI & pipeline) | `cau_hinh.yaml`, `src/phan_tich_benh_vien/lop_co_so.py`, `src/phan_tich_benh_vien/cau_hinh.py`, `chay.py` |
| **Thành viên 2 (TV2)** | `Đỗ Phương Nam` | `24280084` | Khởi tạo dự án, khám phá dữ liệu, từ điển dữ liệu, nạp & hợp nhất dữ liệu, làm sạch dữ liệu, giao diện công khai và kiểm thử nạp / làm sạch | `requirements.txt`, `notebooks/1.0-khao-sat-ban-dau.ipynb`, `tai_lieu/tu_dien_du_lieu.md`, `src/phan_tich_benh_vien/nap.py`, `src/phan_tich_benh_vien/lam_sach.py`, `src/phan_tich_benh_vien/__init__.py`, `tests/du_lieu_mau/*`, `tests/test_nap.py`, `tests/test_lam_sach.py` |
| **Thành viên 3 (TV3)** | `Phan Đình Phong` | `24280097` | Phân tích dữ liệu, trực quan hóa dữ liệu và kiểm thử phân tích / biểu đồ | `src/phan_tich_benh_vien/phan_tich.py`, `src/phan_tich_benh_vien/bieu_do.py`, `tests/test_phan_tich.py`, `tests/test_bieu_do.py` |

---

## 2. Chi tiết công việc từng thành viên

### Thành viên 1 — `HoangNam`
- **Cấu hình dự án** (`cau_hinh.yaml`, `src/phan_tich_benh_vien/cau_hinh.py`):
  - Khai báo đường dẫn dữ liệu, đầu ra và các tham số phân tích, làm sạch.
  - Xây dựng lớp `CauHinh` đọc tệp YAML, truy xuất thuộc tính, nhóm cấu hình và các toán tử truy cập/so sánh.
- **Hạ tầng nền tảng** (`src/phan_tich_benh_vien/lop_co_so.py`):
  - Xây dựng hệ thống ngoại lệ tùy chỉnh, bộ trang trí `kiem_cot` và lớp trừu tượng `BoNapCoSo`.
- **Điều phối pipeline** (`chay.py`):
  - Xây dựng giao diện dòng lệnh CLI (`argparse`), hệ thống ghi nhật ký (`logging`) và lớp `QuyTrinhDuAn` điều phối các giai đoạn nạp, làm sạch, vẽ biểu đồ và xuất `tom_tat.json`.

### Thành viên 2 — `Đỗ Phương Nam`
- **Khởi tạo dự án & tài liệu** (`requirements.txt`, `notebooks/1.0-khao-sat-ban-dau.ipynb`, `tai_lieu/tu_dien_du_lieu.md`):
  - Khởi tạo cấu trúc thư mục, môi trường thư viện và khung các tệp kiểm thử.
  - Khảo sát dữ liệu ban đầu và biên soạn từ điển dữ liệu cho cả 2 nguồn CMS cùng các cột dẫn xuất.
- **Nạp & hợp nhất dữ liệu** (`src/phan_tich_benh_vien/nap.py`):
  - Xây dựng `BoNapBangChiSo`, `BoNapThongTinBenhVien`, `BoHopNhatDuLieu` (đọc CSV an toàn, kiểm tra lược đồ, khử trùng khóa phải, ghép bảng) và hàm công khai `nap_du_lieu`.
- **Làm sạch & thống kê làm sạch** (`src/phan_tich_benh_vien/lam_sach.py`):
  - Xây dựng `TapThongKeLamSach`, `BoLamSachYTe` (chuẩn hóa giá trị thiếu, khoảng trắng, danh mục, `ZIP Code`, kiểu số/ngày, đảm bảo lũy đẳng và không sửa DataFrame gốc) cùng các hàm `lam_sach`, `thong_ke_lam_sach`.
- **Giao diện công khai & kiểm thử** (`src/phan_tich_benh_vien/__init__.py`, `tests/du_lieu_mau/*`, `tests/test_nap.py`, `tests/test_lam_sach.py`):
  - Hoàn thiện giao diện công khai của package.
  - Tạo bộ dữ liệu mẫu và xây dựng kiểm thử đơn vị cho mô-đun nạp và làm sạch.

### Thành viên 3 — `Phan Đình Phong`
- **Phân tích dữ liệu** (`src/phan_tich_benh_vien/phan_tich.py`):
  - Xây dựng mô-đun phân tích thống kê thời gian chờ khoa cấp cứu (`OP_18b`) theo quy mô lưu lượng (`EDV`), hình thức sở hữu và loại hình bệnh viện.
- **Trực quan hóa dữ liệu** (`src/phan_tich_benh_vien/bieu_do.py`):
  - Xây dựng lớp `BoVeBieuDo`, chuẩn hóa dữ liệu vẽ, tổng hợp thống kê nhóm `EDV`, thiết lập phong cách và lưu biểu đồ PNG.
  - Xây dựng 4 biểu đồ phân tích: hộp tổng quan theo `EDV`, hộp phân tầng theo loại hình bệnh viện, heatmap trung vị theo hình thức sở hữu, và dumbbell chênh lệch theo bang/khu vực.
  - Hoàn thiện phương thức điều phối và hàm công khai `ve_bieu_do`.
- **Kiểm thử phân tích & biểu đồ** (`tests/test_phan_tich.py`, `tests/test_bieu_do.py`):
  - Xây dựng bộ kiểm thử đơn vị cho mô-đun phân tích và lớp `BoVeBieuDo`.

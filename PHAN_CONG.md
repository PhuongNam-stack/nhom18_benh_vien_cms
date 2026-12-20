# Bảng Phân Công Công Việc – Nhóm 18

**Dự án:** Phân tích thời gian chờ khoa cấp cứu tại bệnh viện Hoa Kỳ (dữ liệu CMS)

---

## 1. Bảng tổng hợp phân công và số commit

| MSSV | Họ tên | Các mô-đun và lớp phụ trách | Số commit |
| :--- | :--- | :--- | :---: |
| `24280085` | Võ Hoàng Nam (`HoangNam`) | Cấu hình và hạ tầng lõi (`cau_hinh.yaml`; lớp `CauHinh` trong `src/phan_tich_benh_vien/cau_hinh.py`; lớp trừu tượng `BoNapCoSo` và 9 lớp ngoại lệ trong `src/phan_tich_benh_vien/lop_co_so.py`); điểm vào CLI và lớp điều phối `QuyTrinhDuAn` (`chay.py`) | **22** |
| `24280084` | Đỗ Phương Nam (`Phương Nam` / `Do Phuong Nam`) | Khởi tạo dự án (`requirements.txt`, `pyproject.toml`), khảo sát dữ liệu (`notebooks/1.0-khao-sat-ban-dau.ipynb`), từ điển dữ liệu (`tai_lieu/tu_dien_du_lieu.md`); nạp và hợp nhất (`BoNapBangChiSo`, `BoNapThongTinBenhVien`, `BoHopNhatDuLieu` trong `src/phan_tich_benh_vien/nap.py`); làm sạch (`TapThongKeLamSach`, `BoLamSachYTe` trong `src/phan_tich_benh_vien/lam_sach.py`); giao diện công khai (`src/phan_tich_benh_vien/__init__.py`), dữ liệu mẫu và kiểm thử (`tests/test_nap.py`, `tests/test_lam_sach.py`) | **73** |
| `24280097` | Phan Đình Phong (`Phan Dinh Phong` / `phong12x`) | Phân tích thống kê và trả lời câu hỏi (`PhanTichBenhVien` trong `src/phan_tich_benh_vien/phan_tich.py`); trực quan hóa 4 biểu đồ PNG (`BoVeBieuDo` trong `src/phan_tich_benh_vien/bieu_do.py`); kiểm thử phân tích và biểu đồ (`tests/test_phan_tich.py`, `tests/test_bieu_do.py`) | **48** |

---

## 2. Chi tiết công việc từng thành viên

### Thành viên 1 — Võ Hoàng Nam (`24280085`)
- **Cấu hình dự án** (`cau_hinh.yaml`, `src/phan_tich_benh_vien/cau_hinh.py`):
  - Khai báo tập trung đường dẫn dữ liệu, đầu ra và các tham số phân tích, làm sạch, `seed`.
  - Xây dựng lớp `CauHinh` đọc tệp YAML, truy xuất thuộc tính, nhóm cấu hình và các toán tử truy cập/so sánh (`__getitem__`, `__contains__`, `__eq__`, `__repr__`).
- **Hạ tầng nền tảng** (`src/phan_tich_benh_vien/lop_co_so.py`):
  - Xây dựng cây ngoại lệ tùy chỉnh kế thừa từ `LoiDuLieuBenhVienError(Exception)` và lớp trừu tượng `BoNapCoSo(ABC)`.
- **Điều phối pipeline** (`chay.py`):
  - Xây dựng giao diện dòng lệnh CLI (`argparse`), hệ thống ghi nhật ký (`logging`) và lớp `QuyTrinhDuAn` điều phối 4 giai đoạn nạp, làm sạch, phân tích, vẽ biểu đồ và xuất `ket_qua/tom_tat.json`.

### Thành viên 2 — Đỗ Phương Nam (`24280084`)
- **Khởi tạo dự án & tài liệu** (`requirements.txt`, `notebooks/1.0-khao-sat-ban-dau.ipynb`, `tai_lieu/tu_dien_du_lieu.md`):
  - Khởi tạo cấu trúc thư mục, ghim phiên bản thư viện môi trường ảo và khung kiểm thử.
  - Khảo sát dữ liệu ban đầu và biên soạn từ điển dữ liệu cho cả 2 nguồn CMS cùng các cột dẫn xuất.
- **Nạp & hợp nhất dữ liệu** (`src/phan_tich_benh_vien/nap.py`):
  - Xây dựng `BoNapBangChiSo`, `BoNapThongTinBenhVien`, `BoHopNhatDuLieu` (đọc CSV an toàn, kiểm tra lược đồ, khử trùng khóa phải, ghép bảng) và hàm công khai `nap_du_lieu`.
- **Làm sạch & thống kê làm sạch** (`src/phan_tich_benh_vien/lam_sach.py`):
  - Xây dựng `TapThongKeLamSach`, `BoLamSachYTe` (chuẩn hóa giá trị thiếu, khoảng trắng, danh mục, `ZIP Code`, kiểu số/ngày, đảm bảo lũy đẳng và không sửa DataFrame gốc) cùng các hàm `lam_sach`, `thong_ke_lam_sach`.
- **Giao diện công khai & kiểm thử** (`src/phan_tich_benh_vien/__init__.py`, `tests/du_lieu_mau/*`, `tests/test_nap.py`, `tests/test_lam_sach.py`):
  - Xuất 6 hàm giao diện công khai bắt buộc của package.
  - Tạo bộ dữ liệu mẫu dưới 100 KB và xây dựng kiểm thử đơn vị (bao gồm 3 ca biên và kiểm thử bất biến) cho mô-đun nạp và làm sạch.

### Thành viên 3 — Phan Đình Phong (`24280097`)
- **Phân tích dữ liệu** (`src/phan_tich_benh_vien/phan_tich.py`):
  - Xây dựng lớp `PhanTichBenhVien` chuẩn bị bảng cấp cứu, tính thống kê mô tả vector hóa bằng NumPy (`trung_vi`, `iqr`, `p90`, tỷ lệ vượt ngưỡng 180 phút) theo `EDV`, `Hospital Ownership`, `Hospital Type` cùng các hàm `tong_hop`, `tra_loi_cau_hoi`.
- **Trực quan hóa dữ liệu** (`src/phan_tich_benh_vien/bieu_do.py`):
  - Xây dựng lớp `BoVeBieuDo` và hàm công khai `ve_bieu_do` xuất 4 biểu đồ PNG độ phân giải cao: phân bố `OP_18b` theo `EDV`, quỹ đạo & mức tăng theo hình thức sở hữu, phân bố & cơ cấu lưu lượng theo loại hình bệnh viện, và bản đồ nhiệt kép Trung vị – `IQR`.
- **Kiểm thử phân tích & biểu đồ** (`tests/test_phan_tich.py`, `tests/test_bieu_do.py`):
  - Xây dựng bộ kiểm thử đơn vị cho mô-đun phân tích và trực quan hóa biểu đồ.

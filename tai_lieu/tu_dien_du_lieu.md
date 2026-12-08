# Từ Điển Dữ Liệu – Dự Án Bệnh Viện CMS (Nhóm 18)

## 1. Bảng 1: `Timely_and_Effective_Care-Hospital.csv`
Bảng chỉ số chất lượng chăm sóc cấp cứu và điều trị kịp thời (138.084 dòng, 16 cột); cột "Kiểu dữ liệu" là kiểu Pandas tự nhận diện khi đọc thô.

| Tên cột | Kiểu dữ liệu | Ý nghĩa | Giá trị hợp lệ/Khoảng giá trị | Khuyết tật dữ liệu và cách xử lý | Ví dụ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Facility ID` | str (khoá chính kép cùng `Measure ID`) | Mã định danh duy nhất của bệnh viện CMS | Chuỗi 6 ký tự (XXXXXX); 4.658 mã duy nhất | 0%; mã có chữ số '0' ở đầu → bắt buộc đọc dạng `str` | 010001 |
| `Facility Name` | str | Tên bệnh viện | Chuỗi ký tự | 0% | ASCENSION SETON SMITHVILLE |
| `Address` | str | Địa chỉ bệnh viện | Chuỗi ký tự | 0% | 1201 Hill Rd |
| `City/Town` | str | Thành phố / thị trấn | Chuỗi ký tự | 0% | SMITHVILLE |
| `State` | str | Mã viết tắt 2 chữ cái của bang Hoa Kỳ | Chuỗi 2 ký tự | 0% | TX |
| `ZIP Code` | int64 | Mã bưu chính | Chuỗi 5 chữ số | 0%; Pandas tự đọc thành `int64` làm mất số `0` đầu ở 8.566 dòng (352 bệnh viện) → đọc dạng `str`, bỏ hậu tố `.0`, đệm `zfill(5)` | 78957 |
| `County/Parish` | str | Hạt / quận hành chính nơi bệnh viện đặt trụ sở | Chuỗi ký tự in hoa; 1.549 giá trị | 0% | BASTROP |
| `Telephone Number` | str | Số điện thoại liên hệ của bệnh viện | Chuỗi 14 ký tự dạng `(XXX) XXX-XXXX` | 0%; không dùng trong phân tích | (512) 237-3214 |
| `Condition` | str | Nhóm lĩnh vực / tình trạng lâm sàng của chỉ số | 6 nhóm: `Electronic Clinical Quality Measure`, `Emergency Department`, `Sepsis Care`, `Healthcare Personnel Vaccination`, `Colonoscopy care`, `Cataract surgery outcome` | 0%; dùng `Emergency Department` để lọc nhóm chỉ số cấp cứu | Emergency Department |
| `Measure ID` | str (khoá chính kép cùng `Facility ID`) | Mã viết tắt của chỉ số chất lượng | 30 mã (`EDV`, `OP_18a`–`OP_18d`, `OP_22`, `OP_23`, `SEP_1`, `IMM_3`, ...); mỗi mã xuất hiện đúng 4.658 lần | 0%; không trùng cặp `(Facility ID, Measure ID)` | OP_18b |
| `Measure Name` | str | Mô tả đầy đủ bằng tiếng Anh của chỉ số (1–1 với `Measure ID`) | 30 giá trị | 0%; chỉ dùng tham chiếu, phân tích dùng `Measure ID` | Average (median) time patients spent in the emergency department before leaving from the visit... |
| `Score` | str (hỗn hợp) | Giá trị đo của chỉ số; đơn vị tuỳ chỉ số (phút với `OP_18*`, % với nhiều chỉ số khác) | `EDV`: `low`, `medium`, `high`, `very high`; chỉ số định lượng: số `>= 0` (0–6.870) | 80.338 dòng `"Not Available"` (58,18%) → `NaN`; tách `EDV` giữ nhãn chữ thường, phần còn lại ép `float64` thành `Score_so` | 103 |
| `Sample` | str | Số ca / số bệnh nhân dùng để tính chỉ số | Số nguyên `>= 0` (0–694.849) | 4.658 `NaN` (3,37% – toàn bộ dòng `EDV`) và 78.819 `"Not Available"` (57,08%) → `NaN`, ép `float64` | 83 |
| `Footnote` | str | Mã chú thích của CMS giải thích tình trạng dữ liệu (1: số ca quá ít; 2: dựa trên mẫu; 3: kỳ đo ngắn hơn quy định; 5: không có kết quả kỳ này; 7: không có ca đủ điều kiện; ...) | 17 giá trị, có thể ghép nhiều mã (`1, 3`, `1, 2, 3`) | 46.249 `NaN` (33,49%) = không có chú thích → giữ `NaN`, đọc dạng `str` | 3 |
| `Start Date` | str | Ngày bắt đầu kỳ đo lường | Định dạng `MM/DD/YYYY`; 2 giá trị: `01/01/2024`, `10/01/2024` | 0%; đang là chuỗi → `pd.to_datetime(format="%m/%d/%Y")` | 10/01/2024 |
| `End Date` | str | Ngày kết thúc kỳ đo lường | Định dạng `MM/DD/YYYY`; 3 giá trị: `12/31/2024`, `03/31/2025` (chỉ `IMM_3`), `09/30/2025` | 0%; đang là chuỗi → `datetime64`; các chỉ số có kỳ đo khác nhau nên không so sánh chéo theo thời gian | 09/30/2025 |

## 2. Bảng 2: `Hospital_General_Information.csv`
Bảng danh mục thông tin chung bệnh viện (5.419 dòng, 38 cột, dạng rộng – mỗi dòng 1 bệnh viện), khử trùng theo `Facility ID` trước khi ghép trái vào Bảng 1 (`validate="many_to_one"`). Các cột đánh dấu **(*)** được sử dụng trong phân tích; cột "Kiểu dữ liệu" là kiểu Pandas tự nhận diện khi đọc thô.

> **Quy ước viết tắt nhóm chỉ số dùng cho xếp hạng sao:** `MORT` = Tử vong (*Mortality*), `Safety` = An toàn chăm sóc, `READM` = Tái nhập viện (*Readmission*), `Pt Exp` = Trải nghiệm bệnh nhân (*Patient Experience*), `TE` = Chăm sóc kịp thời & hiệu quả (*Timely & Effective Care*).

### 2.1 Thông tin định danh & hành chính

| Tên cột | Kiểu dữ liệu | Ý nghĩa | Giá trị hợp lệ/Khoảng giá trị | Khuyết tật dữ liệu và cách xử lý | Ví dụ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Facility ID` (*) | str (khoá chính) | Mã định danh duy nhất của bệnh viện CMS; khoá ghép với Bảng 1 | Chuỗi 6 ký tự; 5.419/5.419 mã duy nhất | 0%; 854 mã có chữ số '0' ở đầu → bắt buộc đọc dạng `str`; 761 mã không có trong Bảng 1 (bệnh viện *Psychiatric*, *VA*, *Long-term*) | 010001 |
| `Facility Name` | str | Tên bệnh viện | Chuỗi ký tự; 5.288 giá trị (có tên trùng giữa các cơ sở khác nhau) | 0%; không dùng làm khoá vì trùng tên | SOUTHEAST HEALTH MEDICAL CENTER |
| `Address` | str | Địa chỉ bệnh viện | Chuỗi ký tự | 0% | 1108 ROSS CLARK CIRCLE |
| `City/Town` | str | Thành phố / thị trấn | Chuỗi ký tự in hoa; 3.046 giá trị | 0% | DOTHAN |
| `State` | str | Mã viết tắt 2 chữ cái của bang / vùng lãnh thổ Hoa Kỳ | Chuỗi 2 ký tự; 56 giá trị (50 bang + `DC`, `PR`, `GU`, `VI`, `AS`, `MP`) | 0%; chuẩn hoá viết hoa | AL |
| `ZIP Code` | int64 | Mã bưu chính | Chuỗi 5 chữ số | 0%; Pandas tự đọc thành `int64` làm mất số `0` đầu ở 352 bệnh viện → đọc dạng `str`, đệm `zfill(5)` | 36301 |
| `County/Parish` | str | Hạt / quận hành chính | Chuỗi ký tự in hoa; 1.557 giá trị | 0% | HOUSTON |
| `Telephone Number` | str | Số điện thoại liên hệ | Chuỗi 14 ký tự dạng `(XXX) XXX-XXXX` | 0%; không dùng trong phân tích | (334) 793-8701 |

### 2.2 Phân loại & xếp hạng bệnh viện

| Tên cột | Kiểu dữ liệu | Ý nghĩa | Giá trị hợp lệ/Khoảng giá trị | Khuyết tật dữ liệu và cách xử lý | Ví dụ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Hospital Type` (*) | str | Loại hình bệnh viện | 8 nhãn: `Acute Care Hospitals` (3.107), `Critical Access Hospitals` (1.382), `Psychiatric` (624), `Acute Care - Veterans Administration` (132), `Childrens` (94), `Rural Emergency Hospital` (43), `Acute Care - Department of Defense` (32), `Long-term` (5) | 0%; nhóm nhỏ (`Long-term`, `Department of Defense`) cỡ mẫu rất thấp → diễn giải thận trọng | Acute Care Hospitals |
| `Hospital Ownership` (*) | str | Hình thức sở hữu bệnh viện | 12 nhãn: `Voluntary non-profit - Private/Church/Other`, `Proprietary`, `Physician`, `Government - Hospital District or Authority/Local/State/Federal`, `Veterans Health Administration`, `Department of Defense`, `Tribal` | 0%; danh mục phân mảnh → gom về 4 nhóm (`Tư nhân`, `Phi lợi nhuận`, `Công lập`, `Khác`) theo `cau_hinh.yaml` | Government - Hospital District or Authority |
| `Emergency Services` (*) | str | Bệnh viện có cung cấp dịch vụ cấp cứu hay không | `Yes` (4.495), `No` (924) | 0%; dùng để giải thích các bệnh viện không có chỉ số `EDV`/`OP_18b` | Yes/No |
| `Meets criteria for birthing friendly designation` | str | Bệnh viện đạt tiêu chí "thân thiện với sản phụ" của CMS | Chỉ có giá trị `Y` (2.263) | 3.156 `NaN` (58,24%) mang nghĩa "không đạt" chứ không phải thiếu → nếu dùng thì quy đổi `NaN` → `N` | Y |
| `Hospital overall rating` (*) | str | Xếp hạng sao tổng thể của CMS (1 = kém nhất, 5 = tốt nhất) | Số nguyên `1`–`5` | 2.245 `"Not Available"` (41,43%) khiến cột bị đọc dạng chuỗi → quy đổi `NaN`, ép `float64`, ngoài `[1, 5]` → `NaN` | 4 |
| `Hospital overall rating footnote` | str | Mã chú thích lý do không có / hạn chế của xếp hạng sao (16: quá ít chỉ số để xếp hạng; 19: không tham gia chương trình báo cáo; 22: bệnh viện Bộ Quốc phòng không được xếp hạng; 23: dữ liệu claims có sai lệch; 29: dữ liệu kỳ đo không đầy đủ) | `16`, `19`, `5`, `29`, `22`, `23`, `11`, `16, 23` | 3.103 `NaN` (57,26%) = không có chú thích; có giá trị ghép `16, 23` nên phải đọc dạng `str` | 16 |

### 2.3 Số lượng chỉ số theo nhóm dùng cho xếp hạng sao (không dùng đến)

Mỗi nhóm chỉ số gồm các cột cùng cấu trúc: tổng số chỉ số của nhóm (`Group Measure Count`), số chỉ số bệnh viện có báo cáo (`Count of Facility ... Measures`), số chỉ số tốt hơn / không khác / kém hơn trung bình toàn quốc (`Better` / `No Different` / `Worse`) và mã chú thích của nhóm (`Group Footnote`). Các cột này không dùng trực tiếp trong câu hỏi phân tích.

| Tên cột | Kiểu dữ liệu | Ý nghĩa | Giá trị hợp lệ/Khoảng giá trị | Khuyết tật dữ liệu và cách xử lý | Ví dụ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `MORT Group Measure Count` | str | Tổng số chỉ số trong nhóm Tử vong | Hằng số `8` | 850 `"Not Available"` (15,69%) → `NaN`, ép `Int64` | 8 |
| `Count of Facility MORT Measures` | str | Số chỉ số Tử vong bệnh viện có báo cáo | Số nguyên `1`–`8` | 1.323 `"Not Available"` (24,41%) → `NaN`, ép `Int64` | 8 |
| `Count of MORT Measures Better` | str | Số chỉ số Tử vong tốt hơn trung bình toàn quốc | Số nguyên `0`–`8` | 1.323 `"Not Available"` (24,41%) → `NaN`, ép `Int64` | 0 |
| `Count of MORT Measures No Different` | str | Số chỉ số Tử vong không khác biệt so với trung bình toàn quốc | Số nguyên `0`–`8` | 1.323 `"Not Available"` (24,41%) → `NaN`, ép `Int64` | 8 |
| `Count of MORT Measures Worse` | str | Số chỉ số Tử vong kém hơn trung bình toàn quốc | Số nguyên `0`–`5` | 1.323 `"Not Available"` (24,41%) → `NaN`, ép `Int64` | 0 |
| `MORT Group Footnote` | float64 | Mã chú thích của nhóm Tử vong | `5`, `19`, `22`, `23`, `29` | 4.023 `NaN` (74,24%) = không có chú thích; mã bị đọc thành số thực (`19.0`) → đọc dạng `str` | 19 |
| `Safety Group Measure Count` | str | Tổng số chỉ số trong nhóm An toàn chăm sóc | Hằng số `8` | 850 `"Not Available"` (15,69%) → `NaN`, ép `Int64` | 8 |
| `Count of Facility Safety Measures` | str | Số chỉ số An toàn bệnh viện có báo cáo | Số nguyên `1`–`8` | 2.075 `"Not Available"` (38,29%) → `NaN`, ép `Int64` | 7 |
| `Count of Safety Measures Better` | str | Số chỉ số An toàn tốt hơn trung bình toàn quốc | Số nguyên `0`–`6` | 2.075 `"Not Available"` (38,29%) → `NaN`, ép `Int64` | 3 |
| `Count of Safety Measures No Different` | str | Số chỉ số An toàn không khác biệt so với trung bình toàn quốc | Số nguyên `0`–`8` | 2.075 `"Not Available"` (38,29%) → `NaN`, ép `Int64` | 4 |
| `Count of Safety Measures Worse` | str | Số chỉ số An toàn kém hơn trung bình toàn quốc | Số nguyên `0`–`3` | 2.075 `"Not Available"` (38,29%) → `NaN`, ép `Int64` | 0 |
| `Safety Group Footnote` | float64 | Mã chú thích của nhóm An toàn | `5`, `11`, `19`, `22`, `23`, `29` | 3.270 `NaN` (60,34%) = không có chú thích; đọc dạng `str` | 5 |
| `READM Group Measure Count` | str | Tổng số chỉ số trong nhóm Tái nhập viện | Hằng số `11` | 850 `"Not Available"` (15,69%) → `NaN`, ép `Int64` | 11 |
| `Count of Facility READM Measures` | str | Số chỉ số Tái nhập viện bệnh viện có báo cáo | Số nguyên `1`–`11` | 1.155 `"Not Available"` (21,31%) → `NaN`, ép `Int64` | 11 |
| `Count of READM Measures Better` | str | Số chỉ số Tái nhập viện tốt hơn trung bình toàn quốc | Số nguyên `0`–`8` | 1.155 `"Not Available"` (21,31%) → `NaN`, ép `Int64` | 1 |
| `Count of READM Measures No Different` | str | Số chỉ số Tái nhập viện không khác biệt so với trung bình toàn quốc | Số nguyên `0`–`11` | 1.155 `"Not Available"` (21,31%) → `NaN`, ép `Int64` | 9 |
| `Count of READM Measures Worse` | str | Số chỉ số Tái nhập viện kém hơn trung bình toàn quốc | Số nguyên `0`–`7` | 1.155 `"Not Available"` (21,31%) → `NaN`, ép `Int64` | 1 |
| `READM Group Footnote` | float64 | Mã chú thích của nhóm Tái nhập viện | `5`, `19`, `22`, `23`, `29` | 4.196 `NaN` (77,43%) = không có chú thích; đọc dạng `str` | 19 |
| `Pt Exp Group Measure Count` | str | Tổng số chỉ số trong nhóm Trải nghiệm bệnh nhân | Hằng số `15` | 850 `"Not Available"` (15,69%) → `NaN`, ép `Int64` | 15 |
| `Count of Facility Pt Exp Measures` | str | Số chỉ số Trải nghiệm bệnh nhân bệnh viện có báo cáo | `5`, `10`, `15` | 1.955 `"Not Available"` (36,08%) → `NaN`, ép `Int64` | 15 |
| `Pt Exp Group Footnote` | float64 | Mã chú thích của nhóm Trải nghiệm bệnh nhân | `5`, `19`, `22`, `29` | 3.403 `NaN` (62,80%) = không có chú thích; đọc dạng `str` | 5 |
| `TE Group Measure Count` | str | Tổng số chỉ số trong nhóm Chăm sóc kịp thời & hiệu quả | Hằng số `10` | 850 `"Not Available"` (15,69%) → `NaN`, ép `Int64` | 10 |
| `Count of Facility TE Measures` | str | Số chỉ số Chăm sóc kịp thời & hiệu quả bệnh viện có báo cáo | Số nguyên `1`–`10` | 919 `"Not Available"` (16,96%) → `NaN`, ép `Int64` | 10 |
| `TE Group Footnote` | float64 | Mã chú thích của nhóm Chăm sóc kịp thời & hiệu quả | `5`, `16`, `19`, `22`, `29` | 4.411 `NaN` (81,40%) = không có chú thích; đọc dạng `str` | 19 |

## 3. Các cột dẫn xuất sau làm sạch và phân tích

| Tên cột / tệp | Nguồn gốc | Kiểu & miền giá trị | Ý nghĩa |
| :--- | :--- | :--- | :--- |
| `Score_so` | Tạo trong `du_lieu_sach.csv` | `float64` (`>= 0` với `OP_18*`, hoặc `NaN`) | Giá trị số của `Score` cho các chỉ số định lượng (như `OP_18b`); `EDV` và giá trị lỗi -> `NaN` |
| `EDV` | Tạo trong `du_lieu_ed_benh_vien.csv` | `Categorical` có thứ tự (`low < medium < high < very high`) | Quy mô lưu lượng khoa cấp cứu theo năm |
| `OP_18b` | Tạo trong `du_lieu_ed_benh_vien.csv` | `float64` (phút) | Thời gian chờ trung vị tại khoa cấp cứu trước khi xuất viện |
| `nhom_so_huu` | Tạo trong `du_lieu_ed_benh_vien.csv` | Chuỗi (4 nhóm lớn theo `cau_hinh.yaml`) | Gom 11 nhãn `Hospital Ownership` thành `Tu nhan`, `Phi loi nhuan`, `Cong lap`, `Khac` |
| `p90`, `ty_le_vuot_nguong` | Tạo trong `ket_qua/bang/*.csv` | `float64` (phút, %) | Phân vị thứ 90 và tỷ lệ % bệnh viện có `OP_18b >= 180` phút |

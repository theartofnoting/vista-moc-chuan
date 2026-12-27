# Mốc chuẩn The Vista An Phú

Repo này giữ dấu kiểm của ba tệp gốc và nhật ký thay đổi. Agent vẫn làm việc với nguồn chính trên Drive. Không dùng repo này làm nguồn nội dung thứ hai.

| Tệp gốc trên Drive | Repo lưu |
|---|---|
| `locked_decisions.md` (sổ quyết định) | dấu kiểm của từng quyết định |
| `audit_issues_master.csv` (bảng 133 mã) | dấu kiểm của từng mã |
| `canonical_manifest.json` (danh sách tệp gốc) | nguyên văn và dấu kiểm |

Không đưa vào repo: nguyên văn hai tệp đầu, chứng cứ, tên cư dân, số tài khoản, mã số thuế.

## Trước khi dựng đơn

Tải ba tệp trên từ Drive vào một thư mục, rồi chạy:

    python3 tools/kiem_moc.py kiem THU_MUC

- `KHỚP`: được dựng tiếp.
- `DỪNG`: không dựng. Kết quả nêu đúng quyết định hoặc mã đã khác.

## Khi mốc cần đổi

1. Tạo nhánh. Không ghi thẳng vào `main`.
2. Chạy `kiem_moc.py ghi THU_MUC --luc GIO` và thêm một mục vào `THAY_DOI.md`.
3. Mở pull request theo mẫu: quyết định nào đổi, trước, sau, vì sao, dẫn về quyết định nào của Jane.
4. ChatGPT và Gemini kiểm riêng, mỗi bên một phiên mới. Thiếu một bên hoặc hai bên khác nhau thì giữ HOLD.
5. Jane đồng ý bằng lời thường. Jane không duyệt dấu kiểm hay mã.
6. Hợp nhất qua pull request.

Dot chỉ điều phối, không kiểm và không nghiệm thu.

## Giới hạn

- Dấu kiểm cho biết nguồn có đổi hay không. Nó không biết nội dung đúng hay sai, và không tự chặn context drift.
- Muốn xem lại câu chữ cũ thì mở lịch sử phiên bản trên Drive.
- Kiểm tra `kiem-moc` báo đỏ khi có người ghi thẳng vào `main`, nhưng chỉ báo sau khi đã ghi.

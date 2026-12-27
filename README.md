# Mốc chuẩn The Vista An Phú

Repo này giữ dấu kiểm để biết ba tệp gốc trên Drive có đổi hay không. Nội dung nằm trên Drive. Không dùng repo này làm nguồn nội dung thứ hai.

**Repo công khai.** Chỉ đưa vào đây dấu kiểm và công cụ so. Không đưa nội dung quyết định, tên quyết định, danh sách tệp, chứng cứ, tên người, số tài khoản hay mã số thuế.

## Trước khi dựng đơn

Tải ba tệp `locked_decisions.md`, `audit_issues_master.csv`, `canonical_manifest.json` từ Drive vào một thư mục, rồi chạy bằng bản trên `main`:

    python3 tools/kiem_moc.py kiem THU_MUC

- `KHỚP`: ba tệp đúng với mốc.
- `DỪNG`: không dựng. Kết quả nêu quyết định hoặc mã đã khác.

## Khi mốc cần đổi

1. Viết phiếu thay đổi bằng lời thường trên Drive: quyết định nào đổi, trước, sau, vì sao, theo quyết định nào của chủ hồ sơ.
2. Tạo nhánh. Chạy `kiem_moc.py ghi THU_MUC --luc GIO`, thêm một dòng vào `THAY_DOI.md`.
3. Mở pull request theo mẫu. Không ghi thẳng vào `main`.
4. ChatGPT và Gemini kiểm riêng, mỗi bên một phiên mới. Thiếu một bên hoặc hai bên khác nhau thì chưa hợp nhất.
5. Chủ hồ sơ đồng ý bằng lời thường. Chủ hồ sơ không duyệt dấu kiểm hay mã.
6. Hợp nhất bằng **Squash and merge**.

Dot chỉ điều phối, không kiểm và không nghiệm thu.

## Giới hạn

- Dấu kiểm cho biết nguồn có đổi hay không. Nó không biết nội dung đúng hay sai, và không chặn context drift.
- Quyết định bị xóa khỏi sổ chỉ hiện bằng dấu. Mở lịch sử phiên bản trên Drive để xem tên.
- `kiem-moc` báo đỏ khi có người ghi thẳng vào `main`, nhưng chỉ báo sau khi đã ghi.

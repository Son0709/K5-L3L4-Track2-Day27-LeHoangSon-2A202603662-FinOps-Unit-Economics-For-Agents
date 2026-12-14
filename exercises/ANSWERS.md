# Bài làm Ngày 27 · FinOps

Họ tên: Lê Hoàng Sơn
Mã sinh viên: 2A202603662

> Trả lời ngắn gọn, dẫn số liệu bạn chạy được. Câu hỏi đầy đủ nằm trong README của từng bài.

## Bài 1 · Unit economics

1. Per call: A (Sonnet) $0.0100, B (Haiku) $0.0005, nên B rẻ hơn 20 lần. Per resolved ticket: A $0.1652, B $0.6486, nên B đắt hơn khoảng 3.9 lần. Term chiếm phần lớn cost của B là human escalation: 30 ticket không giải quyết được × $1.50 = $45 trên tổng $45.4 (khoảng 99%). Tiền model chỉ khoảng $0.40.
2. Gọi h là chi phí escalation mỗi ticket. A = (3.2 + 8h)/92 và B = (0.4 + 30h)/70. Cho A = B thì h ≈ $0.085. Nếu h thấp hơn mức này, Haiku rẻ hơn per resolved ticket. Với h = $1.50 (và mọi h cao hơn $0.085), Sonnet thắng vì resolution rate 92% so với 70% làm số ticket phải escalate ít hơn nhiều.
3. "Requests served" và "per token" chỉ đo đầu vào, không đo kết quả. Model rẻ hơn có thể phục vụ nhiều request hơn với giá mỗi token thấp, nhưng giải quyết được ít ticket hơn, retry nhiều hơn (4 call so với 3) và đẩy nhiều ticket sang người. Chi phí thật nằm ở phần escalation, và nó không hiện trong số liệu per token. Chỉ số đúng là cost per resolved ticket.

## Bài 2 · Visibility & attribution

1. Report trả lời: acme tốn nhất với $0.1320 (40.8% spend prod $0.3237), tiếp theo là lawfirm $0.1160 (35.8%), startup_x $0.0487 (15.1%). Nhưng nhóm `(untagged)` là $0.0270 (8.3%), và chênh lệch acme so với lawfirm chỉ là $0.016. Nếu req-012 (không có tenant) thực ra thuộc lawfirm thì lawfirm thành $0.143 và vượt acme. Vậy kết luận "acme tốn nhất" chưa chắc đúng, và spend không gắn tag làm thứ hạng thiếu tin cậy.
2. Gateway không tin tag do client tự gửi mà tự gán tenant và user_id từ virtual key/API key đã xác thực, vì key đã gắn với team nên không cần client khai. Với tag còn thiếu (feature), gateway chặn (HTTP 400) và trả lỗi nói rõ tag nào thiếu, như `LLMGateway` trong code mẫu. Request hợp lệ không bị chặn nhầm vì tenant, user_id luôn lấy được từ key. Thêm chuẩn hoá `key:value` để loại tag hỏng như `broken-tag` ở req-012.
3. Bắt đầu bằng showback. Hiện 5.8% spend prod còn thiếu tag bắt buộc, nên chargeback ngay sẽ tính tiền sai và gây tranh chấp hoá đơn. Showback cho các tenant và đội thấy cost của mình trước, trong khi vẫn sửa tag. Rủi ro của showback là không ai bị tính tiền thật nên không có động lực tối ưu, báo cáo dễ bị bỏ qua. Cần đặt ngày chuyển sang chargeback sau khi `untagged_share` về gần 0.

## Bài 3 · Routing & cascade theo Pareto

1. 
2. 
3. 
4. 

## Bài 4 · Prompt caching

1. 
2. 
3. 
4. (tuỳ chọn)

## Bài 5 · Semantic-cache trap

1. 
2. 
3. 
4. (tuỳ chọn)

## Bài 6 · Log sampling

1. 
2. 
3. 
4. 

## Bài 7 · Cut-validation gate

1. 
2. 
3. 
4. 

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

1. Chọn ngưỡng 0.6: escalate 17.4%, resolution 90.5% (vừa qua gate 90%), $0.00199/resolved. Baseline gọi thẳng Sonnet là $0.00819/resolved (resolution 98.3%), nên tiết kiệm khoảng 75.6% cost per resolved ticket. Ngưỡng 0.5 chỉ đạt 87.4% nên FAIL. Ngưỡng 0.0–0.3 cho kết quả giống nhau vì confidence thấp nhất trong tập là 0.30, nên không ticket nào bị escalate.
2. Với human_cost_usd=1.5, ngưỡng tối ưu đổi từ 0.6 sang 1.0 (escalate 100% ticket). Mỗi ticket không giải quyết được giờ tốn $1.50, lớn hơn rất nhiều tiền model (vài phần nghìn đô), nên cost per resolved bị chi phối bởi số ticket thất bại. Tăng ngưỡng làm giảm số ticket sai nên rẻ hơn, và ở ngưỡng 0.6 cost per resolved là $0.159 so với $0.0345 ở ngưỡng 1.0. Đáng chú ý: ngưỡng 1.0 ($0.03454) vẫn đắt hơn Sonnet-only ($0.03413), nên với giả định này cascade không còn đáng dùng.
3. Cascade đắt hơn gọi thẳng Sonnet ở ngưỡng 1.0 (chưa tính chi phí người): total $8.449 so với $8.047 của Sonnet-only. Confidence tối đa trong tập là 0.99 nên ngưỡng 1.0 escalate 100% ticket. Ticket nào cũng trả cả hai lần call, Haiku (bị bỏ đi) rồi Sonnet, nên tổng cost bằng Sonnet-only cộng thêm tiền Haiku. Ở ngưỡng cao như vậy Haiku chỉ làm tăng chi phí mà không cải thiện kết quả. Khi human_cost=1.5 thì mọi ngưỡng đều đắt hơn Sonnet-only ở cost per resolved.
4. Cần kiểm thêm: (a) tập eval giả lập, phải thử trên ticket thật có phân bố độ khó và độ dài thật; (b) confidence của Haiku có calibrated không, vì ngưỡng 0.6 chỉ đúng nếu confidence phản ánh đúng khả năng trả lời đúng; (c) resolution rate theo từng nhóm ticket/khách hàng, không chỉ trung bình, và khoảng tin cậy vì 90.5% sát gate 90%; (d) latency, vì ticket escalate phải đợi hai lần call; (e) chi phí người thực tế; (f) drift khi model, giá hoặc dữ liệu đổi; sau đó chạy shadow/canary và theo dõi resolution rate sau khi ship.

## Bài 4 · Prompt caching

1. Với Sonnet, hit rate hoà vốn là 20.8% (TTL 5 phút, write ×1.25) và 51.3% (TTL 1 giờ, write ×2). Tính từ h = (write − 1)/(write − read) với read = 0.05. TTL 1 giờ đáng trả thêm khi traffic thưa hoặc theo đợt, khoảng cách giữa hai request dùng chung prefix thường dài hơn 5 phút. Khi đó cache 5 phút hết hạn trước lần dùng kế tiếp nên hit rate tụt dưới mức hoà vốn, còn cache 1 giờ giữ được hit rate trên 51.3%. Nếu traffic dày và đều (prefix được dùng lại trong vòng 5 phút) thì TTL 5 phút là đủ và rẻ hơn.
2. Cache khoá theo toàn bộ prefix tính từ đầu prompt. Khi order ID đứng đầu, prefix thay đổi theo từng đơn nên 8,000 token ổn định đứng sau không còn khớp, chỉ hit khi trùng order ID. Mô phỏng trên 10 request: layout ổn định trước 9 hit/1 miss, layout order ID lên đầu chỉ 2 hit/8 miss. Mỗi lần miss vẫn ghi cache với hệ số ×1.25 trên phần prefix, nên cost còn cao hơn không cache: $0.0254 so với $0.0214 mỗi request (đắt hơn khoảng 19%) khi hit rate bằng 0.
3. Sau khi cache (hit 80%), output $0.005 trên tổng $0.01004, tức khoảng 50% cost của request. Đòn bẩy tiếp theo là giảm output: giới hạn độ dài câu trả lời (`max_tokens`, prompt yêu cầu ngắn gọn), route tác vụ dễ sang model rẻ hơn bằng cascade như bài 3, hoặc dùng Batch API (giảm 50%) cho request không cần real-time.
4. (không làm)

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

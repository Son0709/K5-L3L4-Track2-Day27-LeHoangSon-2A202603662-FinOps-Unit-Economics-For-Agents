# Bài làm Ngày 27 · FinOps

Họ tên: Lê Hoàng Sơn
Mã sinh viên: 2A202603662

> Trả lời ngắn gọn, dẫn số liệu bạn chạy được. Câu hỏi đầy đủ nằm trong README của từng bài.

## Bài 1 · Unit economics

1. Per call: A (Sonnet) $0.0100, B (Haiku) $0.0005, nên B rẻ hơn 20 lần. Per resolved ticket: A $0.1652, B $0.6486, nên B đắt hơn khoảng 3.9 lần. Term chiếm phần lớn cost của B là human escalation: 30 ticket không giải quyết được × $1.50 = $45 trên tổng $45.4 (khoảng 99%). Tiền model chỉ khoảng $0.40.
2. Gọi h là chi phí escalation mỗi ticket. A = (3.2 + 8h)/92 và B = (0.4 + 30h)/70. Cho A = B thì h ≈ $0.085. Nếu h thấp hơn mức này, Haiku rẻ hơn per resolved ticket. Với h = $1.50 (và mọi h cao hơn $0.085), Sonnet thắng vì resolution rate 92% so với 70% làm số ticket phải escalate ít hơn nhiều.
3. "Requests served" và "per token" chỉ đo đầu vào, không đo kết quả. Model rẻ hơn có thể phục vụ nhiều request hơn với giá mỗi token thấp, nhưng giải quyết được ít ticket hơn, retry nhiều hơn (4 call so với 3) và đẩy nhiều ticket sang người. Chi phí thật nằm ở phần escalation, và nó không hiện trong số liệu per token. Chỉ số đúng là cost per resolved ticket.

## Bài 2 · Visibility & attribution

1. 
2. 
3. 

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

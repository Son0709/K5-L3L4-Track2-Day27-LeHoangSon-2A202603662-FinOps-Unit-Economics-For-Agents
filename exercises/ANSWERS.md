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

1. Ở ngưỡng 0.85 có 8 hit, trong đó 7 là false hit, nên false-hit rate là 87.5% (7/8). Hậu quả với khách hàng: họ nhận câu trả lời của đơn khác. Ví dụ hỏi đơn #48291 nhưng được trả lời trạng thái của đơn #48213, hoặc được báo mã SALE20 dùng được theo câu trả lời của SALE50, hoặc bị lộ thông tin đơn hàng của người khác. Cache trả lời nhanh và $0 nên lỗi này không bị phát hiện.
2. Ở 0.95 không còn hit nào (0 hit, false-hit rate 0% chỉ vì cache không dùng được nữa), cache mất hết lợi ích. Hai nhóm điểm chồng lên nhau: near-miss cao nhất 0.930 (SALE50/SALE20), trong khi paraphrase cao nhất chỉ 0.924 và nhiều cặp paraphrase chỉ 0.5–0.83. Ở 0.90 vẫn 6 trong 7 hit là false hit. Không ngưỡng nào tách được hai nhóm, vì similarity đo độ giống bề mặt chứ không đo đáp án có còn đúng.
3. Entity guard đưa false hit về 0 ở mọi ngưỡng đã thử, nhưng chỉ bắt được khác biệt dạng chữ số. Nó sẽ bỏ sót: phủ định ("có" và "không", "được" và "không được"), ngày tháng viết bằng chữ ("mùng ba" và "mùng năm"), số viết bằng chữ, tên sản phẩm/size/màu/thành phố không chứa chữ số ("size M" và "size L"). Nó còn có thể chặn nhầm khi cùng một giá trị viết khác dạng ("48.213" và "48213"). Guard cũng làm hit rate thấp: ở 0.85 chỉ còn 1 hit đúng trong 16 cặp, vì paraphrase của embedding này chỉ đạt 0.5–0.92.
4. Đã đo với `gemini-embedding-001` trên 16 cặp. Paraphrase tăng điểm nhiều hơn near-miss: paraphrase 0.930–0.996 (trước đó 0.51–0.92), near-miss 0.860–0.950 (trước đó 0.83–0.93). Vì vậy bẫy nhẹ đi về tỉ lệ nhưng không biến mất:

   | Ngưỡng | Hits | False hits | False-hit rate | Với entity guard |
   |---|---:|---:|---:|---|
   | 0.80 | 16 | 8 | 50.0% | 8 hit, 0 false |
   | 0.85 | 16 | 8 | 50.0% | 8 hit, 0 false |
   | 0.90 | 13 | 5 | 38.5% | 8 hit, 0 false |
   | 0.95 | 5 | 0 | 0.0% | 5 hit, 0 false |

   Ở ngưỡng 0.85 của `semantic_cache.py`, false-hit rate giảm từ 87.5% xuống 50%, nhưng cả 8 near-miss vẫn bị hit, tức số false hit tuyệt đối không giảm (7 lên 8). Dự đoán trước đó của tôi (bẫy nặng thêm) chỉ đúng một nửa: điểm near-miss có tăng, nhưng paraphrase tăng nhiều hơn. Ngưỡng 0.95 cho 0 false hit, nhưng chỉ hơn một chút: near-miss cao nhất là 0.950 (đơn #55501/#55510) còn paraphrase thấp nhất là 0.930. Hai nhóm vẫn chồng nhau trong khoảng 0.930–0.950, và ngưỡng này làm mất 3/8 paraphrase hợp lệ. Với tập 16 cặp nhỏ, đó là may mắn của tập dữ liệu hơn là một ngưỡng an toàn. Entity guard cho 0 false hit ở mọi ngưỡng và giữ cả 8 paraphrase ở ngưỡng ≤0.90, nên đây vẫn là lớp bảo vệ nên dùng, không thay bằng việc chỉnh ngưỡng.

## Bài 6 · Log sampling

1. Đo được: 50,000 log giảm còn 8,538 (giảm 5.9x), giữ đủ 98/98 log ERROR. Thấp hơn "10–100x" vì phần tail sampling giữ 100%: 567 trace (11.3% tổng) thuộc nhóm có WARN/ERROR, chậm hơn 10s hoặc cost > $1, chiếm 5,670 log, tức 66% số log được giữ. Riêng trace bình thường thì giảm 44,330 xuống 2,868 log (khoảng 15.5x). Vì nhóm phải giữ chiếm 11.3% trace, mức giảm tối đa chỉ cỡ 1/0.113 ≈ 8.8x, dù trace bình thường có bỏ hết. Tập giả lập có tỉ lệ bất thường cao hơn hệ thống thật, nơi lỗi thường hiếm hơn nhiều và mức giảm có thể cao hơn. Với 1M log/ngày, 4 KB/log, cost giảm từ $2.10 xuống $0.36 mỗi ngày.
2. `bucket(trace_id)` là số cố định theo trace, nên cả trace được giữ hoặc bỏ cùng nhau: trace giữ lại có đủ các bước của agent loop, đọc và debug được từ đầu đến cuối. Nếu tung đồng xu riêng cho từng log thì trace bị thủng lỗ chỗ (mất bước giữa, mất tool call), không thể dựng lại luồng chạy, và khoảng 10% log INFO sẽ rải rác ở mọi trace thay vì thành các trace hoàn chỉnh. Ngoài ra dùng chung bucket làm hai mức nằm lồng nhau: trace nằm trong 1% giữ DEBUG thì chắc chắn cũng nằm trong 10% giữ INFO.
3. Head sampling quyết định giữ hay bỏ ngay khi trace bắt đầu, lúc chưa biết trace sẽ chậm bao lâu hay tốn bao nhiêu. Với tập này có 198 trace chậm hơn 10s hoặc cost > $1 mà không có WARN/ERROR (không bị luật lỗi bắt). Head sampling 10% sẽ giữ khoảng 20 trong số đó và bỏ khoảng 178 (90%). Nó cũng bỏ khoảng 90% trace có lỗi. Đây là đúng những trace đắt và đáng điều tra nhất, nên cần tail sampling: đợi trace kết thúc, biết latency, cost, lỗi rồi mới quyết định.
4. Không nâng tỉ lệ INFO/DEBUG toàn cục. Thay vào đó: (a) giữ một lượng nhỏ trace bình thường nguyên vẹn với mọi mức log (ví dụ 2% trace), vì pattern cần xem theo cả trace chứ không theo từng log. Trên tập này 2% trace bình thường cho khoảng 890 log, ít hơn 2,868 log hiện tại cho phần bình thường; (b) bật debug có thời hạn theo từng tenant, feature hoặc trace_id khi cần điều tra, tự tắt sau vài giờ; (c) đặt hạn mức số event mỗi giờ cho từng route để không vượt ngân sách. Cost log chủ yếu đến từ index theo event ($1.70/1M event so với $0.40 ingest cho 4 KB/log), nên ngân sách nên tính theo số event.

## Bài 7 · Cut-validation gate

1. Rẻ nhất là chuyển hết sang Haiku 5.5: $0.00049/resolved, giảm 94% so với baseline $0.00819. Nó bị loại vì eval score chỉ 0.818, vi phạm hai luật: dưới mức tối thiểu 0.90 (`eval_below_min`) và giảm 0.102 so với baseline, vượt mức cho phép 0.02 (`eval_regression`). Latency và TTFT của nó đều tốt (p95 1900 ms và 300 ms), nhưng cost thấp là do trả lời sai nhiều hơn, nên không thể ship.
2. Scale-to-zero giảm 17% cost (p95 latency 9400 ms, p95 TTFT 8900 ms) vì 2/20 request (10%) dính cold start khoảng 9 giây. Cách giữ phần lớn khoản tiết kiệm: chỉ scale-to-zero trong khung giờ thực sự vắng (ví dụ 0–5 giờ sáng) và giữ tối thiểu 1 replica ấm hoặc scheduled pre-warm trước khi traffic quay lại vào buổi sáng. Có thể thêm fallback: lúc replica đang cold thì route request đầu sang API hosted, replica chạy xong mới nhận traffic. Khi đó tiền tiết kiệm đến từ giờ rất vắng, còn SLO TTFT 800 ms vẫn được giữ.
3. Ứng viên order ID lên đầu giữ eval 0.92 và latency như baseline, nhưng cost per resolved là $0.0091, tăng 11% so với $0.00819. Layout này làm cache miss gần như mọi request nhưng vẫn trả write premium (bài 4), nên cái "tối ưu" thực ra làm đắt hơn. Nếu gate chỉ kiểm chất lượng và latency thì thay đổi này đã lọt qua, vì mọi chỉ số đều ổn. Kiểm `no_savings` đảm bảo một lần "cắt cost" thật sự cắt được cost. Luật dùng `>=` nên cost bằng baseline cũng fail, vì thay đổi không có lợi thì chỉ thêm rủi ro.
4. Gắn vào CI cho mọi PR đổi cấu hình router, model ID, ngưỡng cascade hoặc prompt template (vì thứ tự prefix ảnh hưởng cache), và chạy một lần nữa trước khi deploy, với dữ liệu eval cập nhật từ trace thật. Exit code 1 chặn merge. Quyền override cần hạn chế: chỉ chủ sở hữu SLO của dịch vụ (service owner hoặc on-call lead) cùng FinOps mới được override, không để người đề xuất cắt cost tự duyệt. Mỗi lần override phải ghi lý do, thời hạn hết hiệu lực và theo dõi sau khi ship.

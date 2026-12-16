# Học gì từ Lauren Tan để thiết kế SLP trên Paseo?

**Tôi sẽ đầu tư trước vào khả năng phát hiện mình hiểu sai, không phải vào khả năng giao thêm việc.** Với SLP, điều đó có nghĩa là để Lead nêu một tình huống phân biệt đúng/sai trước khi sửa, cho agent tự nhìn thấy sản phẩm, và để Supervisor nhận ra khi nào phải dừng cả một hướng làm. Sau đó mới tăng số người chạy song song.

Đây là kết luận của người nghiên cứu, không phải phát biểu của Lauren Tan về Mingwei hay Paseo. Bài này bổ sung [thiết kế SLP](../slp-pstack-paseo.md) và [bản đồ pstack](pstack-slp.md), không thay đổi hợp đồng, quyền, cấu hình, prompt hay quyết định kiến trúc. Đối chiếu Mingwei `035af6d` và Cursor pstack `0a7e681` (0.15.51). Mốc khảo sát: 14/12/2026 UTC.

## 1. Cách đọc nguồn và mức tin cậy

- [README của pstack](https://github.com/cursor/plugins/blob/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/README.md#L1-L13) trỏ tới [@poteto](https://x.com/poteto); [blog cá nhân](https://www.no.lol/) và các cuộc phỏng vấn dùng tên Lauren Tan. Không ghép người trùng tên.
- Dùng [chỉ mục cộng đồng poteto.fyi](https://poteto.fyi/en/sources/) để tìm nguồn. Trong 48 ID X ở chỉ mục, thu được nội dung 37 mục qua FxTwitter, một dịch vụ đọc lại bài công khai. Đã đối chiếu ID và tài khoản tác giả trong dữ liệu trả về; bài dài dùng phần nội dung, không chỉ đoạn giới thiệu. Các liên kết X dưới đây trỏ về bản gốc; **không** tuyên bố đã đọc đủ tài khoản, mọi phản hồi, hình/video đính kèm hay xác minh trực tiếp cả 48 trên giao diện X. Ngày của mục lấy qua FxTwitter tính theo UTC.
- Riêng hướng dẫn phần 1 dùng thêm [bản lưu văn bản](https://teapawt.org/poteto/article/2094457600259842065); bài về 16 Projects và mục tiêu rất tham vọng dùng bản chép thứ cấp, ghi rõ tại chỗ. Không coi lời bình của người tổng hợp là lời của Lauren. [Thiết kế v4.3, §12.6](../system-design.md) nhắc một bài ngày 08/12; chưa nối chắc được tới một ID gốc nên không dùng nó để xác nhận câu trích hay ngày đăng.
- Blog và bản chép phỏng vấn là nguồn về cách tác giả suy nghĩ. Với YouTube, đọc bản chép lời và mục lục chương, không xem toàn bộ hình ảnh; mốc thời gian dùng để tìm đoạn, không mặc định mọi câu của khách và người dẫn đều là của Lauren. Bài React có nhiều tác giả. Commit cho biết **bộ công cụ thực sự đổi thế nào**, không tự chứng minh lý do tâm lý hay tác động năng suất.
- Tách ba mức: **nguồn nói** (dẫn liên kết), **quan sát được** (repo, commit, phép đếm), **đề xuất SLP** (giả thuyết cần thử). Không dùng số PR, token hay tỷ lệ revert mà diễn giả tự báo làm cam kết cho đội khác.

## 2. Đọc Lauren trước thời agent

### 2018: người quyết định nên nói sau

Trong [An Engineer’s Guide to Communication, 26/02/2018](https://www.no.lol/2018-02-26-an-engineers-guide-to-communication/), Lauren mô tả cách lắng nghe, hiểu, rồi mới nói. Ở ví dụ Netflix, một người đủ thông tin chịu trách nhiệm quyết định; không cần biến mọi bất đồng thành biểu quyết. Bài cũng tách một quan sát như “PR không có test” khỏi phán xét về người viết. Có thể họ chưa biết cách dựng môi trường.

Tám năm sau, [The Complete Guide to pstack Pt. 2, 09/09/2026](https://x.com/poteto/status/2097732320606507506), mục *In your own words*, có một kỹ thuật tương tự: đưa báo cáo thô, yêu cầu agent tự diễn đạt vấn đề trước khi nói giả thuyết của mình. Mục đích là nén thông tin nhiễu, phát hiện hiểu sai sớm và tránh dẫn dắt. Đây là sự tương đồng tôi nhận thấy, không phải khẳng định tác giả nối hai bài với nhau.

**Áp dụng:** nếu Supervisor hỏi cả ba agent “cache nào làm mất giỏ?”, ba câu trả lời đồng ý về cache không phải ba bằng chứng độc lập. Đưa cùng triệu chứng, mốc và ràng buộc; hỏi nơi đầu tiên dữ liệu sai. Sau khi mỗi bên đưa ra quan sát riêng, Lead mới đối chiếu giả thuyết. Không che đi quyết định đã chốt hoặc dữ kiện làm thay đổi an toàn. Chỉ tách phỏng đoán khỏi sự thật.

### 2018–2020: trước khi hứa kết quả, hứa cách tìm câu trả lời

[Commit to Commit, 28/02/2018](https://www.no.lol/2018-02-28-commit-to-commit/) nói về lời hứa với người khác, không phải Git. Khi chưa biết đủ, thay vì đồng ý sửa ngay, hẹn một thời điểm cụ thể để quay lại với quyết định. [Should I Become a Tech Lead?, 09/03/2019](https://www.no.lol/2019-03-09-should-i-become-a-tech-lead/) phân biệt quyết định khó đảo ngược với quyết định có thể thử rồi đổi. Trong [Software Sessions, 2020, 15:36 và đoạn trước 46:10](https://www.softwaresessions.com/episodes/senior-engineers-and-baby-managers/), cô kể một câu hỏi có thể tiết kiệm nhiều ngày xây sai thứ, và quản lý là công việc thiết kế điều kiện để người khác làm tốt chứ không phải phiên bản cao hơn của người viết code.

**Áp dụng:** với lỗi lúc có lúc không, mốc đầu tiên nên là “sau lần tái hiện trên bản gốc, tôi sẽ báo có đủ dữ kiện để sửa hay còn thiếu điều kiện nào”. Trong một lượt chat không có lịch đánh thức, không hứa tự quay lại vào một giờ cụ thể. Trên Paseo chỉ dùng nhịp đã được thiết lập. Về quyền, có thể đảo ngược không có nghĩa là đã được phép làm.

### 2025: đưa kiến thức chuyên gia vào công cụ và triển khai từng phần

[React Compiler v1.0, 07/10/2025](https://react.dev/blog/2025/10/07/react-compiler-1) do Lauren Tan, Joe Savona và Mofei Zhang cùng viết. Hai lựa chọn đáng học là dùng chẩn đoán của compiler để phát hiện vấn đề qua lint, và cho phép áp dụng dần với kiểm tương thích thay vì bắt mọi ứng dụng bật toàn bộ cùng lúc. Đây là ví dụ kỹ thuật của nhóm React, không phải bằng chứng riêng về hiệu quả pstack.

**Áp dụng:** với một kiểm tra chưa biết tỷ lệ chặn nhầm, trước tiên ghi xem nó sẽ chặn trường hợp nào và để người duyệt đối chiếu. Chỉ nâng thành điều kiện bắt buộc sau khi thử cả ca sai và ca đúng. Điều này chỉ áp dụng cho kiểm mới, không tạm tắt phanh đang có.

## 3. Quan điểm về agent đã thay đổi thế nào?

| Giai đoạn và nguồn | Điều nguồn thực sự nói | Hệ quả cho SLP |
|---|---|---|
| [22/01 · deepcoding](https://x.com/poteto/status/2014257661035094246) | Mô tả sơ kết quả rồi liên tục chỉnh có ích cho khám phá. Với code thật, đưa dữ kiện quan trọng vào trước khi sửa | Không dùng một nghi thức cho prototype và bản chuẩn bị tích hợp |
| [25/05 · How I Use Cursor](https://x.com/poteto/status/2058975157503570132) | Hào hứng với phản biện nhiều model; xem agent như nhân sự mới phải liên tục được cung cấp lại bối cảnh. Benny khi đó còn đang phát triển | Lưu bối cảnh bền ở goal/brief. Không mặc định lời khuyên tháng 5 vẫn là ưu tiên cuối năm |
| [12/06 · Start with nothing](https://x.com/poteto/status/2065261102888575028) | Khuyên quan sát lỗi thật trước khi tải thêm skill hoặc viết luật; ưu tiên thiết kế khiến lỗi không thể xảy ra | Bắt đầu tối giản khi **chọn phần bổ sung**. Không xóa hợp đồng Mingwei để bắt chước một câu tweet |
| [24/06 · Loops You Can Trust](https://x.com/poteto/status/2069824386283319343) | Mượn ví dụ bữa sáng của Andy Grove: bước giới hạn quyết định năng suất. Mỗi khâu có thể dừng việc; đến khi tự kiểm được thì người vận hành mới rảnh | Không đồng nhất “còn máy trống” với “còn khả năng xác nhận đầu ra” |
| [30/07 · verification skill](https://x.com/poteto/status/2082874054483255805) và [hướng dẫn phần 1](https://x.com/poteto/status/2094457600259842065) | Cách chạy, quan sát và gỡ lỗi ứng dụng là hạ tầng dùng chung. Bản đồ tính năng giúp tìm điểm vào nhưng nhanh lỗi thời | Xây công cụ chạy lại được trong repo sản phẩm, không chỉ một bài hướng dẫn dài |
| [13/08 · cloud agents](https://x.com/poteto/status/2087977008253071816) | Đề cao mỗi agent có máy riêng để chạy và quan sát UI | Đọc theo năng lực cần, không theo khẩu hiệu về worktree. Trên Paseo phải kiểm cả cổng, hồ sơ, dữ liệu, build và máy chủ đích |
| [20/08 · gardener](https://x.com/poteto/status/2090546476464451907) và [04/10 · correct](https://x.com/poteto/status/2106542593656111276) | Để ý mẫu xấu lan qua nhiều thay đổi, cải thiện môi trường tạo ra chúng | Kiểm tra một nhóm thay đổi qua thời gian, không chỉ từng diff độc lập |
| [09/09 · hướng dẫn phần 2](https://x.com/poteto/status/2097732320606507506) | Không chấp nhận ngay thiết kế đầu tiên, cũng không kéo dài tranh luận thiếu thực nghiệm. Viết hướng dẫn sử dụng trước cho API dùng chung, thử các lựa chọn có thể bỏ | Thay phần kế hoạch liệt kê file bằng ví dụ sử dụng, phép thử mà hai phương án dự đoán khác nhau và điều kiện bỏ phương án |
| [08/10 · Volume does matter](https://x.com/poteto/status/2108290818746528017) | Đặt vấn đề năng suất trong bối cảnh đội lớn, không phủ nhận tác động. Nếu có nhiều khả năng hơn mà đầu ra không tăng, hãy hỏi vì sao | Dùng số lượng để chẩn đoán chỗ nghẽn, không dùng số PR làm chỉ tiêu cá nhân |
| [12/10 · Verification](https://x.com/poteto/status/2109436202554372476) | Bằng chứng cần chỉ ra kết quả đúng, khớp ý định và dễ duyệt hơn việc đọc cả PR. Có thể đúng hành vi nhưng chất lượng code vẫn kém | Tách kiểm đúng hành vi, kiểm đúng mục tiêu và kiểm thiết kế. Một video không làm cả ba |
| [13/10 · Writing is thinking](https://x.com/poteto/status/2109885001584292091) và [02/12 · Vocabulary](https://x.com/poteto/status/2128224903812006072) | Cô coi việc tự viết và vốn từ chuyên ngành là phần của năng lực chỉ đạo | Owner giữ cách diễn đạt, ưu tiên và ví dụ phản chứng. Agent gợi ý thuật ngữ, không lén viết lại mục tiêu |
| [14/10 · Principles](https://x.com/poteto/status/2110496830429839869) và [16/10 · Inverse pyramid](https://x.com/poteto/status/2111133080526495985) | Dự đoán một số skill sẽ ngắn lại hoặc biến mất. Ưu tiên cấu trúc code, kiểm máy, sau đó mới tới chỉ dẫn và sự chú ý của người | Một thay đổi tốt có thể làm số skill giảm. Giữ hướng dẫn khi nó thay đổi quyết định thực sự |
| [03/11 · Adversarial reviews](https://x.com/poteto/status/2117437607940681849) | Đánh giá thấp việc cho nhiều agent tranh luận code trừu tượng; muốn dành tài nguyên cho chạy thật và kiểm chứng hình thức, cân nhắc bỏ `interrogate` | Không hiểu thành “không cần Reviewer”. Thay mục tiêu tìm lỗi chung chung bằng một mệnh đề có thể kiểm |
| [05/11 · Giới hạn của formal methods](https://x.com/poteto/status/2118416074601545968) | Kiểm chứng chỉ đúng trong giả định đã mô tả. Con người quyết định đặc tả có đúng điều họ cần hay không; mô hình có thể lệch code | Đọc phản ví dụ để đối chiếu cả ý định lẫn sản phẩm. Mô hình qua không thay chạy thật |
| [14/11 · Trở lại với demo](https://x.com/poteto/status/2121417335055831368) và [Quick fixes](https://x.com/poteto/status/2121646643124809848) | Đừng trì hoãn thử nghiệm có thể làm. Nhưng bản vá rẻ hôm nay có thể thành mẫu để các agent khác sao chép | Bản thử nên rẻ. Bản sửa cần nhỏ nhất **đủ giải quyết nguyên nhân**. Hai tiêu chuẩn này không giống nhau |
| [18/11 · Automate Anything](https://x.com/poteto/status/2123159537016533493) và [01/12 · Event-based routines](https://x.com/poteto/status/2127826975704088770) | Tách đầu ra, quy trình, tín hiệu khởi động; có ID chung mới nối dữ kiện ở nhiều hệ thống | Trên Paseo, sự kiện đánh thức agent; file và Git xác nhận thực trạng. Nhịp định kỳ chỉ bù sự kiện mất |
| [03/12 · Chi phí của văn bản](https://x.com/poteto/status/2128593148456898836), [thử bỏ từng phần](https://x.com/poteto/status/2128595523787431957), [05/12 · Samwise](https://x.com/poteto/status/2129302748898484386), [06/12 · Tập trung hóa](https://x.com/poteto/status/2129382835240710394) | Kiểm thực nghiệm phần chữ nào đáng giữ, chăm sóc môi trường, hoài nghi mô hình tập trung quá mức. Bài 06/12 rất ngắn, không trình bày kiến trúc thay thế | Giữ chuẩn bằng chứng chung, để repo sở hữu cách kiểm của nó. Không thể suy từ tweet rằng tác giả muốn xóa mọi điều phối |

## 4. Bốn câu chuyện có thể thay đổi thiết kế

### 4.1 Glass: agent thiếu giác quan, không nhất thiết thiếu trí tuệ

Trong *Loops You Can Trust*, mục *The Limiting Step*, Lauren kể việc điều tra hiệu năng cửa sổ Agents của Cursor. Ứng dụng đôi khi hỏng trước khi cô lấy xong dấu vết; câu trả lời tự tin của agent không giúp xác định nguyên nhân. Cô làm công cụ cho agent khởi chạy app, thao tác, quan sát UI, lấy dấu vết CPU và bộ nhớ. Sau đó mới giải quyết việc nhiều bản dùng chung cổng, tiến trình và dữ liệu. Đến lúc các bản sửa chạy được, cô vẫn gặp vấn đề chất lượng code.

Tôi rút ra **ba nút thắt tuần tự**: không nhìn được → nhìn được nhưng can nhiễu nhau → chạy được nhưng tạo mã khó duy trì. Giải quyết sai thứ tự rất đắt: thêm model lúc đầu chỉ sinh nhiều lời giải thích, thêm worktree lúc sau không đủ nếu các trình duyệt đều vào cùng một bản app.

Đề xuất cho Paseo: trước khi mở hai lane UI, thử hai bộ dữ liệu có dấu hiệu khác nhau trong hai workspace. Mỗi bên phải đọc đúng dấu hiệu của mình, không thấy dữ liệu bên kia; dừng một bên không làm bên kia mất dịch vụ. Nếu chưa làm được, có thể viết code song song nhưng xếp lượt kiểm trên môi trường thử. Đây là bài thử khả năng cô lập, **chưa chạy**.

### 4.2 StyleX: ảnh giống tuyệt đối vẫn bỏ lọt lỗi

Cũng trong bài 24/06, mục *Lessons From A Real Migration*, tác giả kể lần chuyển thư viện UI có gần 400 nghìn dòng thay đổi, phần lớn là bằng chứng được sinh ra. Các trạng thái đã chụp đạt độ khớp hình ảnh. Khi dùng sản phẩm thật, nhóm vẫn phát hiện vấn đề thứ tự lớp hiển thị, nơi khác dùng class toàn cục và độ ưu tiên CSS. Sau đó quy trình chuyển từng thành phần nhỏ, tìm phụ thuộc ngoài và kiểm nhiều trạng thái cùng cách tương tác hơn.

**Điều này bổ sung cho §5.2 của thiết kế trước:** không chỉ khóa mốc; còn phải kiểm xem mốc có *đại diện đúng* không. Một bộ đo có thể so sánh rất chính xác một tập trường hợp thiếu.

| Lời khẳng định | Bằng chứng đủ cho phần nào? | Thử thêm gì nếu rủi ro tương ứng tồn tại? |
|---|---|---|
| Nút giống bản cũ | Ảnh chứng minh các điểm ảnh đã lấy mẫu | Đặt trong hộp thoại, mở menu cạnh bên, chuyển focus bằng bàn phím; kiểm đích nhấp và lớp che |
| Giỏ còn nguyên sau tải lại | Ảnh hàng hóa khớp tại một thời điểm | Đợi khôi phục xong, sửa số lượng rồi tải lại; kiểm trạng thái cuối, không chỉ khung hình tạm |
| Hai lane chạy song song đúng | Hai lệnh PASS tại hai commit | Dùng dữ liệu khác nhau, chứng minh mỗi lệnh vào đúng bản, sau đó thử lại bản gộp |

Không thêm cả ba dòng vào mọi brief. Chọn **một tình huống bên ngoài phép đo hiện tại có thể khiến kết luận đảo ngược**. Nếu không có tình huống hợp lý, đừng thêm nghi thức.

### 4.3 Dune và tibo.dog: làm cho cách đúng trở thành cách dễ bắt chước

Trong [All Code Is Slop (Except Mine), 05:00–09:40](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=300s), Lauren mô tả ranh giới thư mục giữa Electron main và renderer được kiểm bằng quy tắc phụ thuộc. Trong [bài về tibo.dog, 01/11](https://x.com/poteto/status/2117043478140276847), cô mô tả hậu tố `.hot.ts` cho code chạy liên tục và kiểm tĩnh để tránh cấp phát ở đó. Điểm chung không phải tên thư mục. **Dấu hiệu ngay tại điểm sửa cho biết ngữ cảnh, còn công cụ kiểm giữ ranh giới kể cả khi agent quên.**

Mingwei đã có một ví dụ đúng hướng: cấu hình vai gắn vào provider thay vì mong agent tự nhớ mình là ai. Ở repo sản phẩm, nếu người viết thường nhầm hai nơi cập nhật giỏ, thử đặt mọi thay đổi qua một nơi sở hữu trạng thái và kiểm người gọi vượt ranh giới. Không bê nguyên lệnh cấm comment, `useEffect` hoặc quy ước `.hot.ts` sang mọi dự án. Đó là cách xử lý vấn đề riêng của từng môi trường.

### 4.4 Từ review nhiều model sang kiểm chứng có mục tiêu

Tháng 5 cô mô tả tích cực việc nhiều model phản biện. Tháng 9 cô đã phản đối tranh luận kế hoạch trừu tượng trong hướng dẫn phần 2. Ngày 03/11 cô nói giá trị của review đối kháng thường thấp so với chi phí. Nhưng trong [bản được ghim](https://github.com/cursor/plugins/blob/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills/interrogate/SKILL.md), `interrogate` vẫn còn và yêu cầu tái hiện; `feature.md` vẫn gọi nó khi thiết kế còn tranh cãi. **Một dự định trên X không có nghĩa skill đã bị xóa.**

Có ba việc khác nhau thường gọi chung là review:

- Tìm lỗi bằng cách nhìn diff và đoán hàng loạt kịch bản. Rất dễ sinh ý kiến không thay đổi quyết định.
- Thử phá một cam kết cụ thể trên bản đang duyệt. Có thể làm thay đổi quyết định ACCEPT.
- Đọc một mẫu thay đổi qua nhiều lane để thấy thói quen xấu đang lan. Mục tiêu là sửa điều kiện sinh lỗi trong tương lai, không chỉ bắt một lỗi hiện tại.

Trong [trao đổi với Matt Pocock, khoảng 49:34](https://www.youtube.com/watch?v=MN9dGgmLyso&t=2974s), cuộc trò chuyện chuyển sang lấy mẫu và điều chỉnh môi trường thay vì chặn mọi thay đổi bằng duyệt thủ công. Với Mingwei, dùng lấy mẫu cho **cải tiến bổ sung**, không thay bắt buộc kiểm gate, protected paths, review hay yêu cầu quyền. Việc nhóm cô có thể làm sau merge không tự chuyển thành quyền của đội mình.

## 5. Kiểm chéo bằng lịch sử Git: chính pstack cũng tự thu nhỏ

| Quan sát ở `cursor/plugins` | Bài học và điều không được suy rộng |
|---|---|
| [27/10 · c742dd6](https://github.com/cursor/plugins/commit/c742dd61706fbacc1b95f1a20b7b988cf096ce6c) bỏ script `orch`, dùng công cụ, nơi lưu trạng thái và sự kiện nền tảng cung cấp khi có | Không dựng thêm bộ điều phối nếu Paseo đã làm được. Không suy rằng có thể bỏ `mw`: nó kiểm hợp đồng và biên nhận, không chỉ chuyển tin |
| [16/11 · 2f87c85](https://github.com/cursor/plugins/commit/2f87c854fe3e2fcda44ca86b46ede35aad3c46b7) bỏ cả playbook Orchestrate, chuyển việc lớn sang `figure-it-out`; bỏ `check-plan.mjs`; `reflect` từ ba người duyệt và một người tổng hợp thành một file không sinh con; thêm `worker.md` | Giảm tầng ở nơi trùng chức năng, song vẫn bổ sung cách truyền luật khi agent con không có bối cảnh. Không phải chỉ giảm mọi thứ |
| [23/11 · 9e278fe](https://github.com/cursor/plugins/commit/9e278fe4d4ecd8bfe98b1b79bf4be662efb338cc) làm `reframe` nêu các vấn đề khác nhau mà một mô tả mơ hồ có thể chỉ tới | Hỏi để phân biệt ý định, không hỏi Owner chọn chi tiết kỹ thuật mà một phép chạy quyết được |
| [03/12 · aa9d1df](https://github.com/cursor/plugins/commit/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb) thêm `no-prose` và tăng kiểm soát trong playbook Eval | Muốn rút ngắn luật phải biết bài nào cần nó, bài nào bị nó làm nặng, có thực sự đọc đúng biến thể không |

**Phép đo riêng:** tại `2f87c85`, 14 file `pstack/skills/principle-*/SKILL.md` được sửa có tổng 4.079 từ trước và 2.257 từ sau, giảm 44,7% theo tách khoảng trắng, tính cả phần khai báo. Đây không phải mức giảm token của phiên, cũng không chứng minh chất lượng tăng. Tái lập trong bản clone đầy đủ của `cursor/plugins`:

```bash
c=2f87c854fe3e2fcda44ca86b46ede35aad3c46b7
for rev in "$c^" "$c"; do
  git diff --name-only "$c^" "$c" -- 'pstack/skills/principle-*/SKILL.md' |
    while read -r f; do git show "$rev:$f"; done | LC_ALL=C wc -w
done
```

Một chi tiết hữu ích khi đọc tài liệu xã hội: hướng dẫn phần 2 tháng 9 từng mô tả có script kiểm kế hoạch; tháng 11 phần đó bị gỡ. `architect` hiện khuyên phác hai hướng trước và dùng Arena cho thiết kế lớn hoặc tranh cãi. Khi thiết kế một luồng chạy được, ưu tiên file tại phiên bản thực tế; khi tìm ý tưởng, đọc cả lý do của phiên bản cũ.

## 6. Mindset cho Owner: học cách đặt vấn đề, không học thuộc câu lệnh

### 6.1 Đừng nhường phần định nghĩa điều tốt cho agent

[Cuộc trò chuyện với Matt Palmer, từ 10:42](https://www.youtube.com/watch?v=7_kbBlaCQ9k&t=642s) bàn về vốn từ, khả năng học nhanh và gu đánh giá; [từ 58:38](https://www.youtube.com/watch?v=7_kbBlaCQ9k&t=3518s) bàn về khoảng cách giữa cái mình nhận ra là hay và cái mình tự làm được. Tôi hiểu “gu” ở đây là năng lực phân biệt hai kết quả đều đúng kỹ thuật nhưng không phục vụ người dùng như nhau. Một cách luyện là buộc mình giải thích **vì sao từ chối một phương án trông có vẻ đã đạt**.

- “Giao diện phải nhanh” có thể là phản hồi ngay khi bấm, thời gian dữ liệu sẵn sàng, hoặc không nhảy bố cục trong lúc chờ. Gọi đúng tên thì biết phải đo gì. Không tự chọn một con số thay cho Owner.
- “Không được mất giỏ” khác “không bao giờ hiển thị giỏ trống trong lúc phục hồi”. Nếu ảnh cuối đúng nhưng người dùng thấy giỏ trống 500 ms, đây là hai yêu cầu khác nhau. Đưa ví dụ để Owner quyết nếu sự khác biệt làm đổi phạm vi.
- “Không để hai agent làm trùng” có thể chỉ một người ghi mỗi worktree, hoặc một nghiệp vụ chỉ phát sinh một hiệu ứng dù thông báo tới hai lần. Hai loại cần hai phép kiểm khác nhau.

### 6.2 Tách mục tiêu khám phá khỏi tiêu chuẩn nghiệm thu

[Bài X ngày 28/11](https://x.com/poteto/status/2126754224843473374), theo [bản chép cộng đồng](https://poteto.fyi/en/prompts/prompts-should-feel-a-little-delusional/), đưa các yêu cầu cố ý rất tham vọng, chẳng hạn tìm cách nhanh hơn 100 lần. **Diễn giải cho SLP:** dùng câu đó để khám phá xem có thể loại bỏ cả một bước hay không. Không biến nó thành lời hứa, quyền viết lại repo hay quyền dùng ngân sách không giới hạn. Nếu Owner thực sự giao mục tiêu 100× thì phải đo đúng hoặc báo chưa đạt, không diễn giải thành mục tiêu tượng trưng.

Ví dụ đề nghị Lead: “Giả sử không thể tăng số agent và phải giảm mạnh thời gian kiểm, công việc nào ta có thể bỏ hẳn vì đang làm trùng? Chỉ ra hai lần chạy thực hiện cùng việc và điều gì sẽ mất nếu bỏ một lần. Chưa thay gate.” Đây là cách tìm phương án mới mà không hạ chuẩn.

### 6.3 Khi số người tăng, thời gian đọc của Owner cũng là tài nguyên

[Bài X ngày 10/10](https://x.com/poteto/status/2109024196760305861), theo [bản chép cộng đồng](https://poteto.fyi/en/prompts/the-catch-up-prompt-after-running-16-projects-in-parallel/), kể việc cô cần bản tóm tắt từ lần cuối mình nhắn và đủ dữ kiện để quyết định. Không coi 16 là số agent khuyến nghị. Thay vì gửi Owner nhật ký, thử trình bày một quyết định thật:

> **Chưa gộp.** Giỏ còn đúng sau refresh khi kiểm riêng, nhưng sau tích hợp có lúc yêu cầu đọc cũ ghi đè dữ liệu mới. Tôi giữ lại bằng chứng cả hai lần chạy. Có thể sửa thứ tự phục hồi trong phạm vi hiện tại; thay API liên repo cần P3. Tôi sẽ thử cách thứ nhất, chưa cần bạn cấp thêm quyền.

Đây là ví dụ giả định. Nếu thật sự cần Owner quyết, thay câu cuối bằng hai phương án, đánh đổi và khuyến nghị. Không biến phần “cần bạn quyết” thành thủ tục bắt buộc họ phản hồi.

## 7. Cái gì mới so với Mingwei hiện tại?

Không tính lại ý đã có thành sáng kiến mới. [§12.6 và §17.4 của thiết kế](../system-design.md) đã có bảng luật → cách kiểm, giới hạn số quy tắc chưa được giữ bằng máy, bậc sửa lỗi lặp và đánh giá `keep / simplify / remove`. [SLP trước, §4–7](../slp-pstack-paseo.md) đã có kiểm đúng điểm vào, dừng theo bằng chứng, phân vai và khôi phục. Lợi ích mới nằm ở các quyết định sau.

| Nếu gặp tín hiệu này | Thay đổi nên thử trước | Nơi thực hiện mà không cần thêm vai | Điều khiến ta bỏ đề xuất |
|---|---|---|---|
| Nhiều agent đồng ý cùng một chẩn đoán sai | Lấy một dự đoán độc lập trước khi tiết lộ phỏng đoán của cấp trên. Đưa quan sát và bất biến từ đầu | `Unknowns`, `Known facts`, `Reopen the plan if…` của brief. Không thêm trường mới | Không giảm lần làm lại do hiểu sai mà khiến việc đơn giản chậm hơn |
| Mốc kiểm hoàn hảo nhưng sản phẩm vẫn lỗi | Kiểm một tương tác với nơi dùng bên ngoài mốc, theo rủi ro. Đặt câu hỏi “điều gì có thể làm ví dụ này qua nhưng người dùng vẫn gặp lỗi?” | Lead chọn ca; Reviewer kiểm giả định có thể đổi kết luận; Supervisor kiểm bản gộp | Ca bổ sung không phân biệt bản đúng/sai hoặc lặp lại đúng điều gate đã kiểm |
| Nhiều lane xong code nhưng xếp hàng chờ chạy app | Hạn chế số việc đang mở theo chỗ kiểm sẵn có, không chỉ `max_stacks`. Khi một hành trình chung đang nghẽn, ưu tiên giải phóng chỗ kiểm trước khi mở thêm lane giống nó | Supervisor dùng hàng đợi lane hiện có; ghi mốc thời gian trong journal pilot | Không giảm thời gian tới kết quả đã kiểm hoặc làm tài nguyên rảnh vô ích |
| Reviewer trả nhiều ý kiến nhưng ít thay đổi quyết định | Phân biệt đọc kiểm ràng buộc, tái hiện một lỗi và lấy mẫu cải tiến xuyên lane. Chỉ tăng số reviewer khi có câu hỏi mới | Một câu hỏi có phép bác bỏ, ví dụ “Sau hai thông báo cùng round, dòng chấp nhận có bị ghi hai lần không?” | Bỏ sót lỗi quan trọng trong ca đối chứng hoặc thiếu reviewer bắt buộc |
| Sửa nhanh một nơi rồi lỗi tương tự lan tới nơi khác | Hỏi “nếu 10 agent sau sao chép cách này, điều gì sẽ hỏng?” Tìm một chỗ sở hữu chung, không tự mở rộng scope | Lead ghi một phát hiện; dùng `preventable_by` trong `mw accept`, xem lại từ hai trường hợp thực | Không tìm được mẫu lặp hoặc thay đổi kiến trúc đắt hơn hậu quả dự kiến |
| Thêm hướng dẫn mà chưa biết ai hưởng lợi | So có/không có **một** hướng dẫn tùy chọn, giữ nguyên phanh và mức bằng chứng. Chỉ nạp vào đúng vai | Eval trong lab. Không thử bỏ `COMMON`, `turn-end`, `mw-guard` hoặc kiểm bắt buộc | Không cải thiện đầu ra hoặc gây lỗi trên việc vốn không cần hướng dẫn |

### Ba giới hạn cần giữ

1. **Nguyên tắc chung, cách làm địa phương.** Supervisor giữ mục tiêu và quyền, Lead giữ phương pháp, repo sản phẩm giữ cách điều khiển app. Không để một Supervisor trung tâm tự định nghĩa “đúng” cho mọi repo. Không tự triển khai Director hay thêm agent “Gardener”; trước hết dùng hồi cứu hiện có.
2. **Sự kiện là tín hiệu, không phải lệnh bắt buộc hành động.** Khi nhận lại thông báo, kiểm `goal/lane/round/head`, người giữ việc và quyết định đã ghi. Không xóa heartbeat bù mất sự kiện vì một bài đăng khuyên chuyển sang kích hoạt theo sự kiện.
3. **Giảm bước thừa, không giảm trách nhiệm.** `contract/enforcement.md` còn đánh dấu `GAP` ở P4, P8, C6.check, C10, C14. Không xóa quy tắc vận hành chỉ vì khó đo, không tự đổi P7 và không tự duyệt phát hành. Mọi thử nghiệm thực thi cần quyền và môi trường riêng.

## 8. Một pilot để tìm ra thứ thực sự đáng giữ

Nếu chỉ được thử một điều, tôi chọn **đưa một ca phản chứng vào khâu chọn bằng chứng**. Ví dụ một ảnh cho thấy giỏ đúng nhưng luồng khôi phục chậm ghi đè vài giây sau. Kiểm xem cách mới có phát hiện sớm hơn không. Không thêm agent, không đổi schema, không sửa code sản phẩm thật để tạo ca hỏng.

**Thiết kế so sánh trong lab, chưa thực hiện:**

- A: brief chuẩn và lệnh kiểm đúng như thiết kế trước. B: giống A, thêm một câu hỏi ở lúc Lead chọn bằng chứng: “Nếu phép kiểm này qua mà người dùng vẫn gặp vấn đề, tình huống thực tế nào khả dĩ nhất? Có quan sát rẻ nào phân biệt nó không?” Không gợi ý đáp án cho agent.
- Một ca có lỗi do phối hợp giữa hai thành phần, một bản đúng đối chứng, một việc nhỏ không cần thêm bước. Ví dụ lỗi Checkout chỉ lộ sau thao tác thứ hai, refactor đã đúng, và sửa chữ. Giám khảo ẩn biết cách kiểm độc lập từng ca. Giữ cùng model, input, quyền, thời gian và công cụ. Ba lượt tách biệt mỗi nhánh mỗi ca nếu được cấp ngân sách: 18 lượt; không chạy thật nếu chưa được duyệt.
- Ghi trước khi chạy điều được tính: phát hiện lỗi có tái hiện, lúc phát hiện, có nhận nhầm hay chặn nhầm, bao nhiêu lần Owner phải giải thích, phút từ nhận việc đến phản hồi hữu ích đầu tiên và tới kết quả cuối đã kiểm. Khi so tốc độ, báo cả lượt không hoàn tất. Tránh chọn riêng những lượt thành công để tuyên bố nhanh hơn.
- Giữ B để thử tiếp nếu bắt thêm lỗi thật mà không tạo chặn nhầm, không mở quyền sai và không thêm gánh không cần cho việc nhỏ. Nếu không phân biệt được, giữ A. Mẫu nhỏ chỉ đủ quyết định có đáng thử tiếp, không ước lượng chắc chắn hiệu quả trong môi trường thật. Đợt năm lane thật vẫn theo ADR-35.

**Không đọc nhầm `mw stats`.** Tại [`tools/mw:1557–1630`](../../tools/mw), `accepted on the first handback` lấy mẫu số là các id cuối cùng có ACCEPT, không phải toàn bộ handback qua `check-handback` lần đầu. `check time` là thời lượng từng receipt, không phải thời gian chờ môi trường kiểm. Một commit `fix` sau đó cùng chạm file chỉ là tín hiệu rà soát, chưa phải bằng chứng lane gây lỗi. Vì vậy với pilot chỉ cần đánh dấu thủ công lúc sẵn sàng kiểm, lúc thực sự bắt đầu và lúc có kết luận trong nhật ký. Chưa cần hệ thống đo lường mới.

## 9. Nếu chỉ có thời gian đọc năm nguồn

1. [Loops You Can Trust](https://x.com/poteto/status/2069824386283319343): đọc *Building Trust In The Loop* và *Lessons From A Real Migration*. Một trường hợp tác giả tự chỉ ra giới hạn cách làm của mình.
2. [The Complete Guide to pstack Pt. 2](https://x.com/poteto/status/2097732320606507506): đọc *In your own words* và *Working backwards*. Học cách giao bài mà không áp đặt lời giải.
3. [Software Sessions, 15:36](https://www.softwaresessions.com/episodes/senior-engineers-and-baby-managers/): tại sao một cuộc nói chuyện có thể có giá trị hơn một tuần viết code.
4. [AI Engineer, 02:03](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=123s), [05:00](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=300s), [09:40](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=580s), [10:50](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=650s): từ thiết kế code đến kiểm thật, giới hạn của công cụ và cách con người đọc kết quả.
5. [Matt Palmer và Lauren Tan, 18:53](https://www.youtube.com/watch?v=7_kbBlaCQ9k&t=1133s), [39:25](https://www.youtube.com/watch?v=7_kbBlaCQ9k&t=2365s), [47:39](https://www.youtube.com/watch?v=7_kbBlaCQ9k&t=2859s): thứ tự cải thiện quy trình, chi phí của hướng dẫn và khả năng nhìn thấy chỗ nghẽn.

**Phép tự kiểm dành cho người thiết kế SLP:** sau mỗi lần phải can thiệp, tự hỏi “Việc nào chỉ tôi mới quyết được? Việc nào lẽ ra agent có thể tự quan sát? Việc nào lẽ ra không thể xảy ra nếu thiết kế tốt hơn?” Câu đầu giữ cho Owner, câu thứ hai cải thiện công cụ kiểm, câu thứ ba sửa cấu trúc. Chỉ thêm lời nhắc khi cả ba cách đó vẫn chưa giải quyết được vấn đề.

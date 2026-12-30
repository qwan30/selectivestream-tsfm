# Điều kiện tối ưu và hai biên

[C003 và C042](RiskProof.lean) dùng hàm chi phí kỳ vọng của luật độc lập đối xứng với hàm phân phối liên tục. Đạo hàm nhận từ thương sai phân bị chặn bởi 1. Đường đỡ của giá trị tuyệt đối cho bất đẳng thức toàn cục. Khi ngân sách bằng 0, lấy đầu phải của đoạn có chi phí 0. Khi ngân sách dương nhưng chưa đủ, tính liên tục cho một ngưỡng với đạo hàm dương. Nếu ngân sách đủ, sao chép toàn bộ độ lớn khả dụng là tối ưu. Khi có trần B, nghiệm được xây dựng với min(M,B) và so sánh theo M ban đầu. Không cần giả định nghiệm duy nhất.

[C004 và C063](Risk.lean) xét luật có điều kiện của mục tiêu có dấu. Hai đạo hàm một phía dùng xác suất của các khoảng mở và đóng tại quyết định. Tại nguyên tử dùng hai bất đẳng thức. Ở biên chỉ kiểm tra hướng khả thi và đoạn một điểm luôn thỏa điều kiện. Phương trình ở nội điểm áp dụng khi khả vi. Với C063, cùng một hệ số phạt không âm và ngân sách đạt dấu bằng cho phép lấy kỳ vọng các bất đẳng thức rồi triệt tiêu chi phí. Phải cung cấp luật có điều kiện, tính đo được và khả tích như đã ghi trong phát biểu. Chứng minh không dựng posterior từ dữ liệu hay xác nhận giá trị 6.09242.

Sự cố công cụ trước khi khóa chứng minh được ghi trong [RECOVERY](RECOVERY.md). Hai lệnh bị chặn khi đó chỉ có tường thuật. Chúng không cung cấp bằng chứng đạt. [Kiểm tra sau khôi phục](restored.log) dùng khóa gốc.

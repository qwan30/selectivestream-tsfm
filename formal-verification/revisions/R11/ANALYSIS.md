# C015 · Cận lượng tử hóa

Với danh sách K mức cố định, tại từng x, sai số lũy thừa p của bất cứ mức nào cũng ít nhất bằng rᵖ trừ tổng các phần dương của rᵖ−|x−vᵢ|ᵖ. Cho phép lặp mức, bỏ mức và chọn ngẫu nhiên. Trên [0,a] tích phân mỗi phần dương không quá tích phân trên [vᵢ−r,vᵢ+r], bằng 2p r^(p+1)/(p+1). Lấy r=a/(2K).

Dùng p=2, a=c rồi C039 để thu c²/(24LK²) cùng cận ổn định. Dùng p=1, a=c/2 cho sai số tuyệt đối. C028 giữ phần phạt không âm ở ngoài đoạn, C029 cho nửa sai số trong đoạn. Khử phần phạt bằng ràng buộc năng lượng, thu c²/(32LK). Với K≥2 làm tròn xuống lưới bước c/(K−1) cho cận trên. Không suy rộng kết luận sang quan sát nhiễu. Dòng C049 về ví dụ số được giữ riêng.

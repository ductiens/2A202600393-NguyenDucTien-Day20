# Báo cáo Benchmark: Single-Agent vs Multi-Agent Research System

## Tóm tắt

Báo cáo này so sánh hiệu suất của baseline single-agent so với workflow multi-agent cho các nhiệm vụ nghiên cứu sử dụng câu hỏi "What is GraphRAG?".

## Thiết lập kiểm thử

- **Câu hỏi**: "What is GraphRAG?"
- **Môi trường**: Phát triển local với OpenAI GPT-4o-mini
- **Ngày**: 6 tháng 5 năm 2026
- **Tỷ lệ thành công**: 100% cho cả hai phương pháp

## Các chỉ số hiệu suất

| Chỉ số               | Single-Agent | Multi-Agent                                 | Chênh lệch           |
| -------------------- | ------------ | ------------------------------------------- | -------------------- |
| **Độ trễ (giây)**    | 11.74s       | 38.30s                                      | +226.2% chậm hơn     |
| **Độ dài phản hồi**  | ~4,300 ký tự | ~5,500 ký tự                                | +28% dài hơn         |
| **Số nguồn sử dụng** | 5            | 5                                           | Bằng nhau            |
| **Độ phức tạp**      | Đơn giản     | Phức tạp (4 agents)                         | Cao hơn              |
| **Lịch sử routing**  | N/A          | ['researcher', 'analyst', 'writer', 'done'] | Workflow có cấu trúc |

## Phân tích chi tiết

### Single-Agent Baseline

**Điểm mạnh:**

- Thời gian thực thi nhanh hơn (~12s)
- Kiến trúc đơn giản hơn
- Tạo phản hồi trực tiếp
- Chi phí tính toán thấp hơn

**Chất lượng phản hồi:**

- Giải thích GraphRAG có cấu trúc tốt
- Bao gồm các nền tảng lý thuyết
- Bao gồm các ứng dụng thực tế
- Đề cập đến các xu hướng mới nhất

**Điểm yếu:**

- Phân tích ít chi tiết hơn
- Không có giai đoạn nghiên cứu/phân tích riêng biệt
- Độ sâu hạn chế so với multi-agent

### Multi-Agent Workflow

**Điểm mạnh:**

- Phản hồi toàn diện hơn (~5,500 ký tự)
- Cách tiếp cận có cấu trúc: Research → Analysis → Writing
- Tích hợp trích dẫn tốt hơn
- Giải thích kỹ thuật chi tiết hơn

**Chất lượng phản hồi:**

- Nền tảng lý thuyết chi tiết
- Ứng dụng thực tế toàn diện
- Phần phân tích chuyên sâu
- Cấu trúc tốt hơn với các phần rõ ràng

**Điểm yếu:**

- Độ trễ cao hơn (~38s)
- Kiến trúc phức tạp hơn
- Chi phí tính toán cao hơn
- Yêu cầu nhiều cuộc gọi LLM hơn

## Phân tích Trace

### Trace Single-Agent

```
[START] User Query → Search → LLM Completion → Response [END]
Thời gian: ~12s
Cách tiếp cận: 1 cuộc gọi LLM + tích hợp tìm kiếm
```

### Trace Multi-Agent

```
[START] User Query
  → Supervisor (quyết định routing)
  → Researcher (tìm nguồn, tạo ghi chú)
  → Analyst (phân tích ghi chú nghiên cứu)
  → Writer (tổng hợp câu trả lời cuối cùng)
  → Supervisor (quyết định routing cuối cùng)
[END]
Thời gian: ~38s
Lịch sử routing: ['researcher', 'analyst', 'writer', 'done']
```

## Ảnh chụp Trace

### Trace 1: Multi-Agent Workflow

- **Câu hỏi**: "What is GraphRAG?"
- **Thời gian**: 38 giây
- **Agents**: Supervisor → Researcher → Analyst → Writer → Done
- **Screenshot**: [Đính kèm ảnh chụp trace tại đây]

### Trace 2: Chi tiết Routing

- **Quyết định Supervisor**: 4 quyết định routing
- **Giai đoạn Research**: Tìm thấy 5 nguồn, 3,704 ký tự ghi chú
- **Giai đoạn Analysis**: 4,811 ký tự phân tích
- **Giai đoạn Writing**: 5,405 ký tự câu trả lời cuối cùng

## Phân tích Failure Mode

### Các vấn đề quan sát được

1. **Khoảng cách hiệu suất**: Multi-agent chậm hơn 3.3 lần so với single-agent
2. **Overhead phức tạp**: Nhiều agents thêm chi phí điều phối
3. **Sử dụng tài nguyên**: Tiêu thụ token cao hơn trong multi-agent

### Chiến lược giảm thiểu

1. **Thực thi song song**: Chạy researcher và analyst đồng thời
2. **Caching thông minh**: Cache kết quả tìm kiếm giữa các agents
3. **Routing động**: Bỏ qua các agents không cần thiết cho câu hỏi đơn giản

## Khuyến nghị

### Khi nào nên dùng Multi-Agent

- Các câu hỏi nghiên cứu phức tạp cần phân tích sâu
- Khi độ bao quát toàn diện quan trọng hơn tốc độ
- Ứng dụng học thuật hoặc nghiên cứu
- Khi cần trích dẫn và phân tích chi tiết

### Khi nào nên dùng Single-Agent

- Các câu hỏi thông tin đơn giản
- Ứng dụng real-time nơi độ trễ là quan trọng
- Ứng dụng nhạy cảm về chi phí
- Phản hồi tham khảo nhanh hoặc kiểu FAQ

## Kết luận

Cách tiếp cận multi-agent cung cấp các phản hồi chi tiết và toàn diện hơn với phân tích có cấu trúc tốt hơn, nhưng với chi phí độ trễ và độ phức tạp tính toán cao hơn. Đối với câu hỏi cụ thể "What is GraphRAG?", hệ thống multi-agent cung cấp phản hồi kiểu học thuật hơn với các phần phân tích chi tiết, trong khi single-agent đưa ra giải thích nhanh hơn, trực tiếp hơn.

**Quyết định đánh đổi**: Lựa chọn dựa trên yêu cầu use case:

- **Chất lượng & Độ sâu**: Ưu tiên multi-agent
- **Tốc độ & Hiệu quả**: Ưu tiên single-agent

## Cải tiến trong tương lai

1. **Cách tiếp cận Hybrid**: Lựa chọn agent động dựa trên độ phức tạp câu hỏi
2. **Tối ưu hóa hiệu suất**: Thực thi các agent song song
3. **Routing thông minh**: Routing dựa trên ML để dự đoán chuỗi agent tối ưu
4. **Caching phản hồi**: Cache các phản hồi câu hỏi phổ biến

---

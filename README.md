# A6 - Core Business Service

## 1. Giới thiệu

A6 Core Business là dịch vụ xử lý nghiệp vụ trung tâm trong hệ thống Smart Campus Operations Platform.

Service này nhận dữ liệu từ các nhóm khác như IoT Ingestion hoặc AI Vision, kiểm tra các luật nghiệp vụ, tạo sự kiện bất thường và lưu vào PostgreSQL.

## 2. Chức năng chính

- Kiểm tra trạng thái service qua `/health`
- Nhận dữ liệu IoT qua `/iot`
- Nhận dữ liệu AI Vision qua `/vision`
- Tạo event khi có bất thường
- Lưu event vào PostgreSQL
- Cho phép xem danh sách event qua `/events`

## 3. Công nghệ sử dụng

- FastAPI
- PostgreSQL
- SQLAlchemy
- Docker Compose

## 4. API

### GET /health

Kiểm tra service đang chạy.

### POST /iot

Nhận dữ liệu cảm biến IoT.

Nếu `temperature > 40`, hệ thống tạo event `HIGH_TEMPERATURE`.

### POST /vision

Nhận kết quả AI Vision.

Nếu phát hiện người và người đó không được xác thực, hệ thống tạo event `UNAUTHORIZED_PERSON`.

### GET /events

Lấy danh sách event đã lưu trong PostgreSQL.

## 5. Cách chạy

```bash
docker compose up -d --build
## Xử lý lỗi

A6 có xử lý lỗi cơ bản trong các trường hợp:

- MQTT broker không kết nối được: ghi log lỗi, service FastAPI vẫn chạy.
- Payload từ A1/A3 không phải cảnh báo: không tạo Event, chỉ ghi log.
- Payload cảnh báo nhưng thiếu một số field: dùng giá trị mặc định như `unknown-device`, `unknown-location`.
- PostgreSQL lỗi: ghi log lỗi khi lưu Event.
- A5/A7 chưa cấu hình endpoint: bỏ qua gửi dữ liệu và ghi log `not configured`.

Nhờ đó, A6 không bị dừng toàn bộ khi một thành phần bên ngoài gặp lỗi.
## Kiến trúc A6 Core Business

A6 đóng vai trò xử lý nghiệp vụ trung tâm.

Luồng dữ liệu:

A1 IoT Ingestion
A3 Access Gate
A4 AI Vision
        ↓
A6 Core Business
        ↓
PostgreSQL
        ↓
A5 Analytics / A7 Notification

## Luồng xử lý

1. A1 publish sensor event qua MQTT topic `smart-campus/events/sensor`.
2. A3 cung cấp access event qua REST hoặc MQTT topic `smart-campus/events/access`.
3. A4 gửi kết quả AI Vision qua REST endpoint `/vision`.
4. A6 nhận dữ liệu, kiểm tra Business Rule.
5. Nếu dữ liệu bất thường, A6 tạo Event.
6. Event được lưu vào PostgreSQL.
7. Event có thể được cung cấp cho A5 Analytics hoặc A7 Notification.
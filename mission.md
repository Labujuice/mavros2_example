# MAVROS PASSTHROUGH 測試程式

## Goal
- 測試 ros2 MAVROS 的 passthtough功能是否正常
- ros2 docker 跑起來
- mavros 跑起來, 共兩套.
  - 第一套 設定 uav_id = port_A
  - 第二套 設定 uav_id = port_B
  - 使用 16550 與 16551 將兩個 port 的 transmit and receive 接起來
- 使用 python3 進行 測試程式的實做
  - 針對 port_A 發送整串的msg, 必須是 使用 mavlink_packet 標準包裝裝好, 放進去 port_A transmit
  - 使用ROSTOPC ECHO 去看看是否有收到該封包
  - 反之則是另外一個程式從 port_B 做一樣的事情

## env and conditions
- ROS2 version: Jazzy
- passthrough 在 ros2 已經不是使用 /mavros/mavlink/to and from 操作. 應該是 /port_a/mavlink_sink and /port_a/mavlink_source, 這一點請務必去查資料。
- UDP 連結細節： 
  - A 端 udp://:16550@localhost:16551
  - B 端 udp://:16551@localhost:16550
- MAVLink 封裝庫 
  - 階段一: 直接安裝現有的mavros即可
  - 階段二: 請使用標準的 mavlink repo當作submodule, 並且加以自動產生並編譯新的MAVROS
- Docker
  - 如果可以請使用 docker-compose, 但是啟動文件請寫清楚
- 兩套MAVROS就只要單純轉發即可, 我只是要驗證通訊。

## TODO
### Phase 1: Docker 與基礎環境 (Standard MAVROS)
- [ ] **1.1 建立目錄結構**：建立 `docker/`, `config/`, `scripts/` 等資料夾。
- [ ] **1.2 撰寫 Dockerfile**：基於 `ros:jazzy`，安裝 `mavros` 與 `pymavlink`。
- [ ] **1.3 撰寫 MAVROS 設定檔**：設定 `port_a` (16550) 與 `port_b` (16551) 的 UDP 對接。
- [ ] **1.4 撰寫 docker-compose.yml**：定義 `mavros_a` 與 `mavros_b` 服務並設定 namespace。

### Phase 2: Python 測試程式實作
- [ ] **2.1 實作 `send_packet.py`**：利用 `pymavlink` 封裝並發布至 `/port_a/uas1/mavlink_sink`。
- [ ] **2.2 實作 `receive_check.py`**：訂閱 `/port_b/uas1/mavlink_source` 並解析驗證。

### Phase 3: 自定義 MAVLink 編譯 (Advanced)
- [ ] **3.1 整合 MAVLink Submodule**：引入官方 MAVLink repo。
- [ ] **3.2 建立 Colcon Workspace**：從 Source 編譯 MAVROS 並鏈接自定義 MAVLink。
- [ ] **3.3 更新 Docker 流程**：自動化編譯與部署流程。
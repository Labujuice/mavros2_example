# MAVROS 2 Passthrough 測試專案

本專案用於驗證 ROS 2 Jazzy 環境下，兩套 MAVROS 透過 UDP 對接並使用原始 MAVLink 封包 (Passthrough) 進行通訊的功能。

## 系統架構

- **Node A**: 命名空間 `/port_a`，UDP 監聽 `16550`，傳送至 `16551`。
- **Node B**: 命名空間 `/port_b`，UDP 監聽 `16551`，傳送至 `16550`。
- **通訊路徑**: 
  `send_packet.py` -> `/port_a/mavlink_sink` -> **MAVROS A** -> (UDP) -> **MAVROS B** -> `/port_b/mavlink_source` -> `receive_check.py`

## 快速開始

### 1. 建立 Docker 映像檔
```bash
docker build -t mavros-jazzy:latest -f docker/Dockerfile .
```

### 2. 啟動 MAVROS 服務
本專案提供啟動腳本，一鍵啟動兩套 MAVROS 並掛載設定與腳本：
```bash
./scripts/startup.sh
```
*注意：腳本會使用 `network_mode: host` 以確保兩台容器間的 UDP 通訊順暢。*

## 通訊測試步驟

本測試將模擬從 Port A 發送一個 MAVLink `STATUSTEXT` 封包，並在 Port B 攔截並解析。

### 第一步：啟動接收端 (Node B)
打開一個終端機，執行接收腳本：
```bash
docker exec -it mavros_b bash -c "source /opt/ros/jazzy/setup.bash && python3 /scripts/receive_check.py"
```

### 第二步：啟動發送端 (Node A)
打開另一個終端機，執行發送腳本：
```bash
docker exec -it mavros_a bash -c "source /opt/ros/jazzy/setup.bash && python3 /scripts/send_packet.py"
```

### 第三步：驗證結果
若通訊正常，接收端 (Node B) 的終端機應會顯示如下資訊：
```text
[INFO] [mavlink_receiver]: RECEIVE [STATUSTEXT]: Hello from Port A! 1714212345 (Severity: 0)
```

## 輔助調試工具

### 觀察原始 ROS 2 Topic
您可以使用 ROS 2 標準指令觀察原始的 MAVLink 訊息流：

```bash
# 觀察 Port B 收到的原始 MAVLink 封包 (由 MAVROS B Router 發布)
docker exec -it mavros_b bash -c "source /opt/ros/jazzy/setup.bash && ros2 topic echo /port_b/mavlink_source"

# 觀察 Port A 發出的原始 MAVLink 封包 (注入到 MAVROS A Router)
docker exec -it mavros_a bash -c "source /opt/ros/jazzy/setup.bash && ros2 topic echo /port_a/mavlink_sink"
```

### 觀察 MAVLink 解析後的訊息 (若插件有啟用)
如果通訊正常且 MAVROS 插件正確解析了 MAVLink 封包，您也可以直接觀察高階主題：
```bash
# 觀察 MAVROS 自動解析後的文字訊息
docker exec -it mavros_b bash -c "source /opt/ros/jazzy/setup.bash && ros2 topic echo /port_b/statustext/recv"
```

## 目錄結構
- `docker/`: 包含 Dockerfile 與容器入口腳本。
- `config/`: MAVROS 的 YAML 參數設定檔。
- `scripts/`: Python 測試腳本（發送與接收）。
- `mission.md`: 專案目標與開發進度表。

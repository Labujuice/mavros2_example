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


## TODO
**請gemini breakdown**
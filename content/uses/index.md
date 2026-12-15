---
title: "装备"
description: "phenix3443 的软硬件装备清单：工作与开发主机、家庭实验室网络与树莓派集群、测试手机、人体工学外设、影音阅读设备与摄影器材。"
layout: single
reward: false
comment: true
show_lastmod: false
reading_time: false
---

受 [uses.tech](https://uses.tech/) 启发，这里记录我日常工作、生活与摄影中用到的硬件设备、外设和工具链。清单会随设备更新持续维护。

想直观查看这些设备摆在书房里的实际比例与布线，可以直接打开 [3D 交互装备书房](https://panghuli-studio.github.io/uses-3d-room/)（含真机 GLB 与纯程序化两个版本），搭建过程见[《搭一间 3D 装备书房》](/posts/uses-3d-room/)。

## 工作与开发装备

### 电脑、主机与家庭实验室

| 设备 | 核心配置 | 系统与主要用途 |
| --- | --- | --- |
| **MacBook Pro（M4 Pro）** | 14 核 M4 Pro · 48 GB 统一内存 · 2 TB SSD | macOS，主力移动开发机，日常编码、架构设计与远程运维 |
| **Mac mini（M4 Pro）** | 12 核 M4 Pro（8 性能核 + 4 能效核）· 24 GB 内存 · 内置 500 GB + 外置 7 TB NVMe | macOS + Lima 虚拟机，家庭生产 K3s 集群宿主机 |
| **Intel NUC 10** | NUC10i7FNH · Intel Core i7-10710U（6 核 12 线程）· 海盗船 32 GB DDR4 2666 · Samsung 970 EVO Plus 1 TB | Ubuntu LTS，监控探针、指标采集与常驻 Linux 服务 |
| **零刻 EQ12** | Intel N100（4 核 4 线程）· 16 GB 内存 · Samsung 970 EVO Plus 1 TB · 双 Intel I225-V 网口 | Windows 11，低功耗迷你主机与 Windows CI 构建节点 |
| **Mac mini（2018 Intel）** | Intel Core i7-8700B（6 核 12 线程）· 32 GB 内存 · 1 TB SSD | macOS，辅助构建机与 macOS CI Runner |
| **Raspberry Pi 4B × 11 + Pi 5 × 1** | 均配备 8 GB 内存，装入 3D 打印 12 槽开放式可抽拉刀片架 | ARM64 边缘实验集群、网络代理与硬件测试节点 |

### 网络与机柜

- **华为 FutureMatrix S1730S-L16PR-A**：16 口千兆 PoE+ 无风扇 1U 交换机，负责 12 台树莓派、三台迷你主机与路由器上联的有线汇聚
- **华为路由 BE3 Pro**：Wi-Fi 7 无线路由器，作为局域网路由与无线接入点
- **6U 小型网络机柜**：集中收纳交换机、3D 打印树莓派抽拉架与迷你主机群

### 手机与移动测试设备

用于日常通讯以及 iOS、Android 和跨端 Web 的真机联调测试：

- **Apple**：**iPhone 18 Pro**（256 GB · 黑色）· **iPhone 17 Pro**（512 GB · 蓝色）· **iPhone 15 Pro**（512 GB · 蓝色钛金属）· **iPhone X**（深空灰）
- **华为**：**Mate 80 Pro**（黑色）· **Mate 40 Pro**（亮黑色）
- **三星**：**Samsung Galaxy S26**（紫色）

### 桌面与人体工学外设

长时间对着屏幕写代码，外设的选型几乎全部偏向人体工学与减负。

- **显示器与支架**
  - **Dell U4320Q**（43 英寸 4K）+ **Dell U3219Q**（32 英寸 4K 竖屏）+ **Dell U2725QE × 2**（27 英寸 4K）：多屏 4K 搭配 Type-C 一线通
  - **爱格升（Ergotron）45-509-224 显示器支架** + **LX 支臂延长件**：腾空桌面空间，方便随时调节高度和倾角
- **键盘**
  - **Kinesis Advantage** · **Kinesis Advantage 2**（红轴）· **Kinesis Advantage360**：分体凹面人体工学主力键盘，久打不累腕
  - **HHKB Professional 2 Type-S**（白色与黑色两把，改 Dual Mode Controller 双模主控）· **HHKB Professional BT**：静电容便携与主力替代，配亚克力防尘罩
  - **微软通用折叠键盘**：展开平放桌面或随身应急输入
- **鼠标**
  - **Logitech MX Master 3**：桌面主力办公鼠
  - **Logitech MX Anywhere 3**：外出便携鼠
- **桌椅、收纳与供电**
  - **乐歌（Loctek）E4 升降电脑桌** + **西昊（Sihoo）Doro C300 人体工学椅**（配菠萝斑马坐垫）：坐站交替办公
  - **宜家（IKEA）SKÅDIS 白色洞洞板（双联）**：墙面收纳闲置键盘、耳机、音箱与游戏配件
  - **绿联闪充湃 200W 桌面充电站（CD271）** · **德力西 12 位立式 USB-C 排插** · **Anker 737 120W 氮化镓充电套装** · **倍思 65W 氮化镓充电器** · **飞利浦 Type-C 扩展坞**

### 开发与 AI 工具链

- **编辑器与终端**：VS Code（重度使用 Remote SSH 远程开发）、Git、tmux
- **AI 编程助手**：Claude Code、Codex、Antigravity，用于日常开发、源码分析、代码审查与多 Agent 自动化协作
- **基础设施与自动化**：
  - 容器与编排：Kubernetes（K3s）、Lima、LXD
  - 配置与交付：Ansible、Flux CD（GitOps）、GitHub Actions 自托管 Runner
  - 组网与边缘：Tailscale 网格组网、Cloudflare（Workers、D1、Tunnel）

## 影音、阅读与生活

- **耳机与音箱**
  - **Sony WH-1000XM4**：主力头戴降噪耳机，专注写代码与差旅必备
  - **Apple AirPods Pro（第 3 代）** · **AirPods（第 3 代）**：日常通勤与会议沟通
  - **B&O Beosound A1 Gen 2**（氧气黑限量版 & 银色）：桌面与居家蓝牙音箱
  - **Creative Sound Blaster X4** & **跳羚 K1 外置声卡**：桌面音频输出与声场扩展
- **平板与阅读**
  - **iPad Air（第 2 代）**：日常浏览与轻量阅读
  - **Kindle Oasis 2（32 GB）** · **Kindle Paperwhite**：纯文字长读设备
- **娱乐与健身**
  - **Nintendo Switch（日版）+ 健身环大冒险**：居家有氧放松

## 摄影装备

- **相机机身**
  - **Sony A7M3（Alpha 7 III）**：主力全画幅微单
  - **Sony 黑卡 3（RX100 III）**：随身便携卡片机
- **镜头（Sony FE 卡口）**
  - **FE 16-35mm F2.8 GM**：风光与广角主力
  - **FE 24-70mm F4 OSS**：轻便挂机变焦
  - **FE 24-105mm F4 G OSS**：旅拍全能挂机头
  - **FE 85mm F1.4 GM**：人像定焦
  - **FE 100-400mm F4.5-5.6 GM OSS**：长焦与远景拍摄
- **三脚架**
  - **曼富图（Manfrotto）Befree Live 碳纤维三脚架**：外出便携承重
  - **PGYTECH 螳螂三脚架**：桌面与轻量手持支架
- **防潮设备**
  - **万德福电子防潮箱** · **台湾爱保电子防潮箱**

---

如果你对其中的某款外设、键盘手感或摄影器材感兴趣，欢迎去 [留言板](/guestbook/) 或直接在下方评论交流。

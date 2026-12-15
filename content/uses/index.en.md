---
title: "Uses"
description: "phenix3443's gear list: work & development machines, home-lab networking and Raspberry Pi cluster, test smartphones, ergonomic peripherals, audio & reading gear, and photography kit."
layout: single
reward: false
comment: true
show_lastmod: false
reading_time: false
---

Inspired by [uses.tech](https://uses.tech/), this page documents the computers, home-lab hardware, test phones, ergonomic peripherals, audio/reading gear, photography kit, and developer tools I rely on.

To explore how these devices fit together in space, open the interactive [3D Equipment Study Room](https://panghuli-studio.github.io/uses-3d-room/) (with both the real-GLB and procedural builds).

## Work & Development

### Computers, Hosts & Home Lab

| Device | Specs | OS & Role |
| --- | --- | --- |
| **MacBook Pro (M4 Pro)** | 14-core M4 Pro · 48 GB Unified Memory · 2 TB SSD | macOS, primary mobile workstation for daily coding, architecture design, and remote ops |
| **Mac mini (M4 Pro)** | 12-core M4 Pro (8P + 4E) · 24 GB RAM · 500 GB internal + 7 TB external NVMe | macOS + Lima VM hosting the production home K3s cluster |
| **Intel NUC 10** | NUC10i7FNH · Intel Core i7-10710U (6C/12T) · Corsair 32 GB DDR4-2666 · Samsung 970 EVO Plus 1 TB | Ubuntu LTS running monitoring probes, metrics exporters, and persistent Linux services |
| **Beelink EQ12** | Intel N100 (4C/4T) · 16 GB RAM · Samsung 970 EVO Plus 1 TB · Dual Intel I225-V NICs | Windows 11 low-power mini PC and Windows CI runner |
| **Mac mini (2018 Intel)** | Intel Core i7-8700B (6C/12T) · 32 GB RAM · 1 TB SSD | macOS secondary build host and macOS CI runner |
| **Raspberry Pi 4B × 11 + Pi 5 × 1** | 8 GB RAM each, mounted in an open 3D-printed 12-bay pull-out blade rack | ARM64 edge experiment cluster, proxy nodes, and hardware testing |

### Networking & Rack

- **Huawei FutureMatrix S1730S-L16PR-A**: 16-port Gigabit PoE+ fanless 1U switch aggregating all 12 Raspberry Pis, 3 mini PCs, and router uplink
- **Huawei Router BE3 Pro**: Wi-Fi 7 router and wireless access point
- **6U Compact Network Cabinet**: Houses the switch, 3D-printed Raspberry Pi blade rack, and stacked mini PCs

### Smartphones & Mobile Test Devices

Used for daily drivers as well as real-device iOS, Android, and cross-platform web testing:

- **Apple**: **iPhone 18 Pro** (256 GB · Black) · **iPhone 17 Pro** (512 GB · Blue) · **iPhone 15 Pro** (512 GB · Blue Titanium) · **iPhone X** (Space Gray)
- **Huawei**: **Mate 80 Pro** (Black) · **Mate 40 Pro** (Gloss Black)
- **Samsung**: **Samsung Galaxy S26** (Violet)

### Desk & Ergonomic Peripherals

Most of my desk choices optimize for long coding sessions and wrist/neck comfort.

- **Monitors & Mounts**
  - **Dell U4320Q** (43" 4K) + **Dell U3219Q** (32" 4K vertical) + **Dell U2725QE × 2** (27" 4K): Multi-4K workspace with USB-C single-cable connectivity
  - **Ergotron 45-509-224 Monitor Arm** + **LX Extension Arm**: Keeps the desk clear and adjusts height effortlessly
- **Keyboards**
  - **Kinesis Advantage** · **Kinesis Advantage 2** (Cherry MX Red) · **Kinesis Advantage360**: Contoured split ergonomic daily drivers
  - **HHKB Professional 2 Type-S** (White & Black, modded with Dual Mode Controller) · **HHKB Professional BT**: Compact Topre favorites with acrylic dust cover
  - **Microsoft Universal Foldable Keyboard**: Unfolded on desk or packed as an ultralight travel backup
- **Mice**
  - **Logitech MX Master 3**: Main desktop mouse
  - **Logitech MX Anywhere 3**: Portable travel mouse
- **Desk, Seating, Storage & Power**
  - **Loctek E4 Standing Desk** + **Sihoo Doro C300 Ergonomic Chair** (with Pineapple Zebra Cushion): Alternating between sitting and standing
  - **IKEA SKÅDIS White Pegboard (Dual Panel)**: Wall storage for spare keyboards, headphones, speakers, and gaming accessories
  - **UGREEN Nexode 200W Desktop Charger (CD271)** · **Delixi 12-Outlet Vertical USB-C Power Tower** · **Anker 737 120W GaN Charger Kit** · **Baseus 65W GaN Charger** · **Philips USB-C Hub**

### Development & AI Toolchain

- **Editor & Terminal**: VS Code (heavily using Remote SSH), Git, tmux
- **AI Coding Assistants**: Claude Code, Codex, and Antigravity for daily coding, source code analysis, code review, and multi-agent automation
- **Infrastructure & Automation**:
  - Containers & Orchestration: Kubernetes (K3s), Lima, LXD
  - Provisioning & Delivery: Ansible, Flux CD (GitOps), self-hosted GitHub Actions runners
  - Networking & Edge: Tailscale mesh VPN, Cloudflare (Workers, D1, Tunnel)

## Audio, Reading & Lifestyle

- **Headphones, Speakers & DACs**
  - **Sony WH-1000XM4**: Go-to over-ear ANC headphones for deep work and travel
  - **Apple AirPods Pro (3rd gen)** · **AirPods (3rd gen)**: Daily commute and calls
  - **B&O Beosound A1 Gen 2** (Black Anthracite Limited Edition & Silver): Compact Bluetooth speakers
  - **Creative Sound Blaster X4** & **Jump-K1 USB DAC**: External desktop audio interfaces
- **Tablets & E-Readers**
  - **iPad Air (2nd gen)**: Casual browsing and light reading
  - **Kindle Oasis 2 (32 GB)** · **Kindle Paperwhite**: Distraction-free long-form reading
- **Gaming & Fitness**
  - **Nintendo Switch (JP) + Ring Fit Adventure**: Indoor cardio between coding blocks

## Photography Gear

- **Cameras**
  - **Sony A7M3 (Alpha 7 III)**: Primary full-frame mirrorless body
  - **Sony RX100 III**: Pocketable everyday compact camera
- **Lenses (Sony FE Mount)**
  - **FE 16-35mm F2.8 GM**: Wide-angle and landscape workhorse
  - **FE 24-70mm F4 OSS**: Lightweight standard zoom
  - **FE 24-105mm F4 G OSS**: All-around travel zoom
  - **FE 85mm F1.4 GM**: Portrait prime
  - **FE 100-400mm F4.5-5.6 GM OSS**: Telephoto zoom
- **Tripods**
  - **Manfrotto Befree Live Carbon Fiber Tripod**: Portable travel tripod
  - **PGYTECH MantisPod**: Tabletop and handheld mini tripod
- **Dry Cabinets**
  - **Wonderful Electronic Dry Cabinet** · **Aipo Electronic Dry Cabinet**

---

Feel free to drop a note in the [Guestbook](/en/guestbook/) or comment below if you want to compare ergonomic keyboards, desk setups, or photography gear.

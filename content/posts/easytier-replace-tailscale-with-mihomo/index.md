---
title: "用 EasyTier 替换 Tailscale：单栈 IPv6 组网与 Mihomo 协同实践"
description: "针对 Tailscale 难以按单条中继链路走自有代理、以及直连与中继不按线路质量切换两个实际问题，记录从 Tailscale、原生 WireGuard 最终迁到自建单栈 IPv6 EasyTier，并与 Mihomo 透明代理按“一进一出两个路口”解耦共存的实践。"
slug: easytier-replace-tailscale-with-mihomo
date: 2026-12-19T12:00:00+08:00
draft: false
capitalize_titles: false
comment: false
toc: true
reward: false
math: false
categories: [网络]
tags: ["easytier", "tailscale", "wireguard", "mihomo", "ipv6", "networking"]
---

手头几台长期在线的机器横跨国内与海外：家里有常驻的 macOS 与 Linux 主机，随身带着一台 MacBook，海外放着两台公网 VPS，上面还跑着一套单栈 IPv6 的 k3s 集群。早些年这套机器全靠 Tailscale 互联，日常 SSH 和监控采集都省事，但在长期跨境使用里暴露出两个硬伤：一是难以按单条中继链路指定经由自有代理转发，二是直连与中继切换存在缺陷，无法按真实线路质量自动切换。

为了解决这两个问题，我们先试着基于原生 WireGuard 搭了一套并行管理网，做完多轮跨机实测后又把技术选型转向了 EasyTier，最终建成自托管的单栈 IPv6 骨干网。现在各节点之间无论直连还是中继，外层都经物理网卡直出 UDP，与本机常驻的 Mihomo 透明代理（TUN 模式）形成并排邻居关系。下面依次记录选型演进、单栈 IPv6 与双公网引导架构、与 Mihomo 在“一进一出两个路口”上的配合方式，以及部署核验方法。

<!--more-->

## 为什么从 Tailscale、原生 WireGuard 最终选到 EasyTier

换掉 Tailscale 的直接动因，是跨境多机互联中反复撞上的两个实际问题。第一个问题是中继代理粒度太粗：Tailscale 虽然支持通过 `derpMap` 自建 DERP 中继，也能给守护进程设全局代理，但代理设置作用于整个守护进程。想把跨境中继精准接到自有代理时，我们在 Mihomo 里加了按地区拆分的 DERP 规则、给本机回环代理签发 HTTPS 证书让守护进程绕行，甚至试过在 Mihomo 内置 Tailscale 出站套多跳代理，配置越叠越厚却仍受限于守护进程的黑盒调度。

第二个问题是 Tailscale 在直连与中继切换上的缺陷，它缺少按线路质量切换路径的机制。在跨境网络环境下，P2P 直连“能握手通包”和“链路质量可用”往往是两回事：晚高峰运营商国际出口丢包飙升时，只要直连还勉强通着，即便自建了延迟更低的 DERP 中继，连接仍会死守在劣质直连上，延迟抖动与丢包居高不下，直到链路中断才肯切往中继，日常 SSH 操作和文件同步经常卡顿。

最初我们顺理成章地先选了原生 WireGuard：租一台独立中继云主机，在客户端侧把中继端口指向本地代理转发 UDP，第一个问题立刻迎刃而解。但在解决第二个问题时，原生 WireGuard 的静态对端模型露出了短板——它缺少内置的 NAT 打洞与动态选路能力。我们在两台主机间手写了定时探针脚本，通过连续三轮往返延迟差动态切换 `AllowedIPs`，跑通了双节点实测，但把外部探针脚本推广到跨 macOS、Linux、Windows 的多机全互联时，状态维护和丢包判定的复杂度迅速失控，最终把选型切到了自带全互联打洞与多跳中继的 EasyTier。

| 维度 | Tailscale | 原生 WireGuard（自建探针） | EasyTier（最终方案） |
| --- | --- | --- | --- |
| 中继经由代理 | 支持自建 DERP，但代理作用于整个守护进程，难以按单条中继链路精细走自有代理 | 支持把中继端口指向本地代理转发 | 支持自建中继，也兼容按对端走代理转发或物理直连 |
| 按质量切路径 | 存在切换缺陷，高丢包直连不自动切中继 | 需外部脚本轮询切换，难扩到多机全互联 | 启用 `quality_first`，结合延迟与丢包自动切换 |
| 单栈 IPv6 与 MTU | 随 Tailnet 分配，单栈 k3s 需额外调优 | 可手工配单栈与 MTU，全网维护成本高 | 原生配单栈 IPv6（`fd00:100::/64`）与精确 `1400` MTU |
| 与 Mihomo 协同 | 需维护 DERP 地域分流、代理证书与路由避让 | 需额外维护转发进程与多套路由表 | 外层 UDP 绑物理网卡绕开 TUN，内网只留一条直连规则 |

切到 EasyTier 后，我们针对多平台内核态数据面做了多轮跨机实测，并在自维护分支上补齐了两项关键能力：一是在原生延迟优先（`latency_first`）基础上增加了质量优先选路（`quality_first`），把实时延迟和丢包率同时纳入切换判断；二是让 STUN 探测与打洞套接字支持原生绑定物理网卡（`udp_bind_device`），把外层 UDP 从本机透明代理里彻底摘出来。

## 单栈 IPv6 与双公网引导：为什么最终不再套代理中继

选定 EasyTier 后，架构上经历了“先借代理中继、后简化为双公网直连”的演进。迁移初期我们曾租用一台香港云服务器当独立中继，并在 Mac 上额外拉起第二个本地代理进程把中继 UDP 转发到香港，结果既多了一层进程维护和启停竞态，又面临云厂商高额的亚洲出网流量费。随后我们实测了国内宽带经物理网卡直连海外两台自有 VPS（`us-vps` 与 `eu-vps`）的表现，确认往返延迟稳定在 `220` 至 `260` 毫秒且基本零丢包，于是直接撤掉了香港云中继和 Mac 本地转发层，把两台海外 VPS 设为双引导与中继热备——至此，全网节点之间无论直连还是中继都经物理网卡直出 UDP，完全绕开 Mihomo 代理。

![EasyTier 双公网引导与中继兜底组网拓扑：国内常驻主机与移动笔记本只作端节点，优先与海外两台公网 VPS 建立直连 P2P UDP，遇到丢包或打洞受阻时由两台海外节点自动中继兜底。](easytier-dual-bootstrap-topology.svg "两台海外公网 VPS 互为双引导与中继热备，国内端节点关闭中继转发，优先 P2P 直连")

内网地址层面，我们统一划了一段私有唯一本地地址（ULA）`fd00:100::/64`，整张覆盖网只配 IPv6 地址。开发机上往往同时跑着局域网 `192.168.x.x`、容器网段、公司 VPN 与 Mihomo 的 `198.18.0.0/16` 假地址池，使用独立的私有 IPv6 前缀后，内网路由与这些 IPv4 网段完全正交，防火墙只需在 `et0` 接口放行这一个前缀即可。同时把 EasyTier 的 `mtu` 设为 `1428`，扣除 `28` 字节加密开销后，Linux 侧 `et0` 网卡的实际 MTU 恰好落在 `1400`，直接满足单栈 IPv6 k3s 集群 Flannel VXLAN 封装后仍高于 `1280` 最小载荷的要求。下面是脱敏后的端节点核心配置：

```toml
hostname = "home-mac"
instance_name = "mesh"
ipv6 = "fd00:100::2/64"
listeners = ["udp://0.0.0.0:51828/en0"]
stun_servers = ["stun-1.example.net:3478", "stun-2.example.net:3478"]
tcp_stun_servers = []
stun_servers_v6 = []

[[peer]]
uri = "udp://203.0.113.10:51828/en0"

[[peer]]
uri = "udp://198.51.100.20:51828/en0"

[network_identity]
network_name = "lab-mesh"
network_secret = "replace-with-64-char-random-secret"

[flags]
no_tun = false
mtu = 1428
quality_first = true
latency_first = true
udp_bind_device = "en0"
bind_device = true
enable_ipv6 = false
disable_upnp = true
disable_tcp_hole_punching = true
relay_network_whitelist = "lab-mesh"
disable_relay_data = true
dev_name = "et0"
accept_dns = false
```

这份配置里有三处边界参数需要对齐。一是 `disable_relay_data = true` 只下发给国内家庭主机与移动笔记本，避免家用宽带上行被拿去做中继转发，两台海外 VPS 则设为 `false` 并互相指向对方公网地址形成热备；二是 `enable_ipv6 = false` 关闭的是外层公网传输的 IPv6 套接字，内层依然跑 `fd00:100::/64` 单栈 IPv6，避免在纯 IPv4 宽带环境里反复超时探测；三是 `accept_dns = false` 关闭 EasyTier 内置 DNS 接管，让域名解析交由公共 DNS 与本机 `/etc/hosts` 统一处理。

## 同一台机器上，EasyTier 如何与 Mihomo 和平共处

拿掉中继代理层后，同一台机器上同时运行 EasyTier 和 Mihomo 透明代理时，两套软件的关系变得非常纯粹：EasyTier 只管自家机器互连（虚拟网卡 `et0`），Mihomo 只管访问公网（TUN 接管全机上网流量），两者是并排邻居。但当你从笔记本 SSH 连向家里主机时，数据包会先后经过“进 EasyTier 之前”和“出 EasyTier 之后”两个路口，Mihomo 默认都会伸手拦截，只要把这两个路口各自配清楚，两套网络就能井水不犯河水。

![单机同时运行 EasyTier 与 Mihomo 透明代理的流量与域名分流路径：内网域名经真实 IP 过滤与置顶直连规则进入 et0，外层 UDP 绑定物理网卡绕开 TUN；公网域名照常返回 Fake-IP 进入 Mihomo 地区组与 dialer-proxy 代理链。](easytier-mihomo-traffic-split.svg "外层 UDP 绑物理网卡绕开 TUN，内网域名返回真实 AAAA 并置顶直连，与公网代理链解耦")

这两个路口对应的机制和解法非常直接，每一项都可以单独验证：

1. **路口一（进 EasyTier 之前：让 Mihomo 放行内网域名与地址）**：本机应用访问 `home-mac.inner.example.com` 时，Mihomo TUN 默认接管系统 DNS 并返回一个 `198.18.x.x` 假地址（Fake-IP），随后把连接发往公网代理组导致超时。解法是把内网域名（`*.inner.example.com`）以灰云 `AAAA` 记录托管在公共 DNS，在 Mihomo 的 `dns.fake-ip-filter` 顶部放行该后缀返回 `real-ip`，在 `dns.nameserver-policy` 指定公共 DoH 上游，同时在 `rules` 第一行把内网后缀和 `fd00:100::/64` 设为 `DIRECT` 直连，并在 Linux 排除 `et0` 网卡、在 macOS 保留该前缀走系统路由。
2. **路口二（出 EasyTier 之后：让外层 UDP 绑定物理网卡绕开 TUN）**：EasyTier 建立 P2P 直连依赖两步 UDP 探测——先向 STUN 服务器发 UDP 摸清本机公网映射 `IP:Port`，再和队友互发 UDP 探测包完成双向打洞。Mihomo 虽然支持转发 UDP，但代理节点的出口 IP 是代理服务器而非本机宽带，NAT 映射也常不固定；一旦 STUN 探测钻进 Mihomo TUN，两端交换的地址就和物理网卡对不上，P2P 直连必然失败。解法是在 EasyTier 中用 `udp_bind_device`、`bind_device = true` 以及 `listeners`/`[[peer]]` 末尾网卡名，把外层 UDP 探测与隧道全部钉死在物理网卡（`en0`/`eth0`）上直接发出。

下面是 Mihomo 侧与 EasyTier 协同所需的精简配置片段（脱敏示例）：

```yaml
dns:
  fake-ip-range: 198.18.0.1/16
  fake-ip-filter-mode: rule
  fake-ip-filter:
    - DOMAIN-SUFFIX,inner.example.com,real-ip
    - GEOSITE,private,real-ip
    - MATCH,fake-ip
  nameserver-policy:
    "+.inner.example.com":
      - https://cloudflare-dns.com/dns-query#auto

tun:
  enable: true
  auto-route: true
  auto-detect-interface: true
  strict-route: false
  exclude-interface:
    - et0

rule-providers:
  my-infra-direct:
    type: file
    behavior: classical
    path: ./rules/infra-direct.yaml

rules:
  - RULE-SET,my-infra-direct,DIRECT
  - MATCH,auto
```

对应的 `rules/infra-direct.yaml` 只需放进内网域名后缀和单栈 IPv6 网段即可：

```yaml
payload:
  - DOMAIN-SUFFIX,inner.example.com
  - IP-CIDR6,fd00:100::/64,no-resolve
```

两个路口一放一绕之后，Mihomo 仓库里的历史包袱也随之清空：原先为了绕行 Tailscale DERP 而维护的地域分流规则、本机回环 HTTPS 代理证书续期任务和守护进程豁免全都可以删掉。现在访问内网服务直接经由 `et0` 与物理网卡发出，访问公网、AI 接口或通过 `dialer-proxy` 串联的住宅代理链则照常由 Mihomo 接管，两套网络各司其职。

## macOS 部署细节与上线核验

把这套方案铺到多台 macOS 与 Linux 主机时，还有一个跨平台细节需要单独处理。当 Mac 连接的家庭或公司 Wi-Fi 只有 IPv4 地址时，尽管虚拟网卡 `et0` 已经拿到了 `fd00:100::6`，用 `dig` 也能正常查出 `AAAA` 记录，系统自带的 `getaddrinfo`、`curl` 和浏览器却会直接报域名无法解析，因为 macOS 认为本机缺少可用的全局 IPv6 服务。解决方式是在系统域装一个每 `30` 秒运行一次的轻量守护脚本，检测到 `et0` 上存在本机 `fd00:100::/64` 地址时，用 `scutil` 向动态存储 `State:/Network/Service/mesh-ipv6/IPv6` 写入可用状态，隧道退出时再自动撤销该状态，同时保留宿主原有的默认路由。

每次变更配置或新机入网后，按顺序跑完下面三条核验命令，就能确认内网连接形态、真实域名解析与 `1400` 字节 MTU 路径全部正常：

```bash
# 1. 核对对端连接形态（p2p / relay）、延迟与丢包率
sudo easytier-cli -p 127.0.0.1:15888 peer

# 2. 核对系统解析返回真实 IPv6 地址（而非 198.18.x.x Fake-IP）
dscacheutil -q host -a name home-mac.inner.example.com   # macOS
getent ahosts home-mac.inner.example.com                 # Linux

# 3. 核对 1400 字节不分片 IPv6 路径（1352 载荷 + 40 IPv6 头 + 8 ICMPv6 头）
ping -6 -M do -s 1352 -c 3 fd00:100::8
```

---
title: "用 EasyTier 替换 Tailscale：单栈 IPv6 组网与 Mihomo 协同实践"
description: "记录个人多机跨洲基础设施从 Tailscale 迁到自建单栈 IPv6 EasyTier 网状网络的动因、双公网引导与中继兜底设计，以及与 Mihomo 透明代理、Fake-IP 和 dialer-proxy 代理链解耦共存的完整配置。"
slug: easytier-replace-tailscale-with-mihomo
date: 2026-12-19T12:00:00+08:00
draft: false
capitalize_titles: false
comment: false
toc: true
reward: false
math: false
categories: [网络]
tags: ["easytier", "tailscale", "mihomo", "ipv6", "networking"]
---

手头几台长期在线的机器横跨国内与海外：家里有常驻的 macOS 与 Linux 主机，随身带着一台 MacBook，海外放着两台公网 VPS，上面还跑着一套单栈 IPv6 的 k3s 集群。早些年这套机器全靠 Tailscale 互联，日常 SSH、拉监控和跨节点通信都省事。等机器上同时铺开 Mihomo 的透明代理（TUN 模式）后，跨境中继抖动、假地址（Fake-IP）劫持和路由表互相覆盖的问题接连冒了出来。

折腾了一圈补丁之后，我们把整张内网换成了自建的单栈 IPv6 EasyTier 骨干网，把双公网引导、质量优先选路与 Mihomo 分流拆开各自独立运行。下面把替换 Tailscale 的具体动因、单栈 IPv6 与双引导拓扑、与 Mihomo 协同的三道关键配置，以及在 macOS 和 Linux 上部署时遇到的两个实操问题整理出来。

<!--more-->

## 为什么用 EasyTier 替换 Tailscale

在纯局域网或单地区环境里，Tailscale 开箱即用；一旦节点横跨国内宽带与海外机房，又要在同一台主机上常驻 Mihomo 透明代理，就会遇到四个绕不开的运维痛点。为了绕过跨境中继（DERP）拥塞，我们在 Mihomo 里先加了按地区拆分的 DERP 规则，又给本机回环代理签发了 HTTPS 证书让守护进程绕行，甚至试过在 Mihomo 内置 Tailscale 出站套多跳代理，配置越叠越厚，稍微动一下网络规则就可能把整张内网弄断。

| 维度 | 迁出前的 Tailscale 方案 | 迁入后的 EasyTier 方案 |
| --- | --- | --- |
| 控制面与中继 | 依赖官方控制面与 DERP 集群，跨境拥塞时吞吐波动大 | 无中心控制面，两台海外自有 VPS 兼任双引导与中继兜底 |
| 弱网选路 | P2P 连通即维持直连，晚高峰高丢包时需人工干预绕行 | 启用 `quality_first` 与 `latency_first`，结合延迟和丢包自动切路径 |
| 内网协议与 MTU | 随 Tailnet 分配，与单栈 IPv6 k3s 配合需额外调优参数 | 原生配置单栈 IPv6（`fd00:100::/64`）与精确 `1400` 网卡 MTU |
| 与 Mihomo 共存 | 需按平台避开默认路由、转发 MagicDNS 并维护 DERP 地域分流 | 外层 UDP 绑定物理网卡，内网只留一条真实解析与直连规则 |

把这些痛点摊开看，核心矛盾在于控制权和职责边界。Tailscale 把节点发现、NAT 打洞、中继转发与 MagicDNS 全收在黑盒守护进程里，与同样接管路由和 DNS 的 Mihomo 叠在一台机器上，两边都在抢默认路由与解析入口。换成开源、可自建引导节点且支持原生绑定物理网卡的 EasyTier 后，内网互联和公网代理终于可以各自独立维护。

## 单栈 IPv6 组网与双公网引导架构

确定迁到 EasyTier 后，第一项设计决策是把内网地址做成单栈 IPv6，统一划在私有唯一本地地址段（ULA）`fd00:100::/64` 下，整张覆盖网只配 IPv6 地址。日常开发机上往往同时跑着局域网 `192.168.x.x`、容器网段、公司 VPN 与 Mihomo 的 `198.18.0.0/16` 假地址池，独立使用一段私有 IPv6 地址后，内网路由与这些 IPv4 网段完全正交，防火墙只需在 `et0` 接口放行这一个前缀即可。同时把 EasyTier 配置中的 `mtu` 设为 `1428`，扣除 `28` 字节加密头后，Linux 侧 `et0` 网卡的实际 MTU 恰好落在 `1400`，直接满足单栈 IPv6 k3s 集群 Flannel VXLAN 封装后仍高于 `1280` 最小载荷的要求。

![EasyTier 双公网引导与中继兜底组网拓扑：国内常驻主机与移动笔记本只作端节点，优先与海外两台公网 VPS 建立直连 P2P UDP，遇到丢包或打洞受阻时由两台海外节点自动中继兜底。](easytier-dual-bootstrap-topology.svg "两台海外公网 VPS 互为双引导与中继热备，国内端节点关闭中继转发，优先 P2P 直连")

拓扑上我们用两台位于不同地区的海外公网 VPS（`us-vps` 与 `eu-vps`）组成冗余引导与中继兜底层，开放 `udp/51828` 并通过 `64` 位共享网络密钥和白名单鉴权；国内家庭主机与移动笔记本全部设置 `disable_relay_data = true`，只当端节点，避免家用宽带上行被拿去做中继转发。实测国内宽带到这两台海外节点的物理 UDP 直连都能稳定建立，往返延迟约 `220` 至 `260` 毫秒且基本零丢包；即使个别节点暂时打洞受阻，也会经另一台海外节点自动中继兜底，顺带省掉了按流量高价计费的云中继节点。下面是脱敏后的端节点核心配置：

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

配置里有三处细节值得留意。一是 `enable_ipv6 = false` 关闭的是外层公网传输的 IPv6 套接字，内层依然跑 `fd00:100::/64` 单栈 IPv6，避免在没有公网 IPv6 的宽带环境里反复超时探测；二是 `accept_dns = false` 明确关闭 EasyTier 内置 DNS 接管，让内网域名解析统一交回公共 DNS 与本机 `/etc/hosts` 兜底；三是两台海外节点只需要把 `disable_relay_data` 改成 `false`，并在配置里互相指向对方的公网地址即可形成热备。

## 核心难点：EasyTier 如何与 Mihomo 代理协同

把 EasyTier 跑起来只是前半段，真正容易翻车的是让它和本机常驻的 Mihomo 透明代理同时工作。主机打开 Mihomo TUN 接管全局流量后，两条网络会在三个位置正面相撞：EasyTier 的 STUN 探测和外层 UDP 隧道包可能被吸进 Mihomo TUN 导致打洞失败，内网域名可能被 Mihomo DNS 写成 `198.18.x.x` 假地址继而被送往公网代理，本机原有的按地区分流和 `dialer-proxy` 住宅代理链则必须保持畅通。

![单机同时运行 EasyTier 与 Mihomo 透明代理的流量与域名分流路径：内网域名经真实 IP 过滤与置顶直连规则进入 et0，外层 UDP 绑定物理网卡绕开 TUN；公网域名照常返回 Fake-IP 进入 Mihomo 地区组与 dialer-proxy 代理链。](easytier-mihomo-traffic-split.svg "外层 UDP 绑物理网卡绕开 TUN，内网域名返回真实 AAAA 并置顶直连，与公网代理链解耦")

要让这两套网络和平共处，只需守住三条清晰的分界线，每一条都对应一个可独立验证的环节：

1. **外层隧道强制绑定物理网卡**：如果放任系统按默认路由发出 STUN 探测包，探测流量会钻进 Mihomo TUN 拿到代理节点的公网映射地址，而实际打洞包又从物理网卡发出，两端 NAT 映射对不上就永远建不起 P2P 直连。把 EasyTier 的 `udp_bind_device` 与 `bind_device` 都指向物理默认网卡（如 macOS 的 `en0`、Linux 的 `eth0`），并在 `listeners` 与 `[[peer]]` 末尾带上同一网卡名，探测与外层加密 UDP 就能直接绕开 Mihomo TUN。
2. **内网域名返回真实 IPv6**：我们把所有内网节点域名（`*.inner.example.com`）以灰云方式托管在公共 DNS，只配指向 `fd00:100::/64` 的 `AAAA` 记录。在 Mihomo 配置的 `dns.fake-ip-filter` 最前面加上该内网后缀设为 `real-ip`，同时在 `dns.nameserver-policy` 为该后缀指定公共 DoH 上游。这样本机应用查 `home-mac.inner.example.com` 时拿到的直接是 `fd00:100::2`，避开假地址劫持。
3. **内网直连规则置顶并排除虚拟网卡**：在 Mihomo `rules` 第一行放上内网直连规则集，同时匹配内网域名后缀与 `IP-CIDR6,fd00:100::/64,no-resolve`，动作设为 `DIRECT`。Linux 主机在 `tun.exclude-interface` 中排除 `et0`，macOS 主机通过 `tun.inet6-route-address` 把内网前缀留给系统路由表。如此一来，访问内网服务直接经由 `et0` 发出，而访问公网、AI 接口或通过 `dialer-proxy` 串联的住宅代理（如“本机 → 地区代理组 → 住宅代理 → 目标站点”）仍然完全由 Mihomo 接管。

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

配置切换后，最直观的变化是 Mihomo 仓库瘦身了一大截。原先为了给 Tailscale 擦屁股而维护的 DERP 按地区分流、回环 HTTPS 代理证书续期任务、`tailscaled` 进程豁免以及针对特定内网节点的虚拟网卡注入代码，全都可以删掉；Mihomo 回归它最擅长的公网规则分流与多跳 `dialer-proxy` 拨号，EasyTier 专心负责节点间加密直连与质量选路。

## macOS 与 Linux 部署中的两个常见坑

把这套方案部署到多台 macOS 与 Linux 宿主机后，有两类跨平台细节最容易让人卡住。第一类出现在 macOS 上：当 Mac 连接的家庭或公司 Wi-Fi 只有 IPv4 地址时，尽管虚拟网卡 `et0` 已经拿到了 `fd00:100::6`，用 `dig` 也能正常查出 `AAAA` 记录，系统自带的 `getaddrinfo`、`curl` 和浏览器却会直接报域名无法解析，因为 macOS 认为本机缺少可用的全局 IPv6 服务。解决方式是在系统域装一个每 `30` 秒运行一次的轻量守护脚本，检测到 `et0` 上存在本机 `fd00:100::/64` 地址时，用 `scutil` 向动态存储 `State:/Network/Service/mesh-ipv6/IPv6` 写入可用状态，隧道退出时再自动撤销该状态，同时保留宿主原有的默认路由。

第二类教训来自早期对中继路径的过度设计。迁移初期我们曾租过一台香港云服务器做中继，并在 Mac 上额外拉起第二个本地代理进程把中继 UDP 包转往香港，结果既多了一层进程维护和启停竞态，又面临云厂商高额的亚洲出网流量费。后来把两台原本就常驻的海外 VPS 设为双引导与中继兜底，直接去掉了 Mac 端的本地转发脚本和香港云中继，实测国内各节点到海外依然保持直连 P2P，重启后的首包恢复速度反而更快。每次变更配置或新机入网后，按顺序跑完下面三条核验命令，就能确认内网连通性、真实域名解析与 MTU 链路全部正常：

```bash
# 1. 核对对端连接形态（p2p / relay）、延迟与丢包率
sudo easytier-cli -p 127.0.0.1:15888 peer

# 2. 核对系统解析返回真实 IPv6 地址（而非 198.18.x.x Fake-IP）
dscacheutil -q host -a name home-mac.inner.example.com   # macOS
getent ahosts home-mac.inner.example.com                 # Linux

# 3. 核对 1400 字节不分片 IPv6 路径（1352 载荷 + 40 IPv6 头 + 8 ICMPv6 头）
ping -6 -M do -s 1352 -c 3 fd00:100::8
```

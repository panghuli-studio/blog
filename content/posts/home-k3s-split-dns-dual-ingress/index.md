---
title: "家用 k3s 集群同域名境内外分流：frp 双向 TLS 与 Cloudflare for SaaS 双入口实践"
description: "家庭宽带保持路由器零入站端口时，通过分线路权威 DNS 将同一个生产域名拆向国内云服务器 frp 与海外 Cloudflare for SaaS 两条反向隧道，统一汇聚到集群 Traefik 网关，并打通海外 Let's Encrypt 证书校验回环。"
slug: home-k3s-split-dns-dual-ingress
date: 2026-12-31T15:00:00+08:00
draft: false
capitalize_titles: false
comment: false
toc: true
reward: false
math: false
categories: [网络]
tags: ["dns", "cloudflare", "frp", "caddy", "k3s", "traefik"]
---

把公开 Web 应用跑在家里的 k3s 集群上，计算和存储硬件都能复用手头的主机，难处在于怎么把同一个域名同时稳妥地开放给国内与海外访客。家庭宽带分配的是动态公网 IP，家用路由器保持零入站端口更安全；如果把域名直接迁去 Cloudflare 走反向隧道，海外访问顺畅，国内访客却经常遇上跨洋绕路和晚高峰丢包；反过来只靠一台国内轻量云服务器中转，海外请求又得绕回国内入口，还会挤占云服务器有限的公网带宽。

想让国内访客走国内云服务器、海外访客走 Cloudflare 边缘节点，两边再各自通过反向隧道连回家里的同一套集群，落地时会接连撞上两个具体阻碍。第一个阻碍在域名归属：业务域名 `example.cn` 为了按访客地区返回不同地址，权威域名解析（DNS）必须留在国内云厂商，无法整域迁入 Cloudflare 托管。第二个阻碍在证书续期：国内云服务器向 Let's Encrypt 申请证书时，海外验证节点查到的是指向 Cloudflare 的境外解析记录，HTTP-01 验证请求顺着隧道进了家里集群，国内云服务器原地收不到验证请求。

本文以线上站点 `shop.example.cn` 为例，完整搭通这套同域名双入口链路：国内流量经云服务器 `203.0.113.10` 上的 Caddy 与双向 TLS 加固的 `frp` 进集群，海外流量借辅助域名 `example.net` 开启 Cloudflare for SaaS 与 `cloudflared` 进同一个 Traefik 网关，最后在隧道里配置一条带虚拟端口标识的优先路由，把海外证书校验请求准确导回国内云服务器完成自动续期。

<!--more-->

## 同一个域名怎么同时接通国内云服务器与 Cloudflare

要把两地访客接进同一套家用集群，第一步是在权威 DNS 层按来源线路拆开公网入口，同时把两条隧道都做成“家里向外主动拨号”的反向连接。无论访客身在国内还是海外，浏览器打开的始终是 `https://shop.example.cn`，两路请求在公网边缘各自完成 TLS 握手解密后，穿过对应的长连接隧道汇入集群内的同一个 Traefik 网关，共用同一套业务容器与数据库。

![家用 k3s 集群同域名境内外分流拓扑：分线路权威 DNS 将国内请求指向国内云服务器 Caddy 与 frp 隧道，将海外请求指向 Cloudflare for SaaS 与 HTTP/2 隧道，两路流量统一汇聚到家用集群的 Traefik 网关分发](split-dns-traffic-flow.svg "分线路 DNS 在公网边缘拆开国内与海外入口，两条主动外连的反向隧道在集群 Traefik 网关重新汇合")

建连方向与访客请求方向正好相反：集群内的 `frpc` 与 `cloudflared` 两个客户端在启动后主动连向远端服务端并维持长连接，家用路由器保持零入站端口。每当家庭宽带重拨更换公网 IP，两个客户端会自动从新出口重新完成身份认证，权威 DNS 上的两条公网记录保持原状；重连窗口内的在途连接会短暂重连，家里宿主机断电或宽带中断则会同时影响两条线路。`shop.example.cn` 在国内 DNS 服务商处配置如下两条同主机名记录（缓存时间 TTL 设为 `600` 秒）：

| 解析线路 | 记录类型 | 记录值 | HTTPS 证书与解密 | 回源通道 |
| --- | --- | --- | --- | --- |
| 默认（含中国内地） | `A` | `203.0.113.10` | 国内云服务器 Caddy | `frpc` → 云服务器 `frps`（`TCP 7844`） |
| 境外 | `CNAME` | `edge.example.net` | Cloudflare 边缘节点 | `cloudflared` → Cloudflare（`HTTP/2`） |

## 国内入口：用双向 TLS 加固的 frp 把流量送回家

默认线路把国内访客引向云服务器 `203.0.113.10` 后，接下来要打通从这台云服务器回家用集群的反向通道。云服务器上的 Caddy 监听公网 `443` 端口，负责向浏览器出示证书、完成 HTTPS 握手并解开加密层，开启 `zstd` 与 `gzip` 压缩后，把解开后的明文 HTTP 请求转发给只绑定本机回环地址 `127.0.0.1:18765` 的 `frps`；家用集群里运行单副本 `frpc`，主动连向云服务器的 `TCP 7844` 端口，把 `18765` 端口收到的流量直接映射到集群网关 `traefik.kube-system.svc.cluster.local:80`。

因为家庭宽带出口 IP 会随运营商重拨变化，云服务器安全组需要对所有 IPv4 来源开放 `TCP 7844` 隧道端口。暴露在公网上的隧道端口一旦只靠静态令牌认证，长期面对全网扫描风险太高，所以我们用自建根证书（CA）为服务端和客户端分别签发了专用证书，在 `frps` 上开启强制双向 TLS 校验并叠加独立随机令牌——外部扫描器只要拿不出受信任的客户端证书，在 TLS 握手阶段就会被直接断开，连令牌校验逻辑都碰不到。云服务器 `/etc/home-lab-frps/frps.toml` 配置如下：

```toml
bindAddr = "0.0.0.0"
bindPort = 7844
proxyBindAddr = "127.0.0.1"
allowPorts = [{single = 18765}]
maxPortsPerClient = 1
auth.tokenSource.type = "file"
auth.tokenSource.file.path = "/etc/home-lab-frps/token"
transport.tls.force = true
transport.tls.certFile = "/etc/home-lab-frps/relay.crt"
transport.tls.keyFile = "/etc/home-lab-frps/relay.key"
transport.tls.trustedCaFile = "/etc/home-lab-frps/ca.crt"
```

这段服务端配置还做了两层本机收口：`proxyBindAddr = "127.0.0.1"` 把业务监听钉死在回环网卡上，配合 `allowPorts` 与 `maxPortsPerClient = 1` 限制客户端只能注册 `18765` 这一个回环端口，杜绝连接器在云服务器上意外开出其他公网端口。签发完双端证书后，根证书私钥立即销毁，集群侧凭据经加密入库后挂载进只读根文件系统的非特权 `frpc` 容器，对应的 `frpc.toml` 配置如下：

```toml
serverAddr = "203.0.113.10"
serverPort = 7844
auth.tokenSource.type = "file"
auth.tokenSource.file.path = "/credentials/token"
transport.tls.enable = true
transport.tls.serverName = "relay"
transport.tls.trustedCaFile = "/credentials/ca.crt"
transport.tls.certFile = "/credentials/client.crt"
transport.tls.keyFile = "/credentials/client.key"

[[proxies]]
name = "production-ingress"
type = "tcp"
localIP = "traefik.kube-system.svc.cluster.local"
localPort = 80
remotePort = 18765
```

## 海外入口：保留国内权威 DNS，借辅助域名接入 Cloudflare

国内通道就绪后，轮到给境外线路接上 Cloudflare 隧道，这里会正面遇上权威 DNS 归属的限制。Cloudflare 的标准域名接入要求把整套域名的权威 NS 服务器改成 Cloudflare，可一旦把 `example.cn` 迁走，国内云厂商的“默认走国内、境外走海外”分线路解析能力也跟着没了；而 Cloudflare 只有企业级套餐才提供按地区分流解析。破局办法是使用 Cloudflare for SaaS（自定义主机名），借一个原本就托管在 Cloudflare 的辅助域名 `example.net` 当跳板。

具体接入按顺序在辅助域名 `example.net` 与业务域名 `example.cn` 两处控制台完成：

1. **建立回退源隧道记录**：在 Cloudflare Zero Trust 创建通往家用集群的生产隧道，在 `example.net` 的 DNS 中新建开启橙云代理的隧道记录 `edge.example.net`。
2. **注册回退源与自定义主机名**：打开 `example.net` 的 `SSL/TLS -> 自定义主机名`，将 `edge.example.net` 设为回退源（Fallback Origin），添加 `shop.example.cn` 作为自定义主机名，并按页面提示在 `example.cn` 写入所有权验证 TXT 记录，等待主机名与边缘证书状态双双变为 `Active`。
3. **添加境外分线路别名**：回到 `example.cn` 的国内权威 DNS 控制台，仅为 `shop` 的“境外”线路添加一条指向 `edge.example.net` 的 `CNAME` 记录，默认线路继续保留国内云服务器的 `A` 记录。

这样海外访客请求 `https://shop.example.cn` 时，权威 DNS 返回别名 `edge.example.net`，流量进入 Cloudflare 边缘节点。Cloudflare 根据自定义主机名匹配并出示它为 `shop.example.cn` 自动签发的边缘证书，解密后保留原始 `Host: shop.example.cn` 请求头，通过家用集群里双副本运行的 `cloudflared`（显式指定 `--protocol http2` 走 TCP 长连接）同样送入 `traefik.kube-system.svc.cluster.local:80`。两条入口在 Traefik 完全对齐，应用路由与管理后台路径鉴权只需在集群 Ingress 层维护一份，再配合 Kubernetes `NetworkPolicy` 把 `frpc` 与 `cloudflared` 的集群内出站目标严格限制在 DNS 与 Traefik `80` 端口。

## 打通海外证书校验回环与上线核验

两条业务通道都指向 Traefik 后，最后一个容易踩坑的环节是国内云服务器 Caddy 的证书自动续期。海外侧证书由 Cloudflare 托管，国内云服务器上的 Caddy 则独立向 Let's Encrypt 申请 `shop.example.cn` 的证书（禁用 `TLS-ALPN-01`，统一走 `HTTP-01` 文件验证）。Caddy 发起申请后，Let's Encrypt 的验证服务器从海外查询 `shop.example.cn`，命中的是境外线路的 `CNAME`（`edge.example.net`），于是验证请求 `GET /.well-known/acme-challenge/<token>` 直接打到了 Cloudflare，并顺着海外隧道落进了家里的 `cloudflared`。

![海外 Let's Encrypt 证书校验回环路径：海外验证节点命中境外 CNAME 进入 Cloudflare 与家用集群 cloudflared，隧道路由优先匹配验证路径并改写虚拟端口请求头回传国内云服务器 Caddy 80 端口完成签发](acme-challenge-loopback.svg "家用集群 cloudflared 优先拦截证书验证路径，借虚拟端口请求头送回国内云服务器 80 端口还原域名")

为了让等待应答的国内 Caddy 拿到这笔请求，我们在 Cloudflare 隧道配置里把 `/.well-known/acme-challenge/*` 规则排在 `shop.example.cn` 的 Traefik 业务规则前面，由家里的 `cloudflared` 反手转回国内云服务器的 `80` 端口。这里藏着一层选路细节：家用主机出口带有按域名分流的透明代理，回源地址如果直接写 `http://shop.example.cn:80`，请求离开家里又会被导向 Cloudflare 形成死循环；改写裸 IP `http://203.0.113.10:80` 后，后续接入第二个子域名共用云服务器 `80` 端口时又需要区分在验哪个站点。因此隧道规则把回源 `httpHostHeader` 设为 `203.0.113.10:18001`（新增站点按 `18002`、`18004` 递增分配），利用请求头里的虚拟端口号充当站点标签，实际 TCP 连接始终连云服务器 `80` 端口，云服务器防火墙只开放 `80`、`443` 与 `7844` 三个端口：

```json
[
  {
    "hostname": "shop.example.cn",
    "path": "^/\\.well-known/acme-challenge/[A-Za-z0-9_-]+$",
    "service": "http://203.0.113.10:80",
    "originRequest": { "httpHostHeader": "203.0.113.10:18001" }
  },
  {
    "hostname": "shop.example.cn",
    "service": "http://traefik.kube-system.svc.cluster.local:80",
    "originRequest": {}
  },
  {
    "service": "http_status:404"
  }
]
```

国内云服务器的 `Caddyfile` 同时声明 `http://203.0.113.10` 站点块，用 `map` 指令把请求头里的 `203.0.113.10:18001` 还原成 `shop.example.cn` 后转给本机 `127.0.0.1:80`，由 Caddy 内置的 ACME 处理器直接应答验证令牌；未登记的虚拟端口和非验证路径一律返回 `404`，并在公开 HTTP 站点块上附带 `X-Shop-Acme: ecs` 响应头方便外部探测核对：

```caddyfile
{
  admin off
}

shop.example.cn {
  tls {
    issuer acme {
      dir https://acme-v02.api.letsencrypt.org/directory
      disable_tlsalpn_challenge
    }
  }
  encode zstd gzip
  reverse_proxy 127.0.0.1:18765
}

http://shop.example.cn {
  handle /.well-known/acme-challenge/* {
    header X-Shop-Acme ecs
    respond 404
  }
  handle {
    redir https://shop.example.cn{uri} 308
  }
}

http://203.0.113.10 {
  map {http.request.hostport} {challenge_host} {
    203.0.113.10:18001 shop.example.cn
    default denied
  }
  @challenge {
    path_regexp ^/\.well-known/acme-challenge/[A-Za-z0-9_-]+$
    expression `{challenge_host} != "denied"`
  }
  handle @challenge {
    reverse_proxy 127.0.0.1:80 {
      header_up Host {challenge_host}
    }
  }
  handle {
    respond 404
  }
}
```

后续再有新站点上线时，复用现成的 `frp` 与 `cloudflared` 两条隧道，按“部署集群 Traefik 路由 → 分配新虚拟端口更新云服务器 Caddy → 注册 Cloudflare 自定义主机名与隧道路由 → 写入分线路 DNS”的顺序推进即可。上线后分别从国内和海外网络执行以下三条命令，确认分线解析、双端 HTTPS 证书以及跨洋证书验证回环全部就位：

```bash
# 1. 核对国内与海外递归 DNS 返回的目标（国内应返回 203.0.113.10，海外应返回 edge.example.net 及其 Cloudflare 地址）
dig +short shop.example.cn @223.5.5.5
dig +short shop.example.cn @1.1.1.1

# 2. 分别固定国内云服务器地址与海外链路，核对双端 HTTPS 证书签发方、首页 200 与后台鉴权 401
curl -fsSI --resolve shop.example.cn:443:203.0.113.10 https://shop.example.cn/

# 3. 从海外节点请求不存在的 ACME 验证令牌，确认穿过 Cloudflare 隧道回传国内 Caddy 并带回 X-Shop-Acme: ecs 响应头
curl -i http://shop.example.cn/.well-known/acme-challenge/probe_token_check
```

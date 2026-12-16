---
title: "Google AI Pro 与 Ultra：套餐权益、额度和双账号用法"
description: "结合两份实际订阅和官方规则，对比 Google AI Pro、Ultra 5x 与 Ultra 20x 的存储、Flow 点数、Colab 和云赠金，记录开发者权益领取、双账号分工及云盘挂载的使用边界。"
slug: google-ai-pro-ultra
date: 2026-12-16T12:00:00+08:00
draft: true
capitalize_titles: false
comment: false
toc: true
reward: false
math: false
categories: [人工智能]
tags: ["google-ai", "google-one", "gemini", "google-cloud", "rclone"]
---

我现在同时保留了一份 Google AI Pro 和一份 Ultra 5x：前者处理个人事务，后者承接工作室的开发、研究和素材归档。为了安排这些权益，我核对了两个账号的订单、福利页和实际使用入口。套餐里既有聊天和编程额度，也有视频点数、云赠金与存储空间；把它们分别记账，才能看清自己实际用了什么，以及下一次续费花的钱买到了什么。

<!--more-->

> 核对日期：2026 年 12 月 16 日。本文记录个人 Google 账号订阅，并以美国地区权益页核对套餐差异；产品可用地区、订阅渠道和试用资格各有要求。

## 先确认自己买的是哪一档 Ultra

整理账号时，我先把套餐名称和订单对上。我的 Pro 是 5 TB 档，首年订单为 99.99 美元，续费价格列为 199.99 美元／年；Ultra 则是 99.99 美元／月、20 TB 的 5x 档。这些是两份实际订单的价格，购买地区、促销和订阅渠道会影响金额。下面把自己的档位与 Ultra 20x 并排列出，方便对应权益页上的名称。

| 权益                          | Pro，5 TB 档      | Ultra 5x               | Ultra 20x               |
| ----------------------------- | ----------------- | ---------------------- | ----------------------- |
| Gmail、Drive、Photos 共享存储 | 5 TB              | 20 TB                  | 30 TB                   |
| Gemini、Antigravity 使用额度  | Pro 基准          | 对应功能为 Pro 的 5 倍 | 对应功能为 Pro 的 20 倍 |
| Flow 月度点数                 | 1000              | 10000                  | 25000                   |
| Flow Music 月度点数           | 10000             | 30000                  | 30000                   |
| Colab 计算单位                | 200               | 1000                   | 2000                    |
| 开发者月度云赠金              | 10 美元           | 40 美元                | 100 美元                |
| YouTube，支持该权益的地区     | Premium Lite 个人 | Premium 家庭           | Premium 家庭            |

表中已经能看到不同产品的升级幅度：Flow Music 的两个 Ultra 档位都列三万月点，Flow 视频、云赠金和存储则继续增加。比较时要逐项对应自己常用的产品，再看价格差；单看套餐名后的倍率，很容易漏掉这些差异。数据来自 [Google AI 套餐表](https://one.google.com/about/google-ai-plans/)、[开发者权益说明](https://developers.google.com/profile/help/benefits)及 [Pro](https://support.google.com/googleone/answer/14534406?hl=en)、[Ultra](https://support.google.com/googleone/answer/16286513?hl=en) 帮助页。

## 把聊天额度、点数和云美元分开记

对上档位之后，我给额度分了几本账。Gemini 根据提示词复杂度、模型和上下文计算用量，每五小时刷新一次，同时受周上限约束；查看剩余量要进入产品自己的用量页。Antigravity 也有基础额度和额外点数设置，调用其中的第三方模型时还要检查对应模型的限制。我会先看任务能否在基础额度内完成，再决定是否启用付费点数补量。[Gemini 用量规则](https://support.google.com/gemini/answer/16275805?hl=en)、[Antigravity 套餐](https://antigravity.google/pricing/)

| 账户里的额度                 | 主要用途                   | 我查看的位置                 |
| ---------------------------- | -------------------------- | ---------------------------- |
| Gemini、Antigravity 基础额度 | 对话、研究、编程任务       | 各产品的用量页或模型选择器   |
| Flow 点数                    | 按模型和功能生成视频等内容 | Flow 账号菜单                |
| 通用 AI 点数                 | 为支持的产品增加用量       | Google One 的 AI 点数活动页  |
| Flow Music 点数              | 歌曲、音乐视频等生成       | Flow Music 账号页            |
| Colab 计算单位               | 笔记本运行中的计算资源     | Colab 资源与订阅页           |
| Google Cloud 赠金            | 合资格云服务消费           | 开发者福利页和 Cloud Billing |

视频与音乐这两本账尤其值得分开看。Flow 的订阅月点之外还有每日点数，生成一次内容扣多少取决于所选模型；Flow Music 使用自己的点数余额。图片生成也要看入口和模型：Flow 的图片功能按对应日限额运行，我曾在 Ultra 的 Flow 中生成图片并下载到 2K 原图。把这个结果限定在当时的产品入口，之后换到 Gemini 或 API 时再核对各自用量。[Flow 点数](https://support.google.com/flow/answer/16526234?hl=en)、[Flow 图片](https://support.google.com/flow/answer/16729550?hl=en)、[Flow Music 权益](https://support.google.com/googleone/answer/14534406?hl=en#zippy=%2Cuse-google-flow-music)

Colab 则适合另记实验资源。我核对账号时，Pro 显示二百计算单位，Ultra 5x 显示一千；官方为 Ultra 提供更长的后台执行与高级图形处理器（GPU）访问权限。计算单位按实际资源和运行时长消耗，安排实验时需要先看当前可分配的机器，再记录一次任务用了多少。该权益面向方案管理员，并有年龄、地区及试用订阅资格要求。[Colab 纳入 Google AI 套餐的公告](https://developers.googleblog.com/colab-is-now-part-of-your-google-ai-plan/)

## 云赠金要先领到账，再观察抵扣

计算资源另记之后，云赠金的领取和消费也比较清楚。我已经把 Pro 的首笔十美元和 Ultra 的首笔四十美元分别应用到各自的结算账号，并开启后续月份自动关联。Ultra 的赠金页同时列出四十美元开发者赠金和三百美元试用赠金，账号仍在免费试用期。这里分别记录福利卡、到账赠金和实际抵扣三种状态：资源产生用量之后，再检查账单中的抵扣记录。

领取开发者云赠金时，可以按下面的顺序核对：

1. 用订阅账号创建 [Google Developer Program 个人资料](https://developers.google.com/profile)，打开[开发者福利页](https://me.developers.google.com/benefits)。
2. 在云赠金卡片选择结算账号，并提交应用；需要后续月份自动关联时，勾选“始终使用此结算账号”。
3. 到 Cloud Billing 的赠金页确认金额和有效期，消费后再查看抵扣记录。
4. 单独记录开发者权益的首次激活日；每月赠金按这个日期的月周年发放，每笔已发放云赠金的有效期为一年。

使用这笔钱时，我会先在同一个结算账号里检查赠金适用范围、项目用量与现金余额。Google 支持将开发者赠金用于合资格的云服务、地图和模型 API；Gemini API 的预付费（Prepay）结算还可能要求先有有效的预付余额。两个订阅账号的云赠金要分别关联结算账号，官方明确禁止把它们叠到同一个结算账号。已应用的赠金也固定在所选账号内，后续调整自动关联只影响尚未应用的额度。[领取与发放规则](https://developers.google.com/profile/help/benefits)、[跨账号与 API 结算限制](https://developers.google.com/profile/help/faq)

### 云服务试用期另记到期日

我另外获得的三百美元 Google Cloud 迎新赠金有独立的试用期限，因此在这笔额度上记的是试用到期日与消耗进度。当前已经建好一台台湾节点，准备承担 WireGuard 中转和少量站点；机器基础配置已完成，中转吞吐和长期费用仍需实际观察。我保留免费试用结算，到期或额度用尽后资源会停止。以后是否转为现金付费、调整机型，再根据运行数据决定。[GCP 免费试用规则](https://docs.cloud.google.com/free/docs/free-cloud-features)

## 两个账号按产物归属分工

把云账单分开之后，日常任务也需要对应到账号。我让 Pro 保留个人邮件、照片、研究和零散生成任务，Ultra 保存工作室项目资料和制作产物。做宣传视频时，脚本、分镜、参考图片、配音、字幕、剪辑工程与成片放在同一个项目目录。即使素材由另一个账号生成，最终交付仍回到固定的归档位置，之后找源文件和成片时就有明确入口。

| 场景                       | 我采用的分工                         |
| -------------------------- | ------------------------------------ |
| 个人邮件、照片和个人研究   | Pro                                  |
| 工作室开发与项目研究       | 登录 Ultra 的开发环境                |
| 宣传视频、封面、配音与音乐 | 按任务使用对应产品，成品归档到 Ultra |
| 工作室素材和交付包         | Ultra 所有的 Drive 目录              |
| GCP 节点与云账单           | Ultra 对应项目和结算账号             |

这种分工还要落实到文件所有者。我已把一个实际项目的图片和视频归档到 Ultra，并从挂载目录回读清单、说明和一个视频，核对了校验值；完整归档仍保留本地原件。共享文件夹时要检查上传者、所有者与占用空间的账号，交付前也保留可编辑源文件。一次成功回读能证明所检查的文件一致，完整恢复则需要单独安排演练。[Drive 存储占用规则](https://support.google.com/drive/answer/6374270?hl=en)

### 大容量 Drive 用来放素材和归档

为了在不同机器上取这些文件，我在 Mac 上使用官方 Google Drive 客户端，同时接入两个账号并选择流式访问；Linux 服务器则使用 rclone，按账号分成独立用户服务。文件按需下载，上传和读写仍受网络、接口配额与缓存空间约束。数据库、容器运行数据和虚拟机磁盘留在服务器本地盘，完成后的素材和导出包再进入网盘。[官方桌面客户端](https://support.google.com/drive/answer/10838124?hl=en)、[rclone Drive 后端](https://rclone.org/drive/)

## 家庭共享与额外福利逐项核对

账号和归档位置确定之后，再考虑家庭共享会更清楚。Google One 可以共享存储和部分 AI 权益，其中 Flow、Antigravity 等产品的用量由家庭成员共同使用。Colab 和开发者高级权益则属于方案管理员；家庭成员要分别检查自己能使用的入口。家庭组还要求成员居住在同一个国家，配置 YouTube 家庭权益时也需要核对该产品自己的家庭规则。[Google One 家庭共享说明](https://support.google.com/googleone/answer/9004015?hl=en)

此外，我在核对福利页时还记录了几项需要单独检查的权益。它们有各自的设备、地区和活动条件，适合根据已有设备和使用习惯领取：

- **Google Skills**：加入 Google Cloud Innovators 后可领取每月三十五学习点数，免费标准会员也有这个入口；学习点数用于课程和实验室。[开发者权益说明](https://developers.google.com/profile/help/benefits)
- **Play Points**：我的福利页出现过黄金级升级卡，领取前需要核对 Play Points 地区、年龄和有效付款方式；这类点数用于 Google Play 的优惠与兑换。[加入条件](https://support.google.com/googleplay/answer/15776077?hl=en)
- **Google Home、Health**：先核对现有摄像头、手表等设备，以及对应权益开放地区，再决定是否启用。[Pro 权益与设备要求](https://support.google.com/googleone/answer/14534406?hl=en)

我给这些权益建了一份领取和续费记录，保留订阅价格、福利到账日期、各产品余额及已经完成的产物。续费前就拿实际使用量与下一周期价格对照：经常受限的产品再考虑增加额度，闲置的权益继续留在清单里观察。对于已经保留的双账号，先把任务、文件归属和账单对应好，后续新增工具时也沿用这份分工。

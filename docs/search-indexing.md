# Google 索引维护

站点地图入口为 `https://blog.panghuli.tech/sitemap.xml`，它引用中文与英文子站点地图。
切换域名后，在 Search Console 的 `sc-domain:panghuli.tech` 资源中验证所有权并提交此完整网址；以后由 Google 定期读取，无需每次发布重复提交。旧域名资源保留，用于观察迁移抓取和重定向。

域名切换步骤与验收见 [域名迁移](domain-migration.md)。

## 保持旧网址可用

改名分类、标签或合并分页时，在对应的 `content/<分类法>/<名称>/_index.md` 中填写 `title` 与 `aliases`，使用 Hugo 原生别名生成即时 HTML 跳转和目标规范网址。GitHub Pages 上的这种跳转不是 HTTP 301。

只把旧网址指向同一主题或合并后的列表。已删除且没有明确替代内容的网址保留真实 404；不要统一跳转首页，也不要为消除报告而把不存在的网页返回 200。
别名不应出现在站点地图中。`tests/test_seo.py` 验证旧网址生成、跳转、目标存在和站点地图排除。

## 未完成文章

正文为空、尚未完成的占位文章保留原地址访问，在 front matter 设置：

```yaml
robots: "noindex, follow"
sitemap:
  disable: true
```

补齐文章后一起移除这两项，并更新对应回归测试，再通过网址检查请求编入索引。
不要在 robots.txt 屏蔽这些文章，否则 Google 无法读取 `noindex`。

## 2026-12-15 排查记录

- Search Console 报告更新时间为 2026-12-11：404 为 4，重定向为 2，已抓取未收录为 78。
- 78 个示例中有 36 篇文章、11 个 XML 订阅源，其余 31 个为列表或分类法页面。
- 当日逐一 GET 复测：78 个示例中 59 个返回 200，19 个返回 404；36 篇文章全部返回 200，并包含自指规范网址和允许索引的标记。
- 11 月 27 日提交 `b548c5e` 统一分类与标签，未补充旧地址别名；例如 `share` → `file-sharing`、`brew` → `homebrew`。本次对有明确对应主题的旧地址增加别名。
- `/posts/brew/`、两个 Optimism Submitter 页面正文为空；`/posts/understanding-plonk/` 只有来源链接和 `Content.` 占位。上述四页暂时排除索引与站点地图；这不能证明其余文章未收录的原因。
- Google 对 `/posts/ethereum/zksnark/` 的实时测试显示“网址可编入 Google 索引”，重新收录请求已获确认。实际收录仍由 Google 决定。
- 根站点地图与中文子站点地图已提交。中文子地图最初显示“无法抓取”，稍后复核显示“成功”，发现 497 个网址；根索引仍显示“无法抓取”。总索引的 Google 实时网址测试可访问，本机普通及 Googlebot 用户代理的 HTTP 检查均返回 200。不能把根索引的问题视为已解决，也不能以初始状态断定持续拦截。
- Cloudflare 采样日志记录：2026-12-15 13:18:15（Asia/Shanghai），来自 Google LLC 网络且被识别为已验证搜索引擎爬虫的 Googlebot 对 `/zh-cn/sitemap.xml` 发起 GET；该请求显示“未缓解”。此证据只排除这次请求被 Cloudflare 质询或拦截，不能证明 Google 已解析站点地图或所有请求均正常。未修改线上防火墙配置。
- `/categories` 和 `/posts/openresty-starter` 自动补尾部斜杠属于正常地址规范化。
- `/cdn-cgi/l/email-protection` 为 Cloudflare 邮箱保护地址，当前 404 且带 `noindex, nofollow`，无需恢复成文章。
- 订阅源无需作为搜索结果收录。未重新输出已停用的旧分类订阅源。

## 跨平台图片路径检查

Mac 的常见文件系统不区分大小写，但 GitHub Actions 和线上主机区分。图片检查逐段比对实际目录项名称，避免本地将错误大小写的引用误判为有效。2026-12-15 的远端检查发现 `Bedrock-components.png`、`ZKEVM-compatibility.png`、`ZKEVM-model.png` 与仓库小写文件名不符；本次修正源引用，并移除对应缺失文件基线。

## 发布后核验

1. 复测新增别名能跳到正确目标，目标返回 200，规范网址正确。
2. 检查四篇占位文章仍可访问，带 `noindex, follow`，且不再出现在中文站点地图。
3. 查看 Search Console 站点地图的实际读取状态；“已成功提交”不等于“已成功抓取”。
4. 对需要收录且正文完整的重要文章运行实时检查，再请求编入索引。不要对正常重定向、订阅源、Cloudflare 辅助地址或占位文章请求收录。
5. 观察后续抓取与索引结果。未收录原因无法由 Google 报告和当前网站响应确定时，保留待查结论，不承诺全部收录。

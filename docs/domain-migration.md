# 域名迁移

目标主站为 `https://blog.panghuli.tech/`，旧站 `https://blog.panghuli.cn/` 保留逐路径 HTTP 301 跳转。文章路径、语言路径与评论的 `pathname` 映射保持原样。

## 切换前

- 本地通过 `make check`、`npm test` 与 `node --test workers/visitor-stats/test/index.test.mjs`。Hugo 使用 `.hugo-version` 固定的版本。
- 核对 Cloudflare 的 `panghuli.tech` 区域处于 active 状态，证书覆盖新主机名，回源设置适用于 GitHub Pages。
- 核对 Pages 当前自定义域名、两个区域的 DNS、Worker 路由和旧域名跳转规则，保存回退所需配置。对外发布前取得确认。

## 线上切换

1. 发布已验证的新域名配置到 `main`，等待 Pages 构建成功。
2. 将 `panghuli-studio/blog` 的 Pages 自定义域名改成 `blog.panghuli.tech`。本仓库通过 Actions 发布，根目录 `CNAME` 仅记录目标域名，实际绑定由 Pages API 或设置页维护。
3. 在 `panghuli.tech` 创建 `blog` CNAME，目标为 `panghuli-studio.github.io`。先使用仅 DNS 模式，分别确认公共解析与 GitHub Pages 域名诊断通过，再启用 Cloudflare 代理并验证最终 HTTPS 链路。保持区域的严格回源校验；按 Cloudflare 官方规则，源站证书须匹配请求主机名或回源目标主机名，以严格模式下的实际 200 响应确认互通。GitHub 直连新域名的证书状态单独记录。若需要重新触发其签发，应在 GitHub 解析诊断通过后，按官方排障步骤移除并重新保存自定义域名。
4. 从 `workers/visitor-stats/wrangler.toml` 发布统计 Worker，将路由和 `ALLOWED_HOST` 切到新域名。保留现有 D1 绑定与 `HASH_SALT` secret；更换盐值会改变独立访客去重结果。先核对 secret 存在，仅部署配置与代码，不重建数据库。
5. 验证新站及统计接口后，将旧区域中仅匹配 `blog.panghuli.cn` 的 HTTP 转 HTTPS 规则替换为下方跨域规则，保留其他规则。保留旧域名代理解析供跳转使用。
6. 核对新区域已开启 HTTP 转 HTTPS；已有区域级配置时复用现有设置，验证路径和查询参数保留。

旧域名 Cloudflare 单条重定向规则：

```json
{
  "action": "redirect",
  "description": "blog.panghuli.cn to blog.panghuli.tech",
  "enabled": true,
  "expression": "(http.host eq \"blog.panghuli.cn\")",
  "action_parameters": {
    "from_value": {
      "status_code": 301,
      "preserve_query_string": true,
      "target_url": {
        "expression": "concat(\"https://blog.panghuli.tech\", http.request.uri.path)"
      }
    }
  }
}
```

## 验收与回退

- 新站首页、中文文章、英文文章、`robots.txt`、`sitemap.xml`、`zh-cn/sitemap.xml`、`en/sitemap.xml` 与 `index.xml` 返回 200；canonical、语言链接、站点地图与订阅源指向新域名。
- 旧站的 HTTP 与 HTTPS 请求直接返回 301，`Location` 使用新域名并保留路径和查询参数。检查首页、文章、英文路径与订阅源，跟随后最终返回 200。
- 新域名 `/api/visitor-stats` 返回 JSON；浏览器来源为新域名的 POST 能正常计数，历史总数保留。Giscus 仍按原路径加载已有讨论。
- 新站正常后，在 Search Console 验证新域名、提交新站点地图，并按可用权限提交地址更改。提交成功与实际抓取、索引完成分别记录。
- 切换异常时，将 Pages 自定义域名与代码恢复到旧域名，恢复旧域名 HTTPS 跳转与统计路由，移除本次新增的跨域跳转。核对旧站返回 200 后，再清理本次新增且不再使用的新域名记录。

## 官方依据

- [GitHub Pages 自定义域名设置](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)
- [Cloudflare 跨域重定向示例](https://developers.cloudflare.com/rules/url-forwarding/single-redirects/examples/redirect-all-requests-to-different-domain/)

- [GitHub Pages 源站证书签发与排障](https://docs.github.com/en/pages/getting-started-with-github-pages/securing-your-github-pages-site-with-https)
- [Cloudflare 严格回源证书校验条件](https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/full-strict/)

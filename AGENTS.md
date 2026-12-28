# 项目说明

这是使用 FixIt 的 Hugo 中文技术博客。开发、检查和 GitHub Pages 发布流程见 `README.md`。

- 默认配置位于 `config/_default/`，文章位于 `content/posts/`。
- 使用 Hugo 0.170.1 和 `go.mod` 固定的 FixIt 版本，保持文章 slug 和既有路径。
- `npm ci` 安装依赖；通过 `npm run dev`、`npm run build` 使用项目内的 Dart Sass，不需要全局安装。
- FixIt v1 参数采用 snake_case，遵循主题官方配置，不添加旧主题的专用模板。
- 自定义短代码位于 `layouts/shortcodes/`。
- 写完或修订文章后，交付审阅前必须对照 `docs/writing.md` 自查内容、措辞、排版与配图（含桌面 700px 与手机 375px 实际渲染检查），并在远程/worktree 环境下提供已验证返回 200 的临时公网预览链接。
- `make check` 检查脚本、文章排版、配图、中文标点、SEO 和配置；`npm test` 在本地构建站点并运行浏览器检查。交付前两项都要通过。CI 保留静态检查和构建，浏览器测试只在本地开发阶段运行。
- 主站为 `blog.panghuli.tech`；可选子域名构建通过 `--baseURL` 覆盖地址，保持生产构建环境。
- 推送到 `main` 会触发生产发布；本地验证不执行发布。


<!-- studio:governance:start -->
## Studio collaboration

- Read the repository and directory instructions before editing. Keep each PR focused and preserve unrelated changes.
- Validate affected components and report the checks and any gaps. Keep credentials, user records and private infrastructure details out of commits, logs and PRs.
- For shared changes, identify affected clients and release channels. A merge reminder requests a decision. Follow the project's release authorization and verify the published version separately.
<!-- studio:governance:end -->

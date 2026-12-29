# HTML 与交付目录

## 本期文件

每期建立独立目录，保留源附件。建议使用日期和短主题命名。

```text
本期交付/
  article.json
  article.html
  preview.html
  review.json
  assets/
    cover-wide.jpg
    cover-square.jpg
    image-01.jpg
```

审核完成并成功调用微信接口后，增加 `wechat-content.html`、`draft_payload.json`、`draft_result.json` 和 `draft_verified.json`。图片上传缓存、草稿状态和确认记录由脚本保存在 `.wechat-state.json` 与 `approval.json`。

如用户要求热点或爆款检索，补充简短的来源记录，列出文章链接、平台、发布日期、实际可核验的指标及本期采用的思路。交付包限本期文章和素材，凭据文件单独保存在用户配置位置。

## article.json

```json
{
  "title": "本期实际标题",
  "author": "sweet",
  "digest": "本期实际摘要",
  "content_html": "article.html",
  "cover": "assets/cover-wide.jpg",
  "cover_square": "assets/cover-square.jpg",
  "content_source_url": "",
  "need_open_comment": 1,
  "only_fans_can_comment": 0,
  "pic_crop_235_1": "0_0_1_1",
  "pic_crop_1_1": "0.574468_0_1_1"
}
```

示例裁剪坐标只适用于右侧为完整方形人像、总图宽高比为 2.35 比 1 的布局。按实际封面计算。两个裁剪字段均可省略，让微信按默认规则处理。

- `title`、`digest`、`content_html` 与 `cover` 必填。正文可以为纯文字，也可包含任意合理数量的图片。
- 正文图片列表直接从 HTML 的 `img src` 读取。可选 `images` 字段为按首次出现顺序列出的 `[{"path":"assets/image-01.jpg"}]`，存在时须与正文一致。
- 新稿默认署名 `sweet`，开启留言并允许所有人留言。原文链接未提供时留空。
- `stage` 在计算审核哈希前将缺失的上述三项默认值写入 `article.json`，保留显式设置。用户要求不署名时将 `author` 设为空字符串，关闭留言时将 `need_open_comment` 设为 0，仅限粉丝留言时将两个留言字段都设为 1。
- 为兼容接口，标题预检采用 UTF-8 64 字节上限，摘要采用 120 字上限，署名采用 16 字上限。超过预检上限时按实际接口约束和用户要求修订，避免直接截断用户指定的标题。

## HTML

`article.html` 是正文片段，采用内联样式。`preview.html` 可以有完整网页结构和本地预览样式。审核预览中的正文、图片顺序和封面应与待提交内容一致。

- 正文采用 `section`、`p`、`span`、`h2`、`h3`、`strong`、`em`、`blockquote`、`ul`、`ol`、`li`、`br`、`img` 等基础标签。
- 正文中的图片使用交付目录内的相对路径，以 `src` 指定。单引号、双引号和未加引号的 HTML 属性均可被脚本读取。
- 用 `display:block;width:100%;max-width:100%;height:auto` 使图片适应手机宽度。正文用适量留白、清晰字号层级和克制配色组织阅读。
- 图片可重复出现，上传时按文件内容复用。所有本地引用都应位于本期目录中。
- 上传前将正文图导出为 JPEG 或 PNG，单图小于 1 MiB。封面支持 JPEG 或 PNG，单图小于 10 MiB。脚本会检查文件头与体积。
- 避免依赖外链样式、JavaScript、SVG、表单、嵌入页面和 CSS 背景图片。图片通过普通 `img` 标签展示。
- 正文少于 20,000 字符且小于 1 MiB。过长时先调整排版和内容。
- 图像以画面可见信息为依据。人物身份、年龄、地点或拍摄时间等事实，须有用户资料或可靠来源支持。

## 审核版本

`stage` 计算 `article.json`、正文文件、全部引用图片、横版封面和可选方版封面的 SHA-256，并记录到 `review.json`。修改这些文件会改变审核版本。

`preview.html` 是派生预览文件。编辑预览后，须同步修改 `article.html` 和相关素材，并重新执行 `stage`。只有预览中展示的最终成稿才能被视为待审核版本。

## 接口流程

脚本使用 Python 3.9+ 标准库，运行环境为 macOS 或 Linux。

1. `POST /cgi-bin/stable_token`，使用 `force_refresh = false`。
2. `POST /cgi-bin/media/uploadimg` 上传正文图片，获取微信图片 URL。
3. `POST /cgi-bin/material/add_material?type=image` 上传封面，获取永久素材 ID。
4. 组装 HTML 和 `draft_payload.json`。
5. 本期首次同步调用 `draft/add`，后续审核通过的修订调用 `draft/update`。
6. 调用 `draft/get` 核对标题、摘要、正文文字、图片和封面素材 ID。

微信会将保存后的图片写成 `data-src`，并可能将上传返回地址中的 HTTP 改为 HTTPS、末尾尺寸 `/0` 改为 `/640`。核验时按微信图片资源身份和图片顺序比对。

凭据通过环境变量或 `--env-file` 提供。更换公众号时为该账号建立独立交付目录，保留各自的上传和草稿状态。

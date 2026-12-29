# wechat-oa-writer · 公众号文章创作

给 Codex 一组图片、一份素材或一个选题，就能开始写一篇微信公众号文章。你会先拿到标题、摘要、封面、正文和手机排版预览。看过当前版本并明确同意后，Codex 才将它保存到公众号草稿箱。**不会群发或公开发布。**

![以骑行选题为例，提供想法或照片，在本地审稿，确认后存入公众号草稿箱](docs/workflow.svg)

## 快速开始

在已经安装技能的 Codex 中输入 `$公众号`，选择 **公众号文章创作**。也可以直接使用技能标识。

> $gongzhonghao-paiban 用这组周末骑行照片写一篇给新手看的公众号文章。以第一次骑完 20 公里的经历开头，讲清装备、路线和补水。先给我看排版预览。

| 你可以接着说 | Codex 会做什么 |
| --- | --- |
| 把开头压到 80 字，用第三张照片做封面 | 修改原稿，重新生成预览供你审核 |
| 这篇不署名，只允许粉丝留言 | 修改本篇设置，再次交付审核 |
| 这版审核通过，推送到草稿箱 | 校验当前版本、上传素材、保存草稿并回读核对 |

新稿默认署名 `sweet`，开启留言并允许所有人留言。可以在写稿时指定其他署名或留言范围。

需要把一批头像、壁纸分成多期图文时，使用另一个独立技能 [公众号图片批量排版](https://github.com/tong0665/wechat-oa-gallery)（`$wechat-oa`）。两个技能可以同时安装。

## 安装或从备份恢复

使用 macOS 或 Linux 和 Python 3.9 及以上版本。草稿脚本仅依赖 Python 标准库，使用了 Unix 文件锁。Windows 可在 WSL 内运行，并在同一环境中使用 Codex。

可以直接把下面这段话发给另一台电脑上的 Codex。

> 请从 https://github.com/tong0665/wechat-oa-writer 安装「公众号文章创作」技能，保留调用标识 $gongzhonghao-paiban。安装后运行离线测试，不连接微信。

手动安装时，先[下载 ZIP](https://github.com/tong0665/wechat-oa-writer/archive/refs/heads/main.zip) 并解压，在含有 `install.py` 的目录运行 `python3 install.py`。也可以通过 Git 安装。

```bash
git clone https://github.com/tong0665/wechat-oa-writer.git
cd wechat-oa-writer
python3 install.py
```

安装脚本只复制技能所需的 4 个文件，默认位置为 `~/.codex/skills/gongzhonghao-paiban`。设置了 `CODEX_HOME` 时使用该目录下的 `skills/gongzhonghao-paiban`。已有安装会被保留。需要更新时，先把旧版备份到技能目录外，再运行安装命令。安装后打开 Codex 新会话。

## 审稿与草稿同步

1. **本地审稿**。打开交付目录的 `preview.html` 检查封面、正文和配图。正文片段在 `article.html`，署名与留言设置见 `review.json`。本地制作和审核无需微信凭据。
2. **配置公众号**。需要保存草稿时，在仓库外的文章项目根目录创建 `.env`，按 [.env.example](.env.example) 填写 `WECHAT_APP_ID` 和 `WECHAT_APP_SECRET`。也可设置这两个环境变量。密钥只保存在本机，请勿发到聊天或提交到 GitHub。
3. **确认并核对**。明确同意当前版本后，技能才会调用微信接口。成功后检查 `draft_result.json` 中的 `verified` 是否为 `true`。修改文章后需要重新审核。保留原交付目录，以便更新同一篇草稿。

使用的公众号需有素材和草稿接口权限。微信返回 `40164` 时，请核对公众号后台 IP 白名单。详细文件格式和接口流程见[交付说明](references/delivery.md)。

## 离线测试

在仓库根目录运行以下命令。测试在临时目录安装技能，检查已有安装保护和本地审核版本，不访问微信。

```bash
python3 -m unittest discover -s tests -v
```

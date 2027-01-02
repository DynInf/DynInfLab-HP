# DynInf Lab

[网站](https://dyninf.github.io/) · [部署记录](https://github.com/DynInf/dyninf.github.io/actions)

## 修改网页

调整首页栏目顺序时，只需在 [profile.html](content/profile.html) 的 `<nav>` 内移动整行链接。正文会按链接顺序排列。每个栏目保留一次，保持 href 不变。

在下表打开文件，点击铅笔编辑，提交到 main。GitHub Actions 会生成首页和四个二级页面、检查链接并发布。请保留原有的 id、class 和 data 属性。复制同类条目时更新日期和链接。

| 栏目 | 编辑位置 |
| --- | --- |
| 个人简介、研究室介绍、首页目录 | [profile.html](content/profile.html) |
| News（首页取前五条） | [news.html](content/news.html) |
| Research Topics | [research.html](content/research.html) |
| Publications（首页取最新五篇期刊论文） | [期刊](content/publications/journals.html) · [会议](content/publications/conferences.html) |
| Projects（首页与研究详情共用） | [projects.html](content/projects.html) |
| Awards | [awards.html](content/awards.html) |
| Members | [PI 简介、研究兴趣、教育与工作经历](content/members/pi.html) · [在读、往届及博士后](content/members/students.html) |
| Teaching | [teaching.html](content/teaching.html) |
| Join Us | [join.html](content/join.html) |
| 页脚 | [footer.html](content/footer.html) |
| 公开图片 | [public/images](public/images) |

只上传已获准公开的资料。图片网址使用 /images/文件名。成员成果通过期刊和会议记录中的作者姓名匹配。

## 代码与发布

- [src/app](src/app) 管理布局和样式。[src/components](src/components) 管理导航和主题。[站点配置](src/data/website.config.ts) 管理标题和导航地址。
- [scripts/build_site.py](scripts/build_site.py) 生成页面和摘要。[scripts/check_links.py](scripts/check_links.py) 检查站内链接。生成的 src/app 下的 page.tsx 和 content.html 不提交。
- [部署流程](.github/workflows/pages.yml) 负责静态导出、验证、旧地址跳转和发布。根目录保留框架配置和依赖锁文件。

本地预览使用 Python 3、Node.js 22 和 pnpm 10。在根目录执行以下命令。每次修改 content 后重新执行两个 Python 命令。

```sh
python3 -m pip install beautifulsoup4==4.12.3
pnpm install --frozen-lockfile
python3 scripts/build_site.py
python3 scripts/check_links.py
pnpm dev
```

基于 [Academic Homepage Template](https://github.com/anxndsgn/academic-homepage-template)，保留 [MIT 许可](LICENSE)。

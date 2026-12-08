# 课程资料检索与原文定位

面向复习时需要在多份讲义里查找出处的同学。关键词检索与模型辅助检索共用一个本地资料库。每条命中都带原文片段和位置，找到的段落可以收藏并添加个人笔记。

## 启动

需要 Python 3.11 或更新版本及 [uv](https://docs.astral.sh/uv/)。用下面的命令在仓库目录启动后端。

```powershell
cd backend
uv run --locked uvicorn main:app --host 127.0.0.1 --port 8765
```

打开微信开发者工具，把 `miniprogram/` 作为小程序项目导入。本地演示接口为 `http://127.0.0.1:8765`，配置集中在 `miniprogram/app.js`。游客 AppID 和 localhost 配置用于本地开发。真机或正式发布时，按所用 AppID 配置可访问的 HTTPS 域名。

启动时索引 `backend/samples/` 下的原创讲义。可将 `COURSE_MATERIALS_DIR` 指向另一个本地文件夹，重启后更新索引。支持 UTF-8 Markdown、TXT 和具有文字层的 PDF。Markdown 用独立一行的 `<!-- page -->` 划分位置，PDF 使用文件的物理页号。项目自带样例保留课程场景的术语和操作示例。

## 模型 API

需要模型辅助时，把 `backend/.env.example` 复制为 `backend/.env`，填入自己的配置。示例使用兼容 Chat Completions 的 DeepSeek API。也可填写本机兼容模型服务的基址、模型名与凭据。

```powershell
cd backend
uv run --locked --env-file .env uvicorn main:app --host 127.0.0.1 --port 8765
```

密钥只由后端读取。模型提供补充检索词，数据库提供实际命中和原文。没有模型配置或调用失败时，结果页仍可查看基础检索结果。模型请求超时可设置为 1 至 35 秒，默认 6 秒。

## 验收演示

1. 从首页打开原文资料列表，选一份讲义进入详情和原文。
2. 输入「合法域名」，打开命中的联调讲义位置，核对摘录和原文。
3. 对比「真机连不上后端」在基础与模型辅助模式下的结果。该对照使用自带样例。
4. 收藏原文、写笔记、重进核对持久化，然后删除该收藏。

后端回归和部署重启检查在 `backend/` 执行。

```powershell
uv run --locked pytest -q
uv run --locked python ../tooling/verify-deployment.py
```

页面逻辑回归在仓库根目录执行，需 Node.js 20 或更新版本。

```powershell
node --test tooling/frontend-test/catalog.test.cjs tooling/frontend-test/search.test.cjs tooling/frontend-test/favorites.test.cjs
```

## 评分证据

- [需求与功能核验清单](docs/需求与验收.md)
- [开发文档与可追溯设计](docs/开发文档.md)
- [分项测试、真实模型响应和联调记录](docs/验收记录/)
- [开发过程提交](https://github.com/zzzzsb050-tech/course-material-finder/commits/main/)

公开仓库内的示例、截图和测试使用自编内容。项目按个人主体信息查询的功能范围设计，微信正式发布以实际审核为准。

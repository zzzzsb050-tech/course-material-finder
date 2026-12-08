# 小程序阶段验收记录

记录日期 2026-12-08。Node.js v24.20.0 执行页面逻辑用例。网络和系统存储替身用来观察请求参数、注入故障、检查页面响应。微信开发者工具所带本地编译器单独检查源码。

| 功能 | 操作与验收标准 | 实际结果 |
| --- | --- | --- |
| 资料库与原文 | 读取接口清单后打开资料详情和指定原文页。翻页请求相应页码，越界保留当前页。断网提示后重试恢复。 | `catalog.test.cjs` 通过 4 项，覆盖五页注册、入口导航、断网恢复、定位与翻页。 |
| 检索与模型模式 | 空输入或标点输入显示提示。连续点击只发一次请求。按响应展示模式、词和页码。断网请求结束后可再次检索。 | `search.test.cjs` 通过 3 项，覆盖非法输入、重复提交、参数、降级、零结果和恢复。 |
| 收藏 | 收藏一页，编辑备注，重新打开列表仍可读取，再通过收藏返回原文并删除。重复写入不产生两条记录，写盘失败显示错误。 | `favorites.test.cjs` 通过 3 项，包含完整增删改查闭环、去重和存储故障。 |
| 原生源码 | 每个已注册页面均具备 WXML、WXSS、JS 和配置。使用本地开发者工具编译模板与样式，逐文件做 JS 语法校验。 | WCC 编译 5 个 WXML，WCSC 编译 6 个 WXSS，全部 8 个 JS 文件通过语法检查。 |

```powershell
node --test tooling/frontend-test/catalog.test.cjs tooling/frontend-test/search.test.cjs tooling/frontend-test/favorites.test.cjs
$env:WCC_BIN = '<微信开发者工具目录>\resources\app.asar.unpacked\node_modules\wcc-exec'
node tooling/frontend-test/check-native.cjs
```

实际测试结果为 10 项通过，0 项失败。真实 HTTP 联调和运行界面以项目集成测试记录为准。

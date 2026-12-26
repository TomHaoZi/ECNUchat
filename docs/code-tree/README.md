# ECNUchat 代码树

按目录、文件、类和函数展开。每个函数旁边都标有作用和源码行号。全树涵盖 **274 个文件、151 个类、2,561 处函数定义**，其中包括 310 个匿名函数。没有函数的资源文件也单独列出。

此图以 [v0.9.8](https://github.com/TomHaoZi/ECNUchat/tree/0d93080d5245154c6bf9ace5bc246257946876fb) 为基础，包含本地群聊审批修订。**审批改动尚未发布**，行号按修订后的快照计算。若要对照已发布的程序，请看 [v0.9.8 原始代码树](tree-v0.9.8.txt)（273 个文件、2,535 处函数定义）。生成的树状图文档不重复计入。

[完整文本树](tree.txt) · [可检索 PDF](tree.pdf) · [交互版 HTML](tree.html) · [可编辑思维导图](tree.mm)

直接点下面的模块名即可在 GitHub 阅读。查看交互图时，点开 HTML，选择「Download raw file」后在本地打开。支持按中文作用或函数名搜索、逐层展开和导出分支图。未变动的函数可以跳到对应版本源码，未提交的实现只显示位置和职责。

## 项目目录树

<pre>
ECNUchat/
├── src/
│   ├── <a href="gui.md">gui/</a>                桌面界面与交互                  819 处函数
│   ├── <a href="client-core.md">client_core/</a>        聊天引擎与本机存储              260 处函数
│   ├── <a href="application.md">application/</a>        界面命令与数据查询               24 处函数
│   ├── <a href="backend.md">backend/</a>            账号、群聊审批、离线与文件中继  114 处函数
│   ├── <a href="shared.md">shared/</a>             共用协议、设备校验和通信帧       34 处函数
│   └── <a href="protocol.md">根目录下的 20 个文件</a>  加密、消息格式与程序入口        255 处函数
├── <a href="tests.md">tests/</a>                  用例与测试辅助工具              276 处函数
├── <a href="distribution.md">scripts/</a>                开发脚本                         10 处函数
├── <a href="distribution.md">desktop/</a>                客户端打包                        7 处函数
├── <a href="distribution.md">deploy/</a>                 部署与账号授权                    1 处函数
├── <a href="materials.md">data/</a>                   本机数据目录占位
├── <a href="materials.md">docs/</a>                   说明和参考资料
├── <a href="v2.md">v2/</a>                     历史网页与跨端实验              605 处函数
├── <a href="materials.md">prospectus/</a>             项目介绍材料                     18 处函数
├── <a href="materials.md">中期汇报/</a>               汇报配图与交互演示              138 处函数
├── <a href="distribution.md">.github/</a>                构建流程
└── <a href="materials.md">根目录文件</a>              项目入口、许可与配置
</pre>


## 群聊审批示例

[![群聊审批的目录、文件、类、方法和职责](group-approval.png)](group-approval.png)

1. 在 [中继服务](backend.md) 找到 `GroupService.on_group_invite`。群主邀请时只需等待受邀人同意。普通成员邀请时，群主和受邀人可以分别决定，先后顺序不限。
2. `on_group_approve` 处理群主的决定，`on_group_respond` 处理受邀人的决定。任一方拒绝即结束这一轮。
3. 在 [聊天引擎](client-core.md) 查看 `GroupApprovals.reconcile` 和 `ChatEngine._complete_join`。群主设备核对本机授权，双方同意后签署新名单。
4. 回到 `GroupService.on_group_add` 和 `ServerStore.admit_group_member`。服务端确认本次邀请、双方决定和群主签名，提交新成员和签名记录。

在 PDF 中可直接跳转至第 38 页查看本机授权，第 45 至 47 页查看中继审批与存储。

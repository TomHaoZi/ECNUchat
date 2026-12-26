# ECNUchat 0.9.9 代码树

**[下载交互代码树 · HTML](https://github.com/TomHaoZi/ECNUchat/releases/download/v0.9.9/ECNUchat-0.9.9-CodeTree.html)**　[仓库中的 HTML 文件](tree.html)

下载后双击打开，即可离线阅读。也可以点开仓库里的 HTML，选择「Download raw file」后在浏览器中打开。

- **跟着一次邀请读代码**　点击「群聊审批」进入服务端。查找 on_group_invite、on_group_approve 和 on_group_respond，分别查看发起邀请、群主审批和受邀人回应的实现。
- **查文件与函数**　切换到「完整树」逐层展开目录，或按 Ctrl + K 搜索文件名、函数名和中文作用。点函数查看带行号的源码，可以复制代码或将当前分支保存为矢量图。

代码树覆盖 274 个文件、151 个类、2,561 处函数定义（含 310 个匿名函数）。生成的代码树文档不重复计入。

[完整文本树](tree.txt) · [可编辑思维导图](tree.mm) · [打印版](tree.pdf) · [0.9.8 对照版](tree-v0.9.8.txt)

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

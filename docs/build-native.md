# 原生版构建与服务维护

代码和示例均不含可用的服务器地址、账号库或密钥。以下命令从仓库根目录运行。桌面端使用 Python 3.13 和与目标 CPU 匹配的虚拟环境。构建依赖见 [desktop/requirements-build.txt](../desktop/requirements-build.txt)，服务依赖单独维护在 [deploy/requirements.txt](../deploy/requirements.txt)。

## 本地开发

先用 `python scripts/check_architecture.py` 核对[模块依赖和打包边界](architecture.md)。这一步仅需标准库。桌面冻结和成品检查共用 `desktop/bundle_policy.py`。服务器仅打包 `deploy/package_server.py` 列出的依赖。部署时应整体替换程序目录，状态目录单独保留。

在 Windows 上运行以下 PowerShell 命令。macOS 使用 `python3.13 -m venv .venv` 和 `source .venv/bin/activate` 激活环境。Intel Mac 先执行后文的加密库安装步骤。

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --only-binary=:all: -r desktop/requirements-build.txt
python -m pip check
$env:ECNUCHAT_RUN_GUI_TESTS = '1'
python -m pytest -q
python -m src.gui --check-install
```

为防止开发测试污染实际账号，自动化测试使用临时目录、测试密钥和独立监听端口。不要在正常用户资料目录里做清库或重置实验。Windows 测试不包含依赖 Unix 伪终端的命令行用例。

手动测试可在独立的系统用户下运行以下命令。只在第一次初始化一个空目录，后续使用 `serve` 即可。

```sh
python -m src.native_service --state build/test-relay init --host 127.0.0.1 --port 9443
python -m src.native_service --state build/test-relay serve --bind 127.0.0.1 --port 9443
```

另开终端运行 `python -m src.gui`，导入 `build/test-relay/connection.ecnuchat`。普通桌面运行会使用系统凭据库。开发用 `src.server` 只接受回环连接，公网入口使用 `src.native_service`。

## Windows x64

把 [WiX Toolset 3.14.1](https://github.com/wixtoolset/wix3/releases/tag/wix3141rtm) 的二进制工具放到 `build/wix314`。打开已激活虚拟环境的 PowerShell。

```powershell
python -m PyInstaller --noconfirm --clean --workpath build/pyinstaller --distpath build/frozen desktop/ECNUchat.spec
python desktop/build_msi.py
./desktop/test_msi.ps1
```

输出是 `dist/ECNUchat-Windows-x64.msi`。安装到当前用户的 `%LOCALAPPDATA%\Programs\ECNUchat`。开始菜单和桌面的快捷方式指向同一程序。账号文件放在单独的用户数据目录中。

默认是首次导入连接文件的通用版。私下构建预设版本时，编译前设置 `$env:ECNUCHAT_BUNDLE_PROFILE = (Resolve-Path 'dist/connection.ecnuchat').Path`，为后两步分别追加 `--connected` 和 `-Connected`。打包脚本只写入校验后的服务地址和公开证书。测试脚本用 MSI 管理提取，比对文件摘要并运行成品自检，不会给当前用户正式安装应用。

## macOS 14 及以上

[构建任务](../.github/workflows/native-desktop.yml) 在独立的 Apple 芯片和 Intel Mac 上运行，使用标准托管环境。通用版不写入服务器信息。Intel 构建机使用 Rust 工具链和支持 ML-KEM 的 OpenSSL，在安装其余依赖之前从源码构建同版本的 cryptography。参见[上游安装说明](https://cryptography.io/en/latest/installation/)。

```sh
if [ "$(uname -m)" = x86_64 ]; then
    export OPENSSL_DIR="$(brew --prefix openssl@3)" OPENSSL_STATIC=1 MACOSX_DEPLOYMENT_TARGET=14.0
    python -m pip install --no-binary=cryptography "$(grep '^cryptography==' requirements.txt)"
fi
python -m pip install --only-binary=:all: -r desktop/requirements-build.txt
python -m pip check
bash desktop/build_macos.sh
```

脚本检查架构和本地代码签名，创建只读 DMG，挂载并再次运行自检。成品只含原生 Qt 客户端。没有申请 Apple Developer ID、公证或 Windows 发布者签名。公开发行前需要单独做好签名、更新、恢复以及服务容量和滥用防护。

## 云端服务

运行 `python deploy/package_server.py` 生成 `dist/ECNUchat-Native-Server.tar.gz` 和 SHA-256 摘要。部署包采用文件清单，只包含服务必需模块、依赖清单、授权脚本和 systemd 单元。安装前在目标机器核对摘要。

| 位置 | 内容 |
| --- | --- |
| `/opt/ecnuchat-native/current` | 当前发布目录的链接，代码由管理员维护 |
| `/opt/ecnuchat-native/deps` | 匹配服务器 Python 的运行依赖 |
| `/var/lib/ecnuchat-native` | 只允许服务用户读取的持久数据，包括数据库和 TLS 私钥 |
| `/etc/systemd/system/ecnuchat-native.service` | [服务配置](../deploy/ecnuchat-native.service) |
| `/usr/local/sbin/ecnuchat-allow-extra` | 安装自 [授权工具](../deploy/ecnuchat-allow-extra) |

服务由独立的无登录系统用户 `ecnuchat-native` 运行。首次部署建立权限 0700 的空状态目录，在当前代码目录用服务用户执行以下命令，将示例域名替换为客户端实际使用的地址。此操作只适用于新服务。升级时保留原状态目录，切换代码后重启服务即可。

```sh
sudo -u ecnuchat-native env PYTHONPATH=/opt/ecnuchat-native/deps /usr/bin/python3 -sB -m src.native_service --state /var/lib/ecnuchat-native init --host chat.example.org --port 443
sudo systemctl daemon-reload
sudo systemctl enable --now ecnuchat-native
systemctl is-active ecnuchat-native
systemctl is-enabled ecnuchat-native
```

桌面客户端连接 TCP 443 上的加密 WebSocket。服务不提供网页。只向用户分发 `connection.ecnuchat`，让用户从可信渠道核对完整证书指纹。不要分发 `tls.key`、数据库、账号文件或运维凭据。当前初始化生成的证书有效期 365 天，根签发私钥随初始化进程结束而销毁。到期前需安排可验证的证书和用户资料迁移，直接重新初始化会改变信任根和本地资料命名空间。

### 例外账号

在专用服务器终端核对申请人身份、设备标识和所需新用户名后运行下列命令。把两个参数替换成实际值。

```sh
sudo /usr/local/sbin/ecnuchat-allow-extra DEVICE_ID NEW_USERNAME
```

将输出的授权码私下交给该用户。相同设备和用户名再次签发会覆盖旧码。服务端只存码的摘要、绑定关系和到期时间。注册和消费授权码在同一数据库事务中完成。此工具不重置原账号或解锁旧消息。首个账号可以自由注册，系统凭据库中的密钥提供安装身份，当前不具备硬件证明或严格限制注册人数的能力。

## 成品检查

`--check-install` 验证界面资源、系统密钥存储后端、Qt 音视频模块和 ML-KEM 可用性，无须实际账号。`--check-server` 另外验证服务证书和注册挑战往返，不向服务提交注册。两项自检都不会启动麦克风或发送消息。安装包内的程序检查和测试账号之间的消息互通分别验证，不能替代两台真实电脑上的麦克风、扬声器和网络实测。

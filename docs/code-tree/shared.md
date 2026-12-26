# 共用协议、设备校验与通信帧

[全部目录](README.md) · [交互版 HTML](https://github.com/TomHaoZi/ECNUchat/releases/download/v0.9.9/ECNUchat-0.9.9-CodeTree.html) · 6 个文件，34 处函数定义

行号从 1 开始。匿名函数的行号后附列号，方便区分同一行的多个回调。

~~~text
ECNUchat/
└── src/
    └── shared/  —  双方共用的通信格式、设备校验和连接参数  (6 个文件 | 34 处函数)
        ├── __init__.py  —  界定两端共用的公开协议和校验模块  (无函数定义)
        ├── device.py  —  编码设备证明并用公开信息验签  (2 处函数)
        │   ├── proof_message()  [L14]  —  将账号、请求信息和挑战等整理为稳定的设备签名输入
        │   └── verify_proof()  [L22]  —  确认设备公钥与提交的挑战签名相匹配
        ├── endpoint.py  —  读取、校验并写入两端共用的服务器连接资料  (6 处函数)
        │   ├── check_hostname()  [L22]  —  校验中继主机地址的格式与允许范围
        │   ├── write_atomic()  [L34]  —  先写临时文件，再以原子替换方式保存连接配置
        │   └── class Endpoint  [L47]  —  表示服务地址和客户端信任的连接参数
        │       ├── read()  [L52]  —  读取连接文件，验证地址、端口和证书等字段
        │       ├── fingerprint  [L77]  —  由固定的服务证书材料计算配置指纹
        │       ├── context()  [L80]  —  建立用于连接该服务的 TLS 验证上下文
        │       └── save()  [L86]  —  序列化并安全写出经过检查的连接文件
        ├── frames.py  —  定义文件传输边界与通话二进制帧  (7 处函数)
        │   ├── class AttachmentError  [L16]  —  标识附件格式、大小或分片校验失败
        │   │   └── __init__()  [L17]  —  初始化附件格式或长度相关的错误信息
        │   ├── expected_chunks()  [L22]  —  按总大小和规定分片大小计算预期分片数
        │   ├── plaintext_len()  [L32]  —  核对分片编号并求该片明文应有的长度
        │   ├── cipher_len()  [L40]  —  在明文片长上计入认证标签得到密文片长
        │   ├── pack_call_frame()  [L44]  —  把通话标识、方向、序号及音频密文封装成二进制帧
        │   └── unpack_call_frame()  [L82]  —  验证通话帧的结构和长度并提取报头与载荷
        │       └── take()  [L91]  —  按请求长度顺序读取帧字段，越界时拒绝解析
        ├── verification.py  —  验证公开预密钥材料和签名  (3 处函数)
        │   ├── verify_spk()  [L13]  —  用身份公钥检查签名预密钥与账号的绑定
        │   ├── verify_pq()  [L21]  —  验证长期后量子公钥的身份签名
        │   └── verify_pq_opk()  [L29]  —  验证带独立用途标识的一次性后量子预密钥签名
        └── wire.py  —  定义 JSON 传输帧、协议错误及群记录字段  (16 处函数)
            ├── class ProtocolError  [L44]  —  标识请求或传输帧不符合协议约定
            │   └── __init__()  [L45]  —  封装协议校验失败时使用的错误说明
            ├── b64e()  [L50]  —  将二进制字段编码为 Base64 字符串
            ├── b64d()  [L56]  —  对输入文本做 Base64 检查并还原字节
            ├── _fixed()  [L67]  —  解码指定报文字段并要求恰好满足约定长度
            ├── validate_username()  [L74]  —  检查用户名是否满足字符与长度规则
            ├── validate_group_name()  [L79]  —  验证群组名称并返回可用的规范形式
            ├── fingerprint()  [L84]  —  计算可用于核对公开身份密钥的指纹
            ├── fingerprint_short()  [L90]  —  提取适合在简短界面展示的指纹形式
            ├── dumps()  [L94]  —  将协议对象序列化为 JSON 文本
            ├── loads()  [L98]  —  解析入站 JSON 并检查外层协议结构
            ├── check_size()  [L107]  —  限制收发报文允许的大小
            ├── pack_blob_frame()  [L116]  —  将文件分片的控制信息与密文组装为二进制帧
            ├── unpack_blob_frame()  [L142]  —  拆分附件帧并检查头部、长度和有效载荷
            ├── encode_group_state()  [L155]  —  把已签名群状态编码为可传输的数据结构
            ├── decode_group_state()  [L166]  —  检查和还原群状态的成员、版本、摘要及签名
            └── error_msg()  [L193]  —  构造返回给请求方的统一错误应答
~~~

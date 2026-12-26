# 群聊审批与中继服务

[全部目录](README.md) · [交互版 HTML](https://github.com/TomHaoZi/ECNUchat/releases/download/v0.9.9/ECNUchat-0.9.9-CodeTree.html) · 7 个文件，114 处函数定义

行号从 1 开始。匿名函数的行号后附列号，方便区分同一行的多个回调。

~~~text
ECNUchat/
└── src/
    └── backend/  —  账号认证、群聊审批、离线投递和持久化  (7 个文件 | 114 处函数)
        ├── __init__.py  —  界定服务端存储和认证后的请求处理模块  (无函数定义)
        ├── accounts.py  —  办理注册、登录、预密钥分发、在线通知和离线补投  (14 处函数)
        │   ├── _decode_pq_opks()  [L33]  —  解码并校验客户端上交的一次性后量子预密钥
        │   ├── _uploaded_prekeys()  [L64]  —  统一解析注册和补充密钥请求中的公开密钥批次
        │   └── class AccountService  [L81]  —  管理账号认证、预密钥分发与在线连接
        │       ├── __init__()  [L82]  —  接入账号存储和活动连接映射
        │       ├── disconnect()  [L90]  —  清除断开的连接并处理下线通知
        │       ├── authenticate()  [L100]  —  核验账号登录或注册请求，使用随机挑战确认密钥持有者
        │       ├── on_register()  [L115]  —  校验注册材料，创建账号并绑定当前连接
        │       ├── on_login()  [L181]  —  验证已有身份的登录证明，恢复在线会话
        │       ├── _bind()  [L218]  —  登记当前套接字，替换旧连接并安排上线同步
        │       ├── broadcast_presence()  [L229]  —  按在线状态可见性向相关用户通知状态变化
        │       ├── _push_offline()  [L243]  —  逐条推送离线队列，发送成功后再删去对应项
        │       ├── on_upload_prekeys()  [L257]  —  接收并保存用户补充的预密钥
        │       ├── on_fetch_bundle()  [L290]  —  取出供对端建链的公钥包并发送应答
        │       ├── on_fetch_user()  [L325]  —  向请求者返回指定账号的公开身份资料
        │       └── on_list_users()  [L343]  —  整理允许显示的用户列表并返回给请求端
        ├── blobs.py  —  接收、暂存、读取并清理加密文件分片  (10 处函数)
        │   └── class BlobService  [L28]  —  处理密文分片的上传、取回和完成确认
        │       ├── __init__()  [L29]  —  保存附件存储和中继所需的依赖
        │       ├── _require_space()  [L33]  —  检查存储空间能否容纳本次上传
        │       ├── _blob_id()  [L38]  —  从消息中提取并校验附件标识
        │       ├── on_blob_begin()  [L43]  —  验证收件范围和文件信息，登记待上传附件
        │       ├── _store_chunk()  [L100]  —  检查上传权限和片号后持久化密文块
        │       ├── on_blob_chunk_raw()  [L122]  —  从二进制上传帧中拆出片号与密文并保存
        │       ├── on_blob_chunk()  [L129]  —  解析消息格式上传的密文片并交给统一写入逻辑
        │       ├── on_blob_finish()  [L134]  —  核对分片完整性并将上传标记为完成
        │       ├── on_blob_fetch()  [L146]  —  核准下载权限后向收件端返回所需分片
        │       └── on_blob_done()  [L177]  —  登记收件人已下载并按完成情况清理中继副本
        ├── devices.py  —  校验设备绑定并管理额外账号的单次授权  (4 处函数)
        │   ├── prepare_devices()  [L15]  —  初始化设备绑定和额外账号授权记录的数据库结构
        │   ├── _digest()  [L28]  —  计算设备授权信息的摘要值
        │   ├── issue_extra_code()  [L32]  —  为指定设备和新账号签发一次性额外授权码
        │   └── bind_device()  [L50]  —  核验绑定规则及额外授权，将账号关联到指定设备
        ├── groups.py  —  管理建群、群主审批、被邀请人确认和成员名单更新  (23 处函数)
        │   ├── _requested_state()  [L30]  —  解析并检查客户端提交的群状态
        │   └── class GroupService  [L39]  —  处理当前登录用户的群聊请求，审核成员变更并分发签名名单
        │       ├── __init__()  [L40]  —  接入群数据库和在线或离线投递接口
        │       ├── on_group_create()  [L44]  —  只添加建群人，再分别向好友发出邀请
        │       ├── on_group_add()  [L68]  —  核对双方同意和群主签名后更新名单
        │       ├── _clean_invites()  [L109]  —  去重并排除本人、未注册用户和非好友
        │       ├── _publish_state()  [L130]  —  向名单内成员发送新版签名群状态
        │       ├── _group_invite_state()  [L137]  —  按当前身份区分邀请、审批与入群进度
        │       ├── _push_group_invite()  [L158]  —  通知群主、邀请人和受邀人刷新进度
        │       ├── _check_round()  [L166]  —  核对邀请编号，拒绝上一轮的操作
        │       ├── _eligible()  [L170]  —  检查邀请人与受邀人是否仍符合好友条件
        │       ├── _expire_invite()  [L178]  —  结束失效邀请并通知有关账号
        │       ├── _open_invite()  [L182]  —  排除重复申请，检查剩余名额后登记
        │       ├── on_group_invite()  [L193]  —  确认发起人是群成员且受邀人是其好友
        │       ├── on_group_respond()  [L216]  —  只让受邀人本人接受或拒绝邀请
        │       ├── _decide()  [L221]  —  校验身份和本轮决定，拒绝即结束
        │       ├── on_group_join_request()  [L245]  —  记录本人申请，交给群主审批
        │       ├── on_group_approve()  [L260]  —  只允许建群人批准或拒绝入群
        │       ├── on_group_invite_sync()  [L269]  —  返回当前账号的待办与入群进度
        │       ├── on_group_search()  [L272]  —  按群名查找本人有权看到的群
        │       ├── _member_group()  [L280]  —  确认本人已在群中，再读取成员名单
        │       ├── on_group_info()  [L290]  —  返回群的当前名单与最近一次签名
        │       ├── on_group_sync()  [L304]  —  返回从建群开始的完整签名记录
        │       └── _fanout_control()  [L317]  —  逐人投递群更新或邀请提醒
        ├── schema.py  —  创建或升级中继端 SQLite 表  (2 处函数)
        │   ├── initialize()  [L8]  —  新建或迁移中继数据库中的业务表和索引
        │   └── _migrate_group_invites()  [L164]  —  给旧邀请分配新编号，区分受邀人的意愿和建群人的审批
        └── store.py  —  保存账号公钥、离线信封、群成员、密文分片索引及社交数据  (61 处函数)
            └── class ServerStore  [L27]  —  中继端的数据库与文件存储访问接口
                ├── __init__()  [L28]  —  打开中继 SQLite 数据库，建立业务表及附件存储目录
                ├── enable_devices()  [L37]  —  启用设备绑定及额外授权所需的数据表
                ├── has_device()  [L40]  —  判断设备标识是否已登记
                ├── user_exists()  [L45]  —  按用户名判断账号是否存在
                ├── create_user()  [L51]  —  写入新用户、公钥和预密钥，按配置绑定设备
                ├── get_user()  [L99]  —  查询指定用户的身份和公开密钥信息
                ├── list_users()  [L108]  —  列出已登记的用户账号
                ├── _insert_pq_opks()  [L112]  —  批量登记一次性后量子预密钥
                ├── upload_prekeys()  [L122]  —  补充用户的经典及后量子公开预密钥
                ├── count_pq_opks()  [L145]  —  统计指定用户尚未用掉的后量子预密钥
                ├── fetch_bundle()  [L152]  —  组装离线建链用的公钥包，并领取可用的一次性密钥
                ├── enqueue_offline()  [L203]  —  将待投递密文信封加入收件人的离线队列
                ├── list_offline()  [L210]  —  按投递顺序读取收件人尚未收到的信封
                ├── delete_offline()  [L217]  —  删除已成功推送的离线队列项
                ├── drain_offline()  [L223]  —  供维护或测试一次性读出并清空指定离线队列
                ├── create_invited_group()  [L232]  —  在同一事务中保存群初始成员、签名状态和待办邀请
                ├── group_exists()  [L248]  —  检查群名是否已被占用
                ├── group_members()  [L252]  —  返回指定群组当前的成员集合
                ├── group_owner()  [L259]  —  从第一版已签名群状态取出建群人，不依赖成员排序
                ├── admit_group_member()  [L266]  —  在同一事务中核销双方同意记录、加入成员并保存签名版本
                ├── list_group_names()  [L286]  —  列出数据库中已创建的群名
                ├── start_group_invite()  [L290]  —  创建新一轮邀请或本人申请，分配编号并初始化两方决定
                ├── decide_group_invite()  [L314]  —  根据操作人的身份只写入其本人的决定，双方同意后标记待签
                ├── expire_group_invite()  [L338]  —  用群名、目标账号与本轮编号关闭已失效的邀请
                ├── get_group_invite()  [L349]  —  读取指定群和候选人的入群进度
                ├── list_group_invites()  [L353]  —  按群名、受邀人或当前账号筛选相关的入群记录
                ├── pending_invite_count()  [L393]  —  统计仍占用名额的待确认和待签署邀请
                ├── search_groups()  [L404]  —  根据好友关系和审批进度返回可见群与可执行操作
                ├── blob_get()  [L452]  —  查找一份附件的登记信息与完成状态
                ├── blob_begin()  [L468]  —  登记附件上传者、收件人及预期分片信息
                ├── _blob_dir()  [L489]  —  定位指定附件的密文分片存放目录
                ├── blob_put_chunk()  [L494]  —  写入一个密文分片并登记其片号
                ├── blob_chunk()  [L513]  —  读取指定文件和片号的密文数据
                ├── blob_chunk_count()  [L541]  —  统计该附件已保存的分片数量
                ├── blob_mark_complete()  [L548]  —  将分片齐全的附件标为可下载
                ├── blob_mark_download()  [L555]  —  记录下载确认，在所有收件人完成后回收密文
                ├── _insert_group_state()  [L578]  —  把一条已签名的成员状态追加到群历史
                ├── load_group_states()  [L592]  —  按版本顺序取回群状态记录
                ├── latest_group_state()  [L602]  —  取出群组最新一条签名成员状态
                ├── get_profile()  [L606]  —  读取用户资料与头像信息
                ├── get_portrait()  [L630]  —  读取账号的头像数据
                ├── set_profile()  [L636]  —  保存用户昵称、简介、颜色或头像等资料
                ├── get_privacy()  [L656]  —  获取好友确认、在线展示及搜索等隐私选项
                ├── set_privacy()  [L676]  —  写回用户的隐私选项
                ├── hidden_online_users()  [L709]  —  找出不愿公开在线状态的账号
                ├── relation()  [L715]  —  查询指定双方的关系状态
                ├── save_relation()  [L735]  —  新增或更新申请、好友或屏蔽关系
                ├── delete_relation()  [L759]  —  移除一条用户关系记录
                ├── relations_of()  [L769]  —  列出与指定账号相关的社交关系
                ├── are_friends()  [L790]  —  判定两个账号是否已建立好友关系
                ├── friend_names()  [L796]  —  列出当前账号的好友用户名
                ├── directory_for()  [L803]  —  结合关键词、关系和可搜索设置生成用户目录
                ├── insert_moment()  [L821]  —  持久化一条动态及其内容和可见范围
                ├── get_moment_row()  [L836]  —  按标识读取一条朋友圈动态
                ├── mark_moment_deleted()  [L858]  —  给指定动态设置删除标记
                ├── toggle_like()  [L862]  —  在点赞与取消点赞之间切换
                ├── add_comment()  [L882]  —  给指定动态追加一条评论
                ├── moment_likes()  [L890]  —  读取已点赞该动态的用户
                ├── moment_comments()  [L897]  —  取出动态下的评论记录
                ├── recent_moments()  [L908]  —  按时间倒序读取近期动态，可省略图片字段
                └── close()  [L932]  —  关闭中继数据库连接
~~~

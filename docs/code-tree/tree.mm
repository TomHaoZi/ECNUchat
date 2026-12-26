<?xml version='1.0' encoding='utf-8'?>
<map version="1.0.1">
  <node ID="ID_0" TEXT="ECNUchat/&#10;原生桌面聊天项目和配套材料  (274 个文件 | 2561 处函数)" COLOR="#112c43" STYLE="bubble">
    <font NAME="Microsoft YaHei" SIZE="18" BOLD="true" />
    <node ID="ID_1" TEXT="src/&#10;原生聊天程序，包含桌面界面、消息引擎与中继服务  (90 个文件 | 1506 处函数)" COLOR="#135d71" POSITION="right" STYLE="bubble">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="true" />
      <node ID="ID_2" TEXT="gui/&#10;Qt 界面、联系人、聊天窗口与媒体交互  (37 个文件 | 819 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_7" TEXT="assets/&#10;桌面界面的图片资源  (1 个文件 | 0 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_760" TEXT="ecnu-science-building.png&#10;登录界面使用的华师大理科大楼背景  (无函数定义)" COLOR="#304864">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_712" TEXT="__init__.py&#10;声明 PySide6 图形界面包  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_713" TEXT="__main__.py&#10;响应 python -m src.gui 并启动桌面程序  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_714" TEXT="app.py&#10;协调程序启动、登录窗口、账号锁、聊天窗口和退出  (19 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_715" TEXT="trusted_profile()  [L26]&#10;在可用位置查找并读取受信任的中继连接文件" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_716" TEXT="profile_lock()  [L33]&#10;为当前配置建立单实例锁，避免多个进程同时操作同一账号数据" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_717" TEXT="class AppController  [L42]&#10;协调登录、主窗口、后台线程及程序退出" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_718" TEXT="__init__()  [L43]&#10;准备登录窗口、连接配置、工作线程及更新控制器" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_719" TEXT="_dialog()  [L57]&#10;构造登录对话框并连接登录、导入和更新信号" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_720" TEXT="import_profile()  [L75]&#10;从用户选择的文件导入中继地址和证书配置" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_721" TEXT="show()  [L99]&#10;按照当前配置显示登录或首次连接界面" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_722" TEXT="eventFilter()  [L102]&#10;拦截窗口关闭事件，统一处理退出与最小化" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_723" TEXT="_ask_close()  [L120]&#10;询问用户选择最小化、退出还是取消" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_724" TEXT="_finish_close()  [L131]&#10;在会话和工作线程退出后完成窗口关闭" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_725" TEXT="_exit()  [L142]&#10;关闭活动窗口并退出 Qt 事件循环" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_726" TEXT="_install_update()  [L147]&#10;协调退出客户端后启动已下载的更新安装程序" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_727" TEXT="connect()  [L169]&#10;接收登录输入并启动后台账号会话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_728" TEXT="_on_connection()  [L184]&#10;处理工作线程回报的连接状态，更新登录提示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_729" TEXT="_ready()  [L188]&#10;登录完成后创建主窗口并接管原登录窗口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_730" TEXT="_unlock()  [L217]&#10;释放当前配置占用的进程锁" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_731" TEXT="_fatal()  [L222]&#10;提示无法继续的启动或会话错误" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_732" TEXT="shutdown()  [L231]&#10;按生命周期停止后台工作并释放已占用的资源" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_733" TEXT="application()  [L242]&#10;创建或复用 Qt 应用对象并设置应用外观" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_734" TEXT="run()  [L259]&#10;处理启动参数，按模式执行安装检查或运行客户端" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_735" TEXT="app_pages.py&#10;展示联系人、好友申请和群邀请操作  (23 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_736" TEXT="_clear()  [L22]&#10;从布局中移出旧控件并安排清理" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_737" TEXT="_scroll()  [L32]&#10;创建可以随窗口宽度调整的滚动区域" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_738" TEXT="_section()  [L42]&#10;构造联系人面板中的分组标题" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_739" TEXT="_button()  [L49]&#10;创建带点击处理的操作按钮" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_740" TEXT="λ@58:28  [L58:28]&#10;点击按钮时忽略 Qt 的选中标记，按预设参数发出信号" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_741" TEXT="_card()  [L62]&#10;搭建可放置头像、说明和操作的列表项容器" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_742" TEXT="_person()  [L96]&#10;根据账号资料生成联系人条目的头像与文字" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_743" TEXT="class PeoplePanel  [L101]&#10;展示好友关系、联系人和入群申请" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_744" TEXT="__init__()  [L119]&#10;建立好友、群申请和检索结果的展示区域" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_745" TEXT="show_results()  [L130]&#10;按搜索结果与已有关系显示合适的操作入口" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_746" TEXT="matching()  [L131]&#10;判断一条记录是否符合当前筛选条件" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_747" TEXT="set_model()  [L147]&#10;将联系人、申请和群组等数据转换为页面条目" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_748" TEXT="_fit()  [L196]&#10;按条目实际高度调整面板占用空间" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_749" TEXT="_group_invite_card()  [L213]&#10;显示谁发起了邀请，并将接受和拒绝按钮绑定到该轮编号" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_750" TEXT="_group_request_card()  [L221]&#10;向群主展示申请来源、受邀人意愿和同意或拒绝按钮" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_751" TEXT="_group_joining_card()  [L231]&#10;显示受邀人同意后还在等群主审批还是等待名单同步" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_752" TEXT="_group_outgoing_card()  [L234]&#10;根据双方决定展示已发邀请的当前进度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_753" TEXT="_group_result_card()  [L244]&#10;区分已有成员、受邀人、申请人和可申请的搜索结果" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_754" TEXT="_incoming_card()  [L262]&#10;显示收到的好友请求及同意、拒绝操作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_755" TEXT="_outgoing_card()  [L270]&#10;显示本机已发出而尚待答复的好友申请" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_756" TEXT="_rejected_card()  [L274]&#10;显示未获同意的好友申请及后续操作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_757" TEXT="_friend_card()  [L277]&#10;显示已建立关系的好友及可选操作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_758" TEXT="_blocked_card()  [L286]&#10;展示已屏蔽的联系人并提供解除操作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_759" TEXT="_result_card()  [L289]&#10;按用户搜索结果和现有关系生成对应列表项" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_761" TEXT="attachment_ui.py&#10;处理本地附件选择、发送前确认和缩略图  (18 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_762" TEXT="choose_attachment()  [L21]&#10;打开选取待发送文件的系统对话框" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_763" TEXT="read_thumbnail()  [L66]&#10;读取适于附件确认面板显示的小尺寸预览图" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_764" TEXT="draw_preview()  [L92]&#10;按原始宽高比完整绘制预览，保留图片边缘" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_765" TEXT="draw_file_icon()  [L111]&#10;根据附件类型和后缀绘制文档图标" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_766" TEXT="class _Picture  [L159]&#10;绘制待发图片预览" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_767" TEXT="__init__()  [L160]&#10;准备图片预览控件与空画面" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_768" TEXT="sizeHint()  [L168]&#10;按图片比例给出建议显示尺寸" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_769" TEXT="set_picture()  [L173]&#10;替换预览图片并请求重新布局与绘制" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_770" TEXT="paintEvent()  [L179]&#10;在预览控件中绘制当前图片" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_771" TEXT="class _Document  [L186]&#10;绘制非图片附件的文件标记" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_772" TEXT="__init__()  [L187]&#10;保存待发文档信息并建立文件预览控件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_773" TEXT="paintEvent()  [L193]&#10;绘制文档缩略图、文件名和大小" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_774" TEXT="_button()  [L198]&#10;生成确认面板使用的操作按钮并设置样式标识" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_775" TEXT="class AttachmentPanel  [L206]&#10;在聊天区域确认、替换或移除待发附件" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_776" TEXT="__init__()  [L213]&#10;组装收件人、文件预览、隐私说明以及确认和取消按钮" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_777" TEXT="show_file()  [L294]&#10;绑定本次选择的文件和收件人，显示待发送确认面板" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_778" TEXT="set_private()  [L325]&#10;根据会话隐私等级切换缩略图显示及隐私提示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_779" TEXT="dismiss()  [L331]&#10;关闭确认面板并解除当前待发文件的展示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_780" TEXT="resizeEvent()  [L348]&#10;窗口调整时重新安排附件确认内容的位置" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_781" TEXT="paintEvent()  [L355]&#10;为确认界面绘制背景与遮罩" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_782" TEXT="apply_palette()  [L359]&#10;根据当前主题更新附件确认面板的颜色和样式" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_783" TEXT="audio_devices.py&#10;为录音与通话选择音频设备和可用格式  (6 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_784" TEXT="_pcm_format()  [L10]&#10;生成录音和播放所需的 PCM 采样格式" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_785" TEXT="speaker()  [L20]&#10;选取可用音频输出并创建播放器所需的音频接收器" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_786" TEXT="class Microphone  [L33]&#10;封装系统麦克风输入和采样" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_787" TEXT="__init__()  [L36]&#10;保存麦克风数据处理回调并初始化采集状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_788" TEXT="start()  [L42]&#10;检查输入设备和音频格式，开启麦克风采集" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_789" TEXT="pull()  [L64]&#10;读取麦克风已就绪的字节并交给音频处理回调" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_790" TEXT="stop()  [L73]&#10;断开采集信号并释放输入设备" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_791" TEXT="avatar_ui.py&#10;手动选择头像裁剪范围，从同一区域生成两种尺寸  (26 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_792" TEXT="class _PhotoResult  [L21]&#10;传递后台读取头像原图的结果" COLOR="#963646" STYLE="bubble">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
          </node>
          <node ID="ID_793" TEXT="class PreparePhoto  [L25]&#10;在后台准备用于裁剪的头像图片" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_794" TEXT="__init__()  [L28]&#10;保存待处理图片和裁剪参数，准备后台处理任务" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_795" TEXT="run()  [L33]&#10;在后台解码、裁剪并压缩头像，回传结果或失败原因" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_796" TEXT="class _Frame  [L44]&#10;管理裁剪框、缩放及鼠标键盘操作" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_797" TEXT="__init__()  [L47]&#10;创建原图裁剪画布并设置选框、拖动及键盘控制状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_798" TEXT="select()  [L66]&#10;从原图和已有选取参数初始化方形裁剪范围" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_799" TEXT="selection()  [L70]&#10;把当前选框换算成相对原图的中心和尺寸参数" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_800" TEXT="_set()  [L74]&#10;限制选框大小与位置，重绘并通知预览更新" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_801" TEXT="set_zoom()  [L82]&#10;按缩放值改变选框尺寸并保留合理的中心位置" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_802" TEXT="preview_image()  [L85]&#10;用当前裁剪范围生成头像预览图片" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_803" TEXT="_bounds()  [L99]&#10;计算原图等比缩放后在控件中的占用区域" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_804" TEXT="_mapped()  [L105]&#10;把原图坐标中的方形选区映射到画布" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_805" TEXT="_source()  [L109]&#10;将画布上的指针位置还原到原图坐标" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_806" TEXT="_corners()  [L114]&#10;列出裁剪方框的四个角点" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_807" TEXT="_hit()  [L117]&#10;判断鼠标命中角点、选框内部或空白区域" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_808" TEXT="_cursor()  [L126]&#10;根据当前可执行的拖动操作切换鼠标形状" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_809" TEXT="mousePressEvent()  [L136]&#10;记录按下位置，决定移动选区或拖角缩放" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_810" TEXT="mouseMoveEvent()  [L155]&#10;根据移动距离实时平移或缩放裁剪框" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_811" TEXT="mouseReleaseEvent()  [L173]&#10;结束本次拖动并恢复指针反馈" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_812" TEXT="wheelEvent()  [L178]&#10;依据滚轮方向调整头像选区大小" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_813" TEXT="keyPressEvent()  [L184]&#10;处理方向键移动和加减键缩放" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_814" TEXT="paintEvent()  [L196]&#10;绘制原图、暗色遮罩、裁剪边框与手柄" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_815" TEXT="class _Preview  [L237]&#10;显示选取区域对应的头像预览" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_816" TEXT="__init__()  [L238]&#10;将头像预览区域关联到原图选框" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_817" TEXT="paintEvent()  [L244]&#10;显示当前选区对应的圆形头像预览" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_818" TEXT="class CropDialog  [L256]&#10;把头像裁剪操作和确认结果封装成窗口" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_819" TEXT="__init__()  [L257]&#10;组合裁剪画布、预览、缩放滑块和确认按钮" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_820" TEXT="λ@326:31  [L326:31]&#10;重置图片裁剪框到默认范围" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_821" TEXT="_sync()  [L348]&#10;让缩放控件及预览跟随当前选框同步" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_822" TEXT="selection()  [L360]&#10;向调用方返回用户最终确认的裁剪参数" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_823" TEXT="call_audio.py&#10;从麦克风采集语音并通过扬声器播放通话音频  (9 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_824" TEXT="class CallCapture  [L14]&#10;从麦克风取得通话音频" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_825" TEXT="__init__()  [L17]&#10;初始化实时通话的麦克风采集缓冲和帧回调" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_826" TEXT="start()  [L23]&#10;启动通话输入设备并接收 PCM 数据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_827" TEXT="_accept()  [L30]&#10;将连续采样整理为定长音频帧交给通话引擎" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_828" TEXT="stop()  [L37]&#10;停止采集并清除未发出的音频缓冲" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_829" TEXT="class CallPlayback  [L43]&#10;把对端通话音频输出到播放设备" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_830" TEXT="__init__()  [L46]&#10;为通话输出设备和待播放帧建立状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_831" TEXT="start()  [L56]&#10;准备实时播放使用的扬声器和输出缓冲" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_832" TEXT="push()  [L73]&#10;把收到的远端音频加入播放缓冲" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_833" TEXT="_drain()  [L82]&#10;按音频设备当前可写空间向扬声器送出数据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_834" TEXT="stop()  [L100]&#10;停止通话播放并释放音频输出资源" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_835" TEXT="call_overlay.py&#10;展示来电、去电、通话时长、接听及挂断操作  (18 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_836" TEXT="class CallRoundButton  [L19]&#10;绘制通话操作的圆形按钮" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_837" TEXT="__init__()  [L20]&#10;建立带图标和操作说明的圆形通话按钮" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_838" TEXT="set_label()  [L41]&#10;更新按钮显示文字和操作说明" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_839" TEXT="set_icon()  [L45]&#10;替换通话操作图标并请求重新绘制" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_840" TEXT="set_colors()  [L49]&#10;设定按钮各交互状态所需的配色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_841" TEXT="enterEvent()  [L56]&#10;记录指针进入状态并显示悬停效果" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_842" TEXT="leaveEvent()  [L61]&#10;在指针移出后恢复常态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_843" TEXT="paintEvent()  [L66]&#10;绘制圆形底色、图标和按钮文字" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_844" TEXT="class CallOverlay  [L89]&#10;根据来电、拨号和通话阶段展示浮层" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_845" TEXT="__init__()  [L94]&#10;组装联系人信息、计时器以及接听、静音和挂断控件" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_846" TEXT="λ@132:44  [L132:44]&#10;发出接听信号" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_847" TEXT="λ@133:44  [L133:44]&#10;发出拒接信号" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_848" TEXT="λ@135:44  [L135:44]&#10;发出挂断信号" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_849" TEXT="muted  [L150]&#10;读取当前麦克风是否处于静音状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_850" TEXT="set_muted()  [L153]&#10;同步静音标志与按钮的视觉反馈" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_851" TEXT="apply_palette()  [L157]&#10;应用当前主题的通话遮罩和文字配色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_852" TEXT="set_call()  [L173]&#10;依据来电、拨号和已接通等状态更新界面和可用操作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_853" TEXT="_paint_buttons()  [L203]&#10;按通话阶段和静音状态重绘各按钮的图标与颜色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_854" TEXT="_toggle_mute()  [L219]&#10;切换静音状态并发出通知" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_855" TEXT="_tick()  [L223]&#10;周期性刷新已接通时长或等待提示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_856" TEXT="chat_view.py&#10;通过列表模型和绘制委托展示会话与消息气泡  (59 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_857" TEXT="class ConversationModel  [L47]&#10;提供左侧会话列表的数据" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_858" TEXT="user_data()  [L48]&#10;将指定行的会话对象作为列表模型数据返回" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_859" TEXT="class ConversationDelegate  [L52]&#10;绘制单条会话摘要和状态" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_860" TEXT="__init__()  [L53]&#10;为会话行准备绘制参数及主题" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_861" TEXT="sizeHint()  [L60]&#10;计算单个会话列表项的展示尺寸" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_862" TEXT="paint()  [L63]&#10;绘制头像、会话名、时间、预览、选中态和未读提示" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_863" TEXT="highlight()  [L73]&#10;在当前会话行绘制选中或悬停时的底色" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
          </node>
          <node ID="ID_864" TEXT="class ConversationList  [L166]&#10;协调会话选择、滚动和高亮" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_865" TEXT="__init__()  [L170]&#10;绑定会话数据模型、行绘制器及选中动画" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_866" TEXT="λ@191:55  [L191:55]&#10;滚动会话列表时重算当前选中范围" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_867" TEXT="count()  [L195]&#10;取得会话列表的总行数" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_868" TEXT="set_reduce_motion()  [L198]&#10;按减少动态效果选项切换动画行为" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_869" TEXT="set_items()  [L201]&#10;替换会话列表数据并维护原有选中关系" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_870" TEXT="select_key()  [L211]&#10;按会话标识定位并选中对应行" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_871" TEXT="_on_current()  [L221]&#10;当前行改变时同步选中状态并通知主窗口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_872" TEXT="_move_selection()  [L229]&#10;调整列表选中高亮的目标位置" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_873" TEXT="_set_progress()  [L242]&#10;按动画进度计算高亮区域并刷新视图" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_874" TEXT="_update_sel_rect()  [L246]&#10;重新计算当前选中行的绘制矩形" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_875" TEXT="selection_rect_for()  [L265]&#10;返回指定会话项用于绘制选中效果的矩形" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_876" TEXT="_menu()  [L270]&#10;打开会话行右键菜单并分发选择的操作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_877" TEXT="class MessageModel  [L285]&#10;向聊天列表提供消息数据" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_878" TEXT="data()  [L286]&#10;按 Qt 数据角色返回某一消息行的信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_879" TEXT="notify()  [L300]&#10;通知视图某一消息行需要更新" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_880" TEXT="_bubble_radii()  [L306]&#10;按连续消息分组和方向计算气泡各角圆弧" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_881" TEXT="class MessageDelegate  [L312]&#10;计算气泡尺寸并绘制文字、附件和语音消息" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_882" TEXT="__init__()  [L313]&#10;初始化消息行绘制器、排版缓存及媒体状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_883" TEXT="apply_palette()  [L327]&#10;更新消息气泡与文字使用的主题颜色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_884" TEXT="invalidate()  [L331]&#10;让现有排版或绘制缓存失效" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_885" TEXT="reset_content()  [L334]&#10;清除与上一会话消息有关的布局和预览数据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_886" TEXT="sizeHint()  [L342]&#10;向 Qt 返回消息行排版后实际需要的尺寸" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_887" TEXT="layout_for()  [L375]&#10;按消息类型选择普通气泡或安全提示等布局" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_888" TEXT="_text_bounds()  [L386]&#10;测量文本换行后的边界及占用宽高" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_889" TEXT="_message_layout()  [L392]&#10;计算头像、气泡、正文、附件等各区域的位置" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_890" TEXT="_security_layout()  [L459]&#10;测算加密状态提示行的文字范围与排列" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_891" TEXT="paint()  [L485]&#10;按日期、输入状态、安全提示或正文类型绘制消息行" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_892" TEXT="_paint_chip()  [L521]&#10;绘制居中的日期或提示小标签" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_893" TEXT="_paint_typing()  [L536]&#10;绘制对方正在输入的状态提示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_894" TEXT="_paint_security()  [L551]&#10;绘制会话安全信息和相应标识" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_895" TEXT="_paint_message()  [L573]&#10;绘制聊天气泡、消息内容及发送状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_896" TEXT="_paint_attachment()  [L709]&#10;绘制文件、图片或视频附件及进度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_897" TEXT="_thumbnail()  [L762]&#10;取得适配目标显示面积的媒体缩略图" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_898" TEXT="_paint_voice()  [L778]&#10;绘制语音条、时长和播放状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_899" TEXT="_can_save()  [L846]&#10;根据附件类型及会话隐私等级判断能否保存" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_900" TEXT="_paint_media_actions()  [L854]&#10;在附件中绘制查看或另存等操作区域" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_901" TEXT="_tail_path()  [L888]&#10;构造消息气泡末端小尾巴的绘图路径" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_902" TEXT="class MessageList  [L903]&#10;维护消息滚动、点击和定位" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_903" TEXT="__init__()  [L913]&#10;建立聊天记录列表、代理与滚动事件处理" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_904" TEXT="set_private_media()  [L932]&#10;切换隐私媒体模式，清空旧缩略图和布局缓存" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_905" TEXT="set_messages()  [L939]&#10;把当前聊天的消息行填入列表并更新滚动位置" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_906" TEXT="items()  [L944]&#10;取得列表当前持有的消息对象" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_907" TEXT="notify_row()  [L947]&#10;只刷新指定消息所在的一行" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_908" TEXT="at_bottom()  [L950]&#10;判断视图是否已处于最新消息位置" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_909" TEXT="smooth_scroll_to_bottom()  [L954]&#10;将聊天记录平滑滚到最后一条" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_910" TEXT="λ@965:35  [L965:35]&#10;把动画插值转换为滚动条位置" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_911" TEXT="_on_scroll()  [L969]&#10;跟踪手动滚动，判断是否应继续跟随新消息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_912" TEXT="_on_range()  [L972]&#10;内容高度变化时按需要保持底部位置" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_913" TEXT="_attachment_action()  [L976]&#10;将点击位置解释为查看、播放或保存附件操作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_914" TEXT="mouseMoveEvent()  [L1004]&#10;根据鼠标下的附件交互区域更新指针反馈" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_915" TEXT="mousePressEvent()  [L1010]&#10;处理气泡内的附件、语音等点击动作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_916" TEXT="dragEnterEvent()  [L1019]&#10;判断拖入的内容能否作为聊天附件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_917" TEXT="dragMoveEvent()  [L1026]&#10;在拖动过程中更新是否允许放下文件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_918" TEXT="dropEvent()  [L1029]&#10;从放下事件中提取待发文件并通知窗口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_919" TEXT="contextMenuEvent()  [L1042]&#10;构建消息复制、回复、保存等上下文操作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_920" TEXT="resizeEvent()  [L1059]&#10;尺寸变化时重新计算消息布局与滚动范围" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_921" TEXT="group_flags()  [L1067]&#10;提取每条消息的头像、姓名、尾部和类型标记用于分组核对" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_922" TEXT="close_dialog.py&#10;向用户提供最小化、退出和取消三种关闭选择  (2 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_923" TEXT="class CloseDialog  [L10]&#10;收集最小化、退出或取消的关闭选择" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_924" TEXT="__init__()  [L13]&#10;构造最小化、退出和取消三种选择的关闭确认框" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_925" TEXT="λ@60:34  [L60:34]&#10;以最小化选项结束关闭确认框" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
          </node>
        </node>
        <node ID="ID_926" TEXT="engine_worker.py&#10;在 Qt 和异步应用会话间传递命令、音频和事件  (8 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_927" TEXT="class EngineWorker  [L15]&#10;在 Qt 后台线程运行应用会话并传递事件" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_928" TEXT="__init__()  [L30]&#10;保存连接和账号参数，创建跨线程命令及事件桥接对象" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_929" TEXT="config  [L54]&#10;取得工作线程使用的连接配置" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_930" TEXT="submit()  [L57]&#10;将主窗口的操作安全投递至后台命令队列" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_931" TEXT="stop_async()  [L68]&#10;向后台会话请求异步停止" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_932" TEXT="push_call_audio()  [L71]&#10;转交实时麦克风帧给当前后台会话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_933" TEXT="run()  [L76]&#10;在 Qt 工作线程中启动异步执行环境" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_934" TEXT="_main()  [L82]&#10;创建桌面会话并把后台事件转为 Qt 信号" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_935" TEXT="_reconnect()  [L99]&#10;把重新连接请求转给当前桌面会话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_936" TEXT="history.py&#10;统一历史记录和新消息的界面数据格式  (3 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_937" TEXT="message_item()  [L12]&#10;将持久化消息与显示状态组合成单条聊天行" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_938" TEXT="history_items()  [L25]&#10;合并历史及本地发送状态，生成带日期分隔的聊天行列表" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_939" TEXT="add()  [L32]&#10;把一条历史消息连同所需的日期分隔加入列表" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_940" TEXT="icons.py&#10;根据屏幕像素比绘制和缓存 SVG 图标  (5 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_941" TEXT="svg_source()  [L131]&#10;按图标名称和颜色生成 SVG 文本" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_942" TEXT="renderer()  [L141]&#10;将矢量图标加载到 Qt SVG 渲染器" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_943" TEXT="pixmap()  [L150]&#10;按尺寸和显示缩放生成图标位图" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_944" TEXT="icon()  [L167]&#10;创建可直接分配给 Qt 控件的图标" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_945" TEXT="paint_icon()  [L173]&#10;将矢量图标绘制到目标矩形" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_946" TEXT="list_views.py&#10;共用的列表模型、滚动、悬停和调色板行为  (14 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_947" TEXT="class ItemModel  [L15]&#10;维护列表项及更新通知" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_948" TEXT="__init__()  [L16]&#10;初始化公用列表的行数据容器" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_949" TEXT="rowCount()  [L20]&#10;返回指定父级下的有效行数" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_950" TEXT="item_at()  [L23]&#10;检查行号并取得对应的业务对象" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_951" TEXT="set_items()  [L26]&#10;以新条目重置列表模型" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_952" TEXT="data()  [L31]&#10;按显示角色和用户角色向视图提供数据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_953" TEXT="user_data()  [L41]&#10;提供子类可自定义的用户角色数据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_954" TEXT="class ItemDelegate  [L45]&#10;提供可复用的列表行绘制逻辑" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_955" TEXT="__init__()  [L46]&#10;为公用行代理准备主题和绘图上下文" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_956" TEXT="apply_palette()  [L51]&#10;向代理应用新主题并更新绘制参数" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_957" TEXT="class ItemList  [L56]&#10;处理列表滚动、选中和鼠标悬停" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_958" TEXT="configure()  [L57]&#10;将列表模型、绘制代理、选择行为与视图关联" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_959" TEXT="apply_palette()  [L67]&#10;把主题变化同步到列表及代理" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_960" TEXT="background()  [L81]&#10;提供普通列表所使用的背景色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_961" TEXT="class SidebarList  [L85]&#10;为侧栏列表配置专用交互" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_962" TEXT="background()  [L88]&#10;按主题返回侧栏专用背景色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_963" TEXT="mouseMoveEvent()  [L91]&#10;跟踪鼠标指向的侧栏行并更新悬停反馈" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_964" TEXT="leaveEvent()  [L98]&#10;移出侧栏后清除悬停行标记" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_965" TEXT="logic.py&#10;提供与窗口无关的输入、消息分组、日期和提示规则  (14 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_966" TEXT="class ChatItem  [L27]&#10;供聊天列表绘制和分组的一条消息数据" COLOR="#963646" STYLE="bubble">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
          </node>
          <node ID="ID_967" TEXT="security_hint()  [L49]&#10;按会话状态生成加密提示" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_968" TEXT="classify_row()  [L56]&#10;按消息内容判别普通、系统及特殊展示行" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_969" TEXT="_date_label()  [L64]&#10;将日期对象整理为相应的日期说明" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_970" TEXT="day_label()  [L78]&#10;为聊天历史生成当天或历史日期分隔文字" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_971" TEXT="list_clock()  [L82]&#10;将时间戳格式化为会话列表中的短时间" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_972" TEXT="message_clock()  [L86]&#10;为聊天消息生成显示时间" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_973" TEXT="encode_reply()  [L92]&#10;将引用内容和新正文组合成可发送的回复格式" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_974" TEXT="decode_reply()  [L99]&#10;把回复内容拆成引用片段和实际正文" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_975" TEXT="apply_message_groups()  [L106]&#10;按发言者与相邻消息决定头像、姓名和气泡尾部" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_976" TEXT="finalize_groups()  [L137]&#10;完成消息分组并返回整理后的列表" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_977" TEXT="drop_orphan_dates()  [L154]&#10;清除后方没有任何消息的孤立日期行" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_978" TEXT="composer_enter_action()  [L161]&#10;结合修饰键判断回车应发送还是换行" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_979" TEXT="composer_target_height()  [L178]&#10;按文本实际高度和上限计算编辑区目标高度" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_980" TEXT="hidden_key()  [L193]&#10;用会话、发送者、时间及正文构造本机隐藏记录的匹配键" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_981" TEXT="login_dialog.py&#10;收集注册、解锁、添加账号和连接所需的信息  (19 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_982" TEXT="class CampusBackdrop  [L26]&#10;适配窗口尺寸并绘制校园背景" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_983" TEXT="__init__()  [L28]&#10;加载校园插画并准备登录页背景" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_984" TEXT="resizeEvent()  [L42]&#10;窗口变化时更新背景图的展示范围" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_985" TEXT="source_rect()  [L48]&#10;根据可用宽高选择校园图的取景区域" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_986" TEXT="paintEvent()  [L65]&#10;将选定区域的校园插画绘制到窗口背景" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_987" TEXT="class LoginDialog  [L71]&#10;收集注册、解锁和设备授权输入" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_988" TEXT="__init__()  [L75]&#10;创建登录、注册、设备标识和更新相关控件" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_989" TEXT="label()  [L129]&#10;构造具有指定样式的表单标签" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_990" TEXT="edit()  [L138]&#10;统一创建登录或注册使用的输入框" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_991" TEXT="button()  [L151]&#10;创建登录页按钮并设置外观与回调" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_992" TEXT="λ@213:42  [L213:42]&#10;在添加账号与登录界面之间切换" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_993" TEXT="λ@216:45  [L216:45]&#10;注册时跳到确认口令，登录时直接提交" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_994" TEXT="λ@217:44  [L217:44]&#10;已有账号时跳到申请码，否则提交注册" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_995" TEXT="λ@219:51  [L219:51]&#10;切换本机账号后清空口令输入框" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_996" TEXT="resizeEvent()  [L222]&#10;按窗口尺寸调整登录表单和背景的排列" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_997" TEXT="_toggle_password()  [L235]&#10;切换本机口令的明文与掩码显示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_998" TEXT="_mode()  [L241]&#10;在登录和新建账号表单之间切换" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_999" TEXT="_copy_device()  [L280]&#10;把本机设备标识复制到剪贴板" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1000" TEXT="_submit()  [L285]&#10;核对当前输入并提交登录或注册请求" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1001" TEXT="set_busy()  [L317]&#10;在连接过程中锁定或恢复可用控件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1002" TEXT="set_error()  [L327]&#10;将登录或注册失败原因显示到表单中" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_1003" TEXT="main_window.py&#10;装配桌面页面，将点击、输入、拖放和后台事件连接起来  (176 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1004" TEXT="class ConnectionBanner  [L93]&#10;展示连接状态与恢复入口" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1005" TEXT="__init__()  [L94]&#10;准备显示连接状态和重试入口的顶部通知栏" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1006" TEXT="_set_height()  [L110]&#10;按动画值调整通知栏的可用高度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1007" TEXT="apply_palette()  [L113]&#10;刷新横幅的文字、图标和背景色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1008" TEXT="set_mode()  [L117]&#10;切换连接中、在线或断开等状态并控制提示条显隐" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1009" TEXT="_paint()  [L127]&#10;根据当前状态绘制连接横幅" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1010" TEXT="class MainWindow  [L139]&#10;编排各页面、交互命令、聊天显示与媒体控件" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1011" TEXT="__init__()  [L140]&#10;初始化主窗口、聊天状态、媒体控制器和各种界面事件" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1012" TEXT="λ@200:34  [L200:34]&#10;窗口就绪后恢复上次的会话" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1013" TEXT="λ@201:30  [L201:30]&#10;延后向工作线程请求用户列表" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1014" TEXT="_build()  [L203]&#10;组合导航、侧栏、聊天区、其他页面及悬浮控件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1015" TEXT="_build_rail()  [L237]&#10;创建左侧主导航的头像和各功能入口" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1016" TEXT="λ@260:33  [L260:33]&#10;根据导航按钮绑定的编号打开页面" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1017" TEXT="_build_sidebar()  [L264]&#10;创建会话列表、搜索框与可切换的侧栏页面" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1018" TEXT="λ@282:40  [L282:40]&#10;从侧栏回到会话页" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1019" TEXT="λ@300:41  [L300:41]&#10;搜索框变化后重启延时查询计时器" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1020" TEXT="_build_contacts()  [L338]&#10;构建联系人目录及对应的选择操作" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1021" TEXT="λ@349:28  [L349:28]&#10;请求删除指定好友" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1022" TEXT="λ@351:28  [L351:28]&#10;请求将指定用户加入黑名单" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1023" TEXT="λ@353:13  [L353:13]&#10;同意对方的好友申请" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1024" TEXT="λ@356:13  [L356:13]&#10;拒绝对方的好友申请" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1025" TEXT="λ@360:13  [L360:13]&#10;向选中用户发送不带附言的好友申请" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1026" TEXT="λ@363:13  [L363:13]&#10;接受指定群聊邀请" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1027" TEXT="λ@366:13  [L366:13]&#10;拒绝指定群聊邀请" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1028" TEXT="λ@369:13  [L369:13]&#10;提交对指定用户的入群批准" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1029" TEXT="λ@374:13  [L374:13]&#10;提交对指定用户的入群拒绝" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1030" TEXT="λ@379:13  [L379:13]&#10;向选中的群提交入群申请" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1031" TEXT="_build_chat()  [L386]&#10;组装聊天标题、消息列表、输入区和空白状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1032" TEXT="_build_chat_header()  [L418]&#10;放置当前对话头像、名称、安全标识和操作菜单" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1033" TEXT="_build_composer()  [L469]&#10;创建消息输入框、回复条、附件、表情和发送按钮" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1034" TEXT="_build_invite_bar()  [L503]&#10;创建处理新好友或群邀请的操作区域" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1035" TEXT="_build_extra_pages()  [L525]&#10;把联系人管理、朋友圈及相关内容接入页面栈" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1036" TEXT="λ@531:47  [L531:47]&#10;从朋友圈返回消息页" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1037" TEXT="λ@532:51  [L532:51]&#10;从朋友圈转到联系人页" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1038" TEXT="λ@535:13  [L535:13]&#10;把文字、图片和可见范围交给后台发布" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1039" TEXT="λ@540:13  [L540:13]&#10;提交动态的点赞操作" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1040" TEXT="λ@543:13  [L543:13]&#10;按动态编号提交评论正文" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1041" TEXT="λ@546:13  [L546:13]&#10;请求删除指定动态" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1042" TEXT="_build_overlays()  [L549]&#10;初始化语音、附件、提示及呼叫等浮层" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1043" TEXT="λ@580:49  [L580:49]&#10;将拒接命令交给通话后台" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1044" TEXT="λ@581:49  [L581:49]&#10;将挂断命令交给通话后台" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1045" TEXT="_install_shortcuts()  [L585]&#10;为搜索、返回等操作绑定键盘快捷键" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1046" TEXT="λ@593:38  [L593:38]&#10;通过快捷操作应用对应的主题" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1047" TEXT="_build_menu()  [L596]&#10;创建侧栏菜单的入口和点击行为" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1048" TEXT="λ@630:33  [L630:33]&#10;根据菜单项绑定的编号显示页面" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1049" TEXT="_toggle_menu()  [L637]&#10;在主菜单和原侧栏内容之间切换" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1050" TEXT="_build_settings()  [L644]&#10;创建设置页面并连接资料、主题和隐私操作" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1051" TEXT="λ@646:34  [L646:34]&#10;退出设置后回到进入前的页面" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1052" TEXT="λ@649:35  [L649:35]&#10;将修改后的资料提交到后台" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1053" TEXT="λ@650:35  [L650:35]&#10;将隐私设置提交到后台" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1054" TEXT="_edit_my_profile()  [L654]&#10;切换到设置中的个人资料编辑区" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1055" TEXT="eventFilter()  [L658]&#10;拦截控件事件以处理窗口交互、弹层和输入行为" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1056" TEXT="_place_overlays()  [L670]&#10;根据当前可用空间安排各悬浮控件的位置" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1057" TEXT="_place_call_overlay()  [L681]&#10;调整通话浮层的位置与显示范围" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1058" TEXT="_connect_worker()  [L693]&#10;将后台信号连接到主窗口各类状态处理槽" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1059" TEXT="apply_theme()  [L706]&#10;按选定主题立即更新或渐变切换配色" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1060" TEXT="step()  [L729]&#10;在主题动画的每一步计算中间配色并应用" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1061" TEXT="λ@738:31  [L738:31]&#10;主题动画结束时切换到目标色板" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1062" TEXT="_set_palette()  [L742]&#10;把新颜色分配给导航、列表、气泡和当前页面" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1063" TEXT="_leave_moments()  [L796]&#10;离开朋友圈时通知后台停止页面相关刷新" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1064" TEXT="_show_page()  [L801]&#10;切换主工作区，更新所选导航和当前页面的数据需求" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1065" TEXT="set_reduce_motion()  [L842]&#10;统一切换窗口、列表等控件的动画偏好" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1066" TEXT="update_snapshot()  [L850]&#10;接收后台快照，同步个人资料、会话、联系人和计数" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1067" TEXT="rebuild_conversations()  [L900]&#10;按当前数据重新生成排序后的会话列表" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1068" TEXT="known_people()  [L904]&#10;从最新快照整理可供选择的联系人" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1069" TEXT="rebuild_contacts()  [L908]&#10;根据更新后的好友和群资料重建联系人目录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1070" TEXT="_fill_people()  [L917]&#10;将整理好的联系人信息装入目录控件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1071" TEXT="_dm_allowed()  [L924]&#10;检查指定用户是否具备继续私聊的好友关系" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1072" TEXT="_refresh_badges()  [L932]&#10;重新统计未读和待办并同步导航角标" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1073" TEXT="conv_title()  [L943]&#10;由会话标识与本地资料获取适合显示的标题" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1074" TEXT="_activate_key()  [L946]&#10;按用户选中的会话标识打开对应内容" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1075" TEXT="_activate_contact()  [L960]&#10;从联系人目录选择目标并进入对应操作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1076" TEXT="_dm_peer()  [L967]&#10;从私聊会话键中提取对端账号" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1077" TEXT="_latest_thread()  [L970]&#10;确定与某好友最近使用的独立会话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1078" TEXT="_open_friend_chat()  [L973]&#10;打开好友已有的聊天或创建可用私聊" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1079" TEXT="_open_secret_chat()  [L987]&#10;为指定联系人新建或打开私密等级的聊天" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1080" TEXT="open_conversation()  [L991]&#10;切换当前聊天，整理输入状态并请求相应历史" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1081" TEXT="update_header()  [L1041]&#10;同步当前会话名称、头像和隐私等标题栏信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1082" TEXT="_invite_accept()  [L1106]&#10;对当前入群邀请或群主审批选择同意" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1083" TEXT="_invite_reject()  [L1109]&#10;对当前入群邀请或群主审批选择拒绝" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1084" TEXT="_answer_invitation()  [L1112]&#10;读取当前待办的邀请编号，分别提交受邀人决定或群主审批" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1085" TEXT="_open_known_group()  [L1128]&#10;定位并显示已记录的群聊天" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1086" TEXT="show_history()  [L1132]&#10;把后台返回的历史行装入当前聊天并定位滚动位置" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1087" TEXT="λ@1153:30  [L1153:30]&#10;历史记录加载完毕后直接滚到末尾" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1088" TEXT="append_message()  [L1156]&#10;追加一条消息，更新连续气泡分组及未读提示" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1089" TEXT="λ@1191:34  [L1191:34]&#10;加入新消息后按动效偏好滚到末尾" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1090" TEXT="_animate_item()  [L1199]&#10;为新出现的消息行启动过渡动画" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1091" TEXT="step()  [L1206]&#10;按当前动画值刷新对应的消息行" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1092" TEXT="_row_of()  [L1216]&#10;定位消息对象在当前列表中的行号" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1093" TEXT="_on_bubble_state()  [L1222]&#10;在气泡状态变化后清理对应缓存并仅重绘该行" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1094" TEXT="_play_switch()  [L1228]&#10;为切换到的会话启动淡入效果" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1095" TEXT="step()  [L1241]&#10;按过渡进度改变消息列表的不透明度" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1096" TEXT="done()  [L1246]&#10;清除已结束的会话切换效果" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1097" TEXT="_queue_send()  [L1255]&#10;建立本地发送占位和消息标识，提交后台发送命令" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1098" TEXT="send_current()  [L1260]&#10;读取输入内容及回复信息，发出当前消息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1099" TEXT="on_message_state()  [L1298]&#10;同步发送中、失败和已提交等状态到对应气泡" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1100" TEXT="on_file_progress()  [L1307]&#10;按文件标识更新附件传输进度和展示状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1101" TEXT="on_incoming()  [L1317]&#10;按入站事件类型更新当前聊天、会话摘要或其他界面" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1102" TEXT="set_peer_typing()  [L1384]&#10;刷新对端输入状态并控制提示的有效时间" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1103" TEXT="λ@1398:38  [L1398:38]&#10;更新正在输入提示后将列表定位到底部" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1104" TEXT="_sync_typing_visibility()  [L1402]&#10;检查当前会话是否应展示正在输入动画" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1105" TEXT="_on_typing_phase()  [L1407]&#10;更新输入提示动画的当前帧" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1106" TEXT="perform_search()  [L1413]&#10;根据检索内容触发本地查找并处理清空状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1107" TEXT="show_search_results()  [L1437]&#10;接收与查询关联的匹配记录并渲染" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1108" TEXT="_render_search()  [L1450]&#10;将匹配会话与历史命中项组织成搜索列表" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1109" TEXT="_compose_menu()  [L1457]&#10;弹出发起私聊或创建群聊的操作菜单" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1110" TEXT="new_chat()  [L1469]&#10;选择联系人并新建聊天" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1111" TEXT="new_group()  [L1478]&#10;收集群名和候选成员，向后台发起建群请求" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1112" TEXT="_invite_friend()  [L1490]&#10;过滤群成员和已有邀请，选中好友并确认后发送邀请" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1113" TEXT="_pick_people()  [L1521]&#10;显示人员选择器并返回确认的目标名单" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1114" TEXT="show_fingerprint()  [L1530]&#10;定位当前好友的身份指纹并打开核对界面" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1115" TEXT="_show_fingerprint_card()  [L1534]&#10;在独立面板中展示可当面比对的身份指纹" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1116" TEXT="_copy_fingerprint()  [L1569]&#10;将选定指纹复制到系统剪贴板" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1117" TEXT="on_action_result()  [L1573]&#10;按后台操作类型处理成功结果或失败提示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1118" TEXT="on_connection()  [L1647]&#10;将中继连接和重连状态同步到窗口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1119" TEXT="on_fatal()  [L1665]&#10;展示工作线程报告的致命错误并处理退出" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1120" TEXT="show_toast()  [L1668]&#10;显示短时操作反馈，安排自动隐藏" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1121" TEXT="λ@1689:39  [L1689:39]&#10;保留提示动画的回调位置，当前分支不会修改透明度" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1122" TEXT="_refresh_send()  [L1694]&#10;依据草稿和录音状态切换发送按钮功能与提示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1123" TEXT="_has_outgoing_draft()  [L1701]&#10;检查当前输入区是否已有待发文字、回复或附件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1124" TEXT="_composer_pressed()  [L1704]&#10;根据草稿状况决定按下时是否开始长按录音" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1125" TEXT="_composer_released()  [L1713]&#10;松开按钮时判断完成录音还是提交现有草稿" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1126" TEXT="_voice_blocked_reason()  [L1721]&#10;检查目标会话能否录音并返回阻止原因" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1127" TEXT="_microphone_allowed()  [L1734]&#10;核查麦克风权限，需要时异步请求系统授权" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1128" TEXT="resolved()  [L1745]&#10;处理系统返回的麦克风授权决定" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1129" TEXT="_accept_call()  [L1753]&#10;取得麦克风权限后向后台确认接听" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1130" TEXT="_begin_recording()  [L1757]&#10;准备采音设备并进入按住说话界面" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1131" TEXT="_poll_hold()  [L1781]&#10;轮询按压位置、录制时长和音量" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1132" TEXT="_sync_voice_hold()  [L1797]&#10;将录音及上滑取消状态同步到提示条" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1133" TEXT="_hide_voice_hold()  [L1806]&#10;停止长按检查，隐藏录音提示并恢复输入框" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1134" TEXT="_cancel_voice()  [L1812]&#10;中止录音并丢弃本段声音" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1135" TEXT="_end_recording()  [L1818]&#10;结束采样，根据长度和取消手势决定是否提交" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1136" TEXT="_queue_voice()  [L1837]&#10;将录音数据与时长交给附件发送流程" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1137" TEXT="_toggle_emoji()  [L1878]&#10;打开或收起聊天表情面板" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1138" TEXT="_insert_emoji()  [L1888]&#10;把选择的表情插入到输入框光标所在位置" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1139" TEXT="_attach()  [L1893]&#10;调用文件选择器并进入发送确认" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1140" TEXT="_on_files_dropped()  [L1900]&#10;接收拖入的文件并交给待发确认处理" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1141" TEXT="_stage_path()  [L1907]&#10;检查待发路径、目标和预览，显示确认面板" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1142" TEXT="_clear_staged()  [L1947]&#10;清除暂存的附件选择并关闭预览" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1143" TEXT="_paste_image()  [L1957]&#10;把剪贴板图片转换为待确认的附件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1144" TEXT="_send_staged()  [L1976]&#10;用户确认后提交已暂存的文件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1145" TEXT="_ask_privacy_level()  [L2037]&#10;让用户选择本次聊天的隐私等级" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1146" TEXT="pick()  [L2063]&#10;记录对话框中选择的隐私级别" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1147" TEXT="λ@2067:32  [L2067:32]&#10;选择普通聊天等级 low" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1148" TEXT="λ@2068:32  [L2068:32]&#10;选择私密聊天等级 high" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1149" TEXT="_open_attachment()  [L2081]&#10;依据附件类别请求解密、预览或打开" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1150" TEXT="_save_attachment_item()  [L2084]&#10;将选定消息行的附件交给保存逻辑" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1151" TEXT="_download_attachment()  [L2087]&#10;发起附件下载或选择保存目标" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1152" TEXT="_bind_sent_attachment()  [L2090]&#10;将发送完成的附件数据补到已有消息气泡" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1153" TEXT="_find_file_item()  [L2102]&#10;按标识定位对应的文件消息行" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1154" TEXT="_drop_live_file()  [L2121]&#10;移除传输中的临时附件行并重排消息分组" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1155" TEXT="_upsert_incoming_file()  [L2133]&#10;创建或更新正在接收的文件气泡" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1156" TEXT="_more_menu()  [L2174]&#10;按会话类型展示邀请好友、核对指纹、置顶和静音等操作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1157" TEXT="_conv_menu()  [L2199]&#10;为选定会话构造相应的快捷菜单" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1158" TEXT="_focus_search()  [L2212]&#10;把输入焦点移到搜索框" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1159" TEXT="_back()  [L2222]&#10;从当前面板或会话返回上一级界面" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1160" TEXT="_jump_bottom()  [L2226]&#10;滚到最新消息并清理新消息提示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1161" TEXT="_retry()  [L2231]&#10;取回失败消息的原始参数并提交重试" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1162" TEXT="_copy_item()  [L2272]&#10;复制当前消息允许复制的内容" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1163" TEXT="_reply_to()  [L2276]&#10;把选中消息加入输入区的引用回复条" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1164" TEXT="_delete_item()  [L2283]&#10;在本机界面隐藏目标消息并更新相邻行" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1165" TEXT="message_group_flags()  [L2295]&#10;返回消息的分组标志供界面逻辑核对" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1166" TEXT="resizeEvent()  [L2298]&#10;窗口缩放时更新响应式布局和浮层位置" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1167" TEXT="_apply_responsive()  [L2310]&#10;按可用宽度调整会话列表与聊天区显示模式" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1168" TEXT="showEvent()  [L2330]&#10;窗口显示后按最终尺寸同步布局" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1169" TEXT="_stop_voice_playback()  [L2336]&#10;停止当前语音留言的播放和进度显示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1170" TEXT="keyPressEvent()  [L2339]&#10;处理窗口级键盘操作及弹层返回" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1171" TEXT="_call_title()  [L2353]&#10;按当前通话对端资料生成显示标题" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1172" TEXT="_dial_call()  [L2365]&#10;检查拨号条件和麦克风权限并呼叫好友" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1173" TEXT="on_call_state()  [L2386]&#10;将后台通话状态同步到浮层和音频设备" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1174" TEXT="on_call_audio()  [L2402]&#10;把远端解密音频交给通话播放器" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1175" TEXT="_on_call_pcm()  [L2407]&#10;将麦克风产生的 PCM 帧交给后台线程" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1176" TEXT="_start_call_media()  [L2414]&#10;开始当前实时通话的采集和播放" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1177" TEXT="_stop_call_media()  [L2426]&#10;释放通话录音和扬声器资源" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1178" TEXT="_show_call_note()  [L2430]&#10;在相应会话显示通话结束等事件记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1179" TEXT="busy_for_update()  [L2447]&#10;判断是否有尚不宜被安装更新打断的操作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1180" TEXT="closeEvent()  [L2451]&#10;在窗口关闭时处理媒体和界面资源回收" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1181" TEXT="_load_set()  [L2463]&#10;将已保存的 JSON 列表安全还原为字符串集合" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1182" TEXT="media.py&#10;将选中图片转换并压缩到协议允许的 JPEG 大小  (8 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1183" TEXT="_read_photo()  [L13]&#10;解码用户选择的图片并处理方向和输入尺寸" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1184" TEXT="_rgb_copy()  [L30]&#10;把图片转成适合 JPEG 编码的独立 RGB 图像" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1185" TEXT="_jpeg()  [L40]&#10;按目标质量将图像编码为 JPEG 字节" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1186" TEXT="avatar_photo()  [L51]&#10;读取并缩放到适合头像裁剪操作的原图" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1187" TEXT="crop_rect()  [L55]&#10;由归一化中心和边长计算原图内的正方形裁剪区域" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1188" TEXT="_portrait_jpeg()  [L65]&#10;依据头像尺寸和字节限制调整 JPEG 编码质量" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1189" TEXT="avatar_versions()  [L92]&#10;按选框裁剪并生成用于展示和列表的头像版本" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1190" TEXT="jpeg_token()  [L98]&#10;在尺寸和容量限制内压缩图片并编码为传输文本" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1191" TEXT="media_viewer.py&#10;展示图片与视频，处理保存操作和临时播放文件  (11 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1192" TEXT="class MediaViewer  [L19]&#10;统一处理附件预览、视频播放和保存" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1193" TEXT="__init__()  [L20]&#10;初始化附件预览器、视频打开状态及保存所需回调" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1194" TEXT="open()  [L27]&#10;根据附件类型和隐私级别选择图片预览、视频播放或其他操作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1195" TEXT="save()  [L72]&#10;处理用户的另存请求并选择允许的输出方式" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1196" TEXT="download()  [L90]&#10;向用户询问目标路径并调度附件导出" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1197" TEXT="_save_encrypted_copy()  [L98]&#10;导出不携带解密密钥的 ECV1 加密副本" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1198" TEXT="show_image()  [L115]&#10;在独立预览窗口展示已解密图片" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1199" TEXT="show_video()  [L140]&#10;处理得到的临时视频路径并准备播放" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1200" TEXT="λ@152:40  [L152:40]&#10;延时清理指定视频的临时播放文件" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1201" TEXT="_play()  [L154]&#10;创建媒体播放器、音频输出和播放窗口并安排结束清理" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1202" TEXT="λ@177:34  [L177:34]&#10;为当前视频保存加密副本" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1203" TEXT="on_error()  [L186]&#10;把媒体播放异常转成可读提示并处理失败状态" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
          </node>
        </node>
        <node ID="ID_1204" TEXT="moments.py&#10;显示、发布和互动朋友圈动态，协调图片及可见范围  (63 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1205" TEXT="_label()  [L31]&#10;创建可按样式表区分用途的文字标签" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1206" TEXT="_button()  [L42]&#10;创建动态页使用的文字操作按钮" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1207" TEXT="_glyph()  [L51]&#10;按当前主题及尺寸取得动作图标" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1208" TEXT="_tool()  [L56]&#10;建立附带图标和说明的小型工具按钮" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1209" TEXT="_image()  [L65]&#10;将动态中的图片内容解码成可供 Qt 绘制的图像" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1210" TEXT="_rounded()  [L76]&#10;按给定区域和圆角裁出适合时间线的图片" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1211" TEXT="class FeedTab  [L93]&#10;切换时间线显示范围" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1212" TEXT="__init__()  [L94]&#10;初始化动态分类标签及其选择状态" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1213" TEXT="λ@102:30  [L102:30]&#10;切换到当前动态标签页" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1214" TEXT="paintEvent()  [L104]&#10;绘制当前标签文字与选中指示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1215" TEXT="class _PostEdit  [L115]&#10;接受文字和粘贴内容的动态编辑框" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1216" TEXT="canInsertFromMimeData()  [L118]&#10;判断剪贴板内容能否作为图片或文本插入动态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1217" TEXT="insertFromMimeData()  [L121]&#10;将粘贴的图片交给选图逻辑，普通文字按编辑框规则插入" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1218" TEXT="class _EmojiTray  [L132]&#10;为发布及回复提供表情选择" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1219" TEXT="__init__()  [L135]&#10;准备表情选择器、关联输入框及关闭处理" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1220" TEXT="toggle()  [L152]&#10;在开关表情面板之间切换，保留目标编辑框" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1221" TEXT="_reveal()  [L158]&#10;根据触发控件所在位置显示表情选项" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1222" TEXT="dismiss()  [L165]&#10;收起表情浮层并结束本次选择" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1223" TEXT="_insert()  [L169]&#10;在原编辑框的光标位置插入所选表情" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1224" TEXT="class _ScopeButton  [L178]&#10;显示动态可见范围的选择入口" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1225" TEXT="paintEvent()  [L179]&#10;为可见范围按钮绘制对应的图标和文字" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1226" TEXT="class Composer  [L187]&#10;管理待发布的文字、图片和范围" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1227" TEXT="__init__()  [L190]&#10;建立动态输入框、发图、表情、可见范围和发布操作" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1228" TEXT="λ@215:13  [L215:13]&#10;按文本高度调整输入框，在 48 到 156 像素之间取值" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1229" TEXT="apply_palette()  [L261]&#10;更新动态输入区各控件的配色与图标" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1230" TEXT="_set_scope()  [L267]&#10;保存发布范围并同步显示的文字和图标" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1231" TEXT="_choose_scope()  [L273]&#10;弹出可选范围并应用用户选择" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1232" TEXT="λ@279:38  [L279:38]&#10;保存所选动态的可见范围" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1233" TEXT="_emojis()  [L283]&#10;切换动态正文使用的表情选择面板" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1234" TEXT="_pick()  [L286]&#10;打开系统图片选择窗口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1235" TEXT="_add_image()  [L292]&#10;处理选中或粘贴的图片并显示发布前预览" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1236" TEXT="_clear_image()  [L310]&#10;移除尚未发布的配图并恢复输入状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1237" TEXT="_refresh()  [L317]&#10;依据稿件内容和提交状态刷新可操作按钮" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1238" TEXT="_post()  [L324]&#10;检查动态草稿后提交正文、图片和可见范围" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1239" TEXT="finish()  [L333]&#10;按发布结果恢复按钮，仅在成功时清空草稿" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1240" TEXT="class Post  [L343]&#10;绘制单条动态并响应点赞、评论与删除" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1241" TEXT="__init__()  [L346]&#10;组装一条动态的作者资料、正文、图片、互动区与菜单" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1242" TEXT="λ@384:41  [L384:41]&#10;用当前动态编号通知主界面点赞" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1243" TEXT="sync()  [L418]&#10;在保留动态控件的情况下刷新点赞、评论等信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1244" TEXT="_fit_image()  [L456]&#10;根据时间线可用宽度缩放该条动态的图片" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1245" TEXT="resizeEvent()  [L460]&#10;动态行宽度变化时重新适配配图" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1246" TEXT="apply_palette()  [L465]&#10;刷新单条动态的主题和交互控件配色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1247" TEXT="_reply_emojis()  [L474]&#10;在该条动态的评论框打开或收起表情面板" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1248" TEXT="_check_comment()  [L480]&#10;检查评论内容是否允许提交并更新按钮状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1249" TEXT="_toggle_reply()  [L488]&#10;展开或收起评论输入区" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1250" TEXT="_submit()  [L496]&#10;提交当前动态下的评论文本" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1251" TEXT="_delete()  [L505]&#10;请求删除当前用户发布的动态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1252" TEXT="class Profile  [L515]&#10;展示个人资料与动态相关信息" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1253" TEXT="__init__()  [L516]&#10;创建时间线侧边资料及编辑入口" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1254" TEXT="λ@531:50  [L531:50]&#10;从个人资料区进入设置" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1255" TEXT="populate()  [L549]&#10;把本人资料和头像填入侧栏" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1256" TEXT="class MomentBoard  [L559]&#10;管理时间线、筛选、画廊和发布区域" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1257" TEXT="__init__()  [L567]&#10;组装动态发布框、筛选标签、时间线、空状态和资料栏" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1258" TEXT="_header()  [L620]&#10;创建朋友圈标题栏及检索入口" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1259" TEXT="λ@628:50  [L628:50]&#10;从动态页发出返回请求" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1260" TEXT="_sidebar()  [L653]&#10;创建资料侧栏及最近动态图片区域" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1261" TEXT="_empty_state()  [L677]&#10;生成无动态或无匹配结果时的提示界面" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1262" TEXT="_illustrate()  [L694]&#10;绘制空状态配图并适配显示缩放" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1263" TEXT="apply_palette()  [L718]&#10;同步时间线及其子控件的主题外观" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1264" TEXT="resizeEvent()  [L730]&#10;根据窗口宽度切换单栏和带资料侧栏的布局" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1265" TEXT="focus_search()  [L736]&#10;把焦点送往朋友圈搜索框" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1266" TEXT="set_context()  [L740]&#10;更新当前本人资料、好友及可见范围上下文" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1267" TEXT="set_loading()  [L750]&#10;显示或结束朋友圈正在同步的提示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1268" TEXT="set_moments()  [L755]&#10;用最新动态列表更新帖子控件，并移除已不可见的帖子" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1269" TEXT="_gallery()  [L779]&#10;同步最近带图动态的缩略图，复用未变化的内容" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1270" TEXT="λ@792:46  [L792:46]&#10;用图片绑定的动态编号定位原帖" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1271" TEXT="_locate()  [L802]&#10;从缩略图定位并滚动到对应动态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1272" TEXT="_select()  [L808]&#10;切换最新、本人或赞过等时间线范围" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1273" TEXT="_filter()  [L813]&#10;按当前选择及关键词过滤动态，并更新空状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1274" TEXT="_empty_action()  [L840]&#10;按当前情况清空过滤条件或打开联系人入口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1275" TEXT="finish()  [L851]&#10;把后台社交操作结果交还给相应的发布或互动控件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_1276" TEXT="moments_style.py&#10;定义朋友圈页面内的主题样式  (1 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1277" TEXT="timeline_style()  [L6]&#10;根据主题色生成朋友圈发布框、动态、评论和资料区域的样式表" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1278" TEXT="people.py&#10;生成通讯录、按姓名筛选并选择一个或多个联系人  (51 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1279" TEXT="class DirectoryEntry  [L41]&#10;保存通讯录的分组或联系人条目" COLOR="#963646" STYLE="bubble">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
          </node>
          <node ID="ID_1280" TEXT="section_letter()  [L50]&#10;按联系人显示名确定目录索引字母" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1281" TEXT="suggest_group_name()  [L60]&#10;根据所选成员生成可编辑的默认群名" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1282" TEXT="build_directory()  [L70]&#10;汇总联系人并按名称和字母分节排列" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_1283" TEXT="λ@91:39  [L91:39]&#10;将字母分组排序并把其他分组放在末尾" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1284" TEXT="λ@93:51  [L93:51]&#10;忽略大小写按联系人姓名排序" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1285" TEXT="class _DirectoryDelegate  [L112]&#10;绘制通讯录行" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1286" TEXT="__init__()  [L113]&#10;为目录行保存绘制依赖及交互状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1287" TEXT="sizeHint()  [L119]&#10;根据分组标题或联系人条目返回建议行高" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1288" TEXT="paint()  [L124]&#10;绘制目录分节、头像、姓名及多选状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1289" TEXT="class _DirectoryList  [L196]&#10;处理通讯录列表交互" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1290" TEXT="__init__()  [L205]&#10;绑定联系人模型、绘制代理和点击事件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1291" TEXT="set_entries()  [L217]&#10;以最新目录条目替换当前数据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1292" TEXT="entries()  [L221]&#10;读取目录当前展示的条目" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1293" TEXT="scroll_to_letter()  [L224]&#10;把对应首字母的第一个分节滚入视图" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1294" TEXT="_click()  [L230]&#10;区分分节和联系人行，转交单击操作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1295" TEXT="contextMenuEvent()  [L235]&#10;按选中联系人生成上下文菜单" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1296" TEXT="class LetterRail  [L257]&#10;按首字母快速定位联系人" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1297" TEXT="__init__()  [L260]&#10;准备快速跳转用的字母索引条" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1298" TEXT="set_letters()  [L267]&#10;用当前目录实际包含的字母刷新索引" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1299" TEXT="apply_palette()  [L271]&#10;更新索引字母及高亮配色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1300" TEXT="_letter_at()  [L275]&#10;将鼠标纵向位置映射为对应的字母" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1301" TEXT="mousePressEvent()  [L283]&#10;根据按下位置发出目录跳转请求" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1302" TEXT="mouseMoveEvent()  [L288]&#10;拖动时连续定位不同首字母" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1303" TEXT="paintEvent()  [L295]&#10;按可用高度绘制字母及当前选择效果" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1304" TEXT="class ContactBook  [L312]&#10;管理联系人目录、查找与选择" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1305" TEXT="__init__()  [L323]&#10;组合联系人列表、字母索引条和跳转提示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1306" TEXT="set_multi()  [L354]&#10;在单个联系人打开和多人勾选模式之间切换" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1307" TEXT="set_entries()  [L357]&#10;刷新联系人目录并重建可用首字母" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1308" TEXT="entries()  [L369]&#10;提供当前联系人条目给外部调用者" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1309" TEXT="count()  [L372]&#10;取得联系人列表的条目数量" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1310" TEXT="checked_names()  [L375]&#10;返回已勾选的账号名集合" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1311" TEXT="toggle()  [L378]&#10;切换指定账号的勾选状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1312" TEXT="apply_palette()  [L391]&#10;把新的主题同步到联系人目录与索引控件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1313" TEXT="set_reduce_motion()  [L402]&#10;设置目录操作是否使用过渡动画" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1314" TEXT="scroll_to_letter()  [L405]&#10;让目录定位到指定首字母分节" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1315" TEXT="resizeEvent()  [L408]&#10;窗口变化时调整索引条和浮动提示的位置" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1316" TEXT="hideEvent()  [L416]&#10;离开目录时收起临时跳转提示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1317" TEXT="_jump()  [L421]&#10;执行索引跳转并短暂显示对应字母" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1318" TEXT="_activate()  [L432]&#10;按当前单双选模式打开联系人或改变选择" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1319" TEXT="class _ChipStrip  [L444]&#10;显示已选中的人员并允许移除" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1320" TEXT="__init__()  [L449]&#10;创建用于展示已选人员的横向区域" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1321" TEXT="set_names()  [L459]&#10;把已选人员名单更新为可移除的姓名标签" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1322" TEXT="λ@473:36  [L473:36]&#10;通知选择器移除点击的姓名标签" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
          </node>
          <node ID="ID_1323" TEXT="class PeoplePicker  [L479]&#10;完成单人或多人选择并返回结果" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1324" TEXT="__init__()  [L482]&#10;建立人员搜索框、名单、群名输入及选择确认区" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1325" TEXT="λ@517:35  [L517:35]&#10;联系人勾选发生变化时同步确认按钮" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1326" TEXT="_refresh()  [L549]&#10;按关键词和当前选择状态更新候选目录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1327" TEXT="visible_names()  [L556]&#10;取得过滤后仍可见的候选人用户名" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1328" TEXT="selected()  [L559]&#10;返回已经确认或选中的人员名单" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1329" TEXT="toggle()  [L562]&#10;在人数上限内切换某个候选人的选中状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1330" TEXT="group_name()  [L572]&#10;读取用户填写的群名或自动建议值" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1331" TEXT="_show_limit()  [L576]&#10;提示本次选择已经达到成员数量限制" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1332" TEXT="_sync_button()  [L579]&#10;依据已选人数和输入状态更新确认按钮" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1333" TEXT="_pick_one()  [L591]&#10;单选模式中选定一人并完成选择" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1334" TEXT="_enter()  [L596]&#10;处理在检索框或目录按回车的选择动作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1335" TEXT="_finish()  [L605]&#10;验证选择条件并确认返回结果" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1336" TEXT="people_from_snapshot()  [L611]&#10;从桌面数据快照提取供人员选择器使用的资料" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1337" TEXT="playback.py&#10;管理单条语音消息的播放与停止  (8 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1338" TEXT="class VoicePlayback  [L16]&#10;管理语音留言播放和进度回传" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1339" TEXT="__init__()  [L17]&#10;建立语音留言播放状态、设备及进度计时器" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1340" TEXT="toggle()  [L28]&#10;同一条留言再次点击时停止，切换留言时请求其音频" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1341" TEXT="accept()  [L49]&#10;接收异步解密结果，确认仍是当前目标才播放" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1342" TEXT="_item_by_key()  [L62]&#10;按消息键查找仍在列表中的语音条" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1343" TEXT="_play_pcm()  [L68]&#10;把 PCM 字节送入指定音频输出设备" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1344" TEXT="_poll()  [L94]&#10;按播放位置更新进度，检测是否已播放完成" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1345" TEXT="_set_ratio()  [L110]&#10;把播放比例更新到对应消息并通知重绘" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1346" TEXT="stop()  [L116]&#10;停止计时和播放并清理语音条状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_1347" TEXT="portrait_book.py&#10;为会话内的联系人与列表提供统一的头像查询  (7 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1348" TEXT="class PortraitBook  [L13]&#10;为同一账号下的列表和控件缓存头像" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1349" TEXT="__init__()  [L16]&#10;初始化本机头像缓存、版本表及待请求集合" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1350" TEXT="set_online()  [L27]&#10;根据连接是否可用决定能否请求远端头像" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1351" TEXT="sync()  [L33]&#10;用最新联系人快照更新头像版本并移除过期缓存" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1352" TEXT="_current()  [L49]&#10;核对当前头像版本与请求版本是否一致" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1353" TEXT="resolve()  [L53]&#10;返回已缓存头像，缺失时按需安排后台读取" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1354" TEXT="received()  [L70]&#10;收到头像后复核请求是否过期，再缓存并通知刷新" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1355" TEXT="clear()  [L86]&#10;清除头像缓存和未完成请求标记" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_1356" TEXT="releases.py&#10;从 GitHub 正式发布中按平台、架构与版本选择更新  (5 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1357" TEXT="version()  [L18]&#10;校验正式版版本号格式并转换为可比较的整数元组" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1358" TEXT="package_type()  [L24]&#10;根据操作系统与 CPU 架构选择 MSI 或对应 DMG 后缀" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1359" TEXT="class Release  [L34]&#10;保存已匹配安装包的版本、名称、大小和校验摘要" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1360" TEXT="number  [L42]&#10;从版本标签提取不含前缀的可读版本号" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1361" TEXT="download  [L46]&#10;按固定仓库、发布标签和附件名构造下载地址" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1362" TEXT="select_release()  [L50]&#10;解析正式发布信息，比较版本并验证唯一安装包的大小及 SHA-256 字段" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1363" TEXT="self_check.py&#10;检查安装成品，避免访问已保存的用户凭据  (1 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1364" TEXT="check_install()  [L14]&#10;在隔离环境检查登录界面资源、多媒体、密钥库和打包边界，可选核对服务连接" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1365" TEXT="settings.py&#10;维护个人资料、头像、隐私和外观的独立设置状态  (62 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1366" TEXT="_label()  [L27]&#10;创建设置页中的说明或字段标题" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1367" TEXT="_button()  [L36]&#10;创建带有页面样式标识的操作按钮" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1368" TEXT="_divider()  [L44]&#10;生成分隔设置区块的细线" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1369" TEXT="class _Color  [L50]&#10;预览可选的头像底色" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1370" TEXT="__init__()  [L51]&#10;记录头像候选颜色及控件状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1371" TEXT="paintEvent()  [L60]&#10;绘制颜色样本及其当前选中标记" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1372" TEXT="class _Theme  [L76]&#10;使用真实主题颜色绘制缩小的聊天预览" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1373" TEXT="__init__()  [L79]&#10;配置一个可供选择的主题预览项" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1374" TEXT="paintEvent()  [L89]&#10;绘制主题缩略效果和选中状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1375" TEXT="class _Form  [L119]&#10;跟踪表单改动并等待服务器确认" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1376" TEXT="__init__()  [L124]&#10;初始化表单的已保存值、编辑状态和反馈区" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1377" TEXT="note()  [L151]&#10;显示当前表单的保存提示或错误信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1378" TEXT="update_form()  [L158]&#10;按字段是否改变及输入检查结果更新表单按钮" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1379" TEXT="sync()  [L171]&#10;接收服务端最新值并与当前编辑状态同步" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1380" TEXT="merge_changes()  [L187]&#10;合并可更新字段，保护用户尚未提交的修改" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1381" TEXT="reset()  [L194]&#10;丢弃本次编辑并还原已保存值" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1382" TEXT="begin()  [L199]&#10;保存前记录本次提交内容并进入等待状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1383" TEXT="finish()  [L210]&#10;根据保存响应恢复操作并更新基线与提示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1384" TEXT="problem()  [L224]&#10;提供表单级校验结果供子类实现" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1385" TEXT="normalize()  [L227]&#10;提供表单输入规范化入口供具体设置项实现" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1386" TEXT="values()  [L230]&#10;定义取得当前表单值的通用接口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1387" TEXT="restore()  [L233]&#10;定义把指定值写回控件的通用入口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1388" TEXT="class _Profile  [L237]&#10;编辑昵称、简介与头像" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1389" TEXT="__init__()  [L238]&#10;建立昵称、简介、头像和颜色编辑区域" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1390" TEXT="λ@283:36  [L283:36]&#10;将选中色块设为预设头像" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1391" TEXT="_field()  [L304]&#10;创建个人资料表单里的标签和输入控件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1392" TEXT="normalize()  [L315]&#10;将个人资料整理为表单所需的默认值和格式" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1393" TEXT="values()  [L320]&#10;收集当前昵称、简介及头像选择等编辑值" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1394" TEXT="sync()  [L325]&#10;同步本人资料并保留仍在处理的头像状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1395" TEXT="merge_changes()  [L330]&#10;把外部资料变更与本地尚未保存的字段合并" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1396" TEXT="restore()  [L336]&#10;用保存的资料恢复文字、图片及颜色选择" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1397" TEXT="problem()  [L349]&#10;检查资料填写和头像处理是否符合提交条件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1398" TEXT="_edited()  [L356]&#10;在用户编辑后标记改动并更新保存入口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1399" TEXT="_use()  [L369]&#10;切换自定义头像和默认字母头像的显示与工具" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1400" TEXT="_photo_note()  [L383]&#10;按当前图片处理状态更新头像说明文字" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1401" TEXT="_default()  [L393]&#10;还原默认头像和可选配色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1402" TEXT="_pick_avatar()  [L396]&#10;选择本机图片并启动异步头像处理" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1403" TEXT="_prepared()  [L411]&#10;接收图片处理结果，显示可裁剪图片或失败原因" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1404" TEXT="_adjust()  [L420]&#10;对当前已选图片重新调整裁剪范围" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1405" TEXT="_crop_photo()  [L423]&#10;打开裁剪对话框，按确认的选框生成头像版本" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1406" TEXT="apply_palette()  [L435]&#10;同步头像及资料编辑控件的主题外观" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1407" TEXT="_toggle()  [L442]&#10;构造带标题、说明和开关的隐私选项行" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1408" TEXT="class _Privacy  [L458]&#10;编辑好友申请、在线状态和动态可见性" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1409" TEXT="__init__()  [L461]&#10;建立好友确认、在线可见、搜索与朋友圈可见范围设置" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1410" TEXT="λ@472:36  [L472:36]&#10;隐私开关切换时刷新表单" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1411" TEXT="λ@480:45  [L480:45]&#10;按键操作后重新计算隐私表单状态" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1412" TEXT="normalize()  [L489]&#10;为隐私字段补齐默认值并规范化各项取值" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1413" TEXT="values()  [L494]&#10;采集开关及可见范围，组成隐私更新参数" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1414" TEXT="restore()  [L499]&#10;把已保存的隐私选项写回开关和选择控件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1415" TEXT="class SettingsPage  [L505]&#10;组织个人资料、隐私、外观与版本设置" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1416" TEXT="__init__()  [L512]&#10;创建设置导航、外观、个人资料和隐私页面" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1417" TEXT="λ@524:49  [L524:49]&#10;发出退出设置页的信号" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1418" TEXT="λ@536:50  [L536:50]&#10;切换到对应设置标签" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1419" TEXT="λ@559:43  [L559:43]&#10;资料修改后更新标签上的未保存提示" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1420" TEXT="λ@560:43  [L560:43]&#10;隐私修改后更新标签上的未保存提示" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1421" TEXT="_appearance()  [L568]&#10;构造主题切换和减少动画的外观选项" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1422" TEXT="λ@580:36  [L580:36]&#10;通知窗口切换为选中的主题" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1423" TEXT="_add_page()  [L590]&#10;将指定设置子页加入导航和内容容器" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1424" TEXT="select()  [L615]&#10;切换当前的设置子页并同步导航状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1425" TEXT="_label_tab()  [L619]&#10;依据子页名称和是否有未保存更改调整标签" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1426" TEXT="_arrange()  [L627]&#10;根据可用空间安排导航、预览和表单" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1427" TEXT="resizeEvent()  [L653]&#10;窗口尺寸改变后更新设置页面布局" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1428" TEXT="apply_palette()  [L657]&#10;将所选主题应用到所有设置子页" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1429" TEXT="_restyle()  [L670]&#10;重新生成并应用设置相关的样式表" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1430" TEXT="_save_profile()  [L678]&#10;校验并提交当前用户的资料变更" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1431" TEXT="_save_privacy()  [L686]&#10;提交当前隐私表单的选项" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1432" TEXT="finish()  [L691]&#10;把后台保存结果转给对应的资料或隐私表单" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1433" TEXT="sync()  [L695]&#10;从最新桌面快照同步设置页中显示的资料和偏好" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_1434" TEXT="settings_style.py&#10;管理设置页专用的配色和间距  (1 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1435" TEXT="settings_style()  [L6]&#10;依据主题颜色生成设置导航、表单和保存提示的 Qt 样式" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1436" TEXT="sidebar.py&#10;按会话快照生成侧栏列表与搜索结果  (12 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1437" TEXT="class ConvItem  [L12]&#10;将会话标题、时间和摘要组合为侧栏数据" COLOR="#963646" STYLE="bubble">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
          </node>
          <node ID="ID_1438" TEXT="split_request()  [L26]&#10;从申请类会话标识中拆出请求双方或目标信息" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1439" TEXT="conversation_title()  [L31]&#10;结合私聊、群或待办类型生成侧栏标题" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1440" TEXT="invite_note()  [L43]&#10;显示邀请人并提示是否还需要群主同意" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1441" TEXT="request_note()  [L50]&#10;向群主说明谁邀请谁、受邀人是否同意或是否需要补签" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1442" TEXT="waiting_note()  [L60]&#10;区分已申请、已同意等待群主和已获批准等待同步" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1443" TEXT="group_action_item()  [L66]&#10;为邀请、群主审批或等待中的会话查找相应待办" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1444" TEXT="resolve_group_action()  [L77]&#10;待办结束后切到已加入的群、显示等待进度或关闭过期入口" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1445" TEXT="_row()  [L87]&#10;组装单行会话需要的名称、摘要、时间和状态属性" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1446" TEXT="conversation_items()  [L94]&#10;合并最近聊天与申请，按规则为侧栏排序" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_1447" TEXT="sort_key()  [L117]&#10;为单个会话生成稳定的排序依据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1448" TEXT="search_items()  [L136]&#10;从会话和历史命中构造去重后的搜索条目" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_1449" TEXT="add()  [L143]&#10;将一个符合条件的结果加入搜索列表并跳过重复项" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_1450" TEXT="styles.py&#10;保留旧版样式导入入口，实际定义已迁到 theme.py  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1451" TEXT="theme.py&#10;管理主题色板、字体、控件间距和主题过渡  (7 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1452" TEXT="class Palette  [L24]&#10;保存应用界面的一组主题颜色" COLOR="#963646" STYLE="bubble">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
          </node>
          <node ID="ID_1453" TEXT="_p()  [L68]&#10;用给定颜色参数构建一套主题调色板" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1454" TEXT="_hex_to_rgb()  [L184]&#10;把十六进制颜色拆成 RGB 分量" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1455" TEXT="_rgb_to_hex()  [L189]&#10;把三个 RGB 分量编码为十六进制颜色" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1456" TEXT="lerp_color()  [L193]&#10;在两种颜色间按进度计算过渡色" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1457" TEXT="lerp_palette()  [L200]&#10;逐项混合两套调色板，形成当前过渡帧" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1458" TEXT="next_theme()  [L217]&#10;按预设顺序切换到下一个主题" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1459" TEXT="stylesheet()  [L225]&#10;根据主题参数生成窗口和常用控件的 Qt 样式表" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1460" TEXT="update_transfer.py&#10;处理更新请求、下载进度、超时和网络失败  (8 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1461" TEXT="class UpdateTransfer  [L18]&#10;异步拉取版本资料或安装包，并处理超时和完整性检查" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1462" TEXT="__init__()  [L24]&#10;初始化独立的 HTTPS 下载管理器、计时和状态信号" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1463" TEXT="λ@28:39  [L28:39]&#10;达到网络截止时间后结束传输并提示超时" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1464" TEXT="start()  [L34]&#10;为版本查询或安装包下载准备目标、校验器与超时" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1465" TEXT="_request()  [L57]&#10;按给定 HTTPS 地址发起请求并连接读取和完成回调" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1466" TEXT="_read()  [L71]&#10;分段读取元数据或写入临时安装包，限制大小并累计摘要" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1467" TEXT="_finished()  [L89]&#10;核对响应及受信任的重定向，校验完整性后提交文件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1468" TEXT="_fail()  [L131]&#10;终止失败的传输并通知错误原因" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1469" TEXT="cancel()  [L135]&#10;停止请求和超时计时，放弃未完成的下载文件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_1470" TEXT="updates.py&#10;在登录与聊天窗口检查、提示并下载客户端更新  (19 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1471" TEXT="class UpdateDialog  [L20]&#10;显示新版本、下载进度与安装操作" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1472" TEXT="__init__()  [L21]&#10;创建显示可用版本、更新说明、下载进度与操作按钮的对话框" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1473" TEXT="λ@46:32  [L46:32]&#10;在系统浏览器打开项目发布页" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
          </node>
          <node ID="ID_1474" TEXT="class DesktopUpdates  [L59]&#10;管理从检查发布到调用系统安装器的整个更新过程" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1475" TEXT="__init__()  [L62]&#10;初始化更新检查、下载状态和界面通知机制" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1476" TEXT="attach()  [L76]&#10;为更新提示绑定当前可见窗口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1477" TEXT="start()  [L87]&#10;启动桌面更新服务及计划检查" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1478" TEXT="stop()  [L91]&#10;取消正在执行的检查或下载并停止计时" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1479" TEXT="_automatic_check()  [L95]&#10;安排自动检查，避免打扰正在操作的用户" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1480" TEXT="_check()  [L101]&#10;请求 GitHub 上最新正式版本的信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1481" TEXT="open()  [L105]&#10;显示检查更新窗口并按当前状态决定是否发起请求" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1482" TEXT="λ@111:17  [L111:17]&#10;将自动检查更新的开关值写入本机设置" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1483" TEXT="_set()  [L118]&#10;统一修改更新阶段和提示信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1484" TEXT="_render()  [L122]&#10;按当前阶段刷新更新弹窗内的文字、按钮和进度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1485" TEXT="_notify()  [L142]&#10;向当前客户端窗口报告可用更新或下载状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1486" TEXT="_found()  [L146]&#10;处理版本比较结果并保存适配本机的更新包信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1487" TEXT="_progress()  [L159]&#10;显示安装包已下载的百分比" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1488" TEXT="_failed()  [L164]&#10;将检查或下载异常反馈给用户并允许后续重试" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1489" TEXT="_saved()  [L168]&#10;记录通过校验的安装包路径并提示下一步安装" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1490" TEXT="_action()  [L175]&#10;根据按钮所在阶段执行检查、下载或请求安装" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1491" TEXT="open_installer()  [L188]&#10;交由系统打开已经完成校验的安装包" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_1492" TEXT="voice_bar.py&#10;处理按住说话、录音计时及麦克风采集  (11 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1493" TEXT="class VoiceCapture  [L19]&#10;采集按住说话时的音频并计算录音长度" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1494" TEXT="__init__()  [L22]&#10;初始化语音留言采样缓存、音量及计时状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1495" TEXT="start()  [L29]&#10;开启麦克风输入并开始录音计时" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1496" TEXT="pull()  [L35]&#10;主动读取设备当前可用的音频" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1497" TEXT="_record()  [L38]&#10;缓存本段采样并更新音量显示依据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1498" TEXT="elapsed_ms()  [L47]&#10;返回当前录音已持续的毫秒数" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1499" TEXT="stop()  [L50]&#10;停止采集并整理已录制的音频结果" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1500" TEXT="class VoiceHoldBar  [L57]&#10;呈现录制、音量和松开取消的状态" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1501" TEXT="__init__()  [L60]&#10;建立长按录音时的时长、音量和上滑取消提示区" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1502" TEXT="apply_palette()  [L74]&#10;根据主题调整录音条配色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1503" TEXT="show_state()  [L82]&#10;同步当前时长、音量与松开取消状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1504" TEXT="paintEvent()  [L89]&#10;绘制录音提示、背景及计时文字" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1505" TEXT="_paint_levels()  [L124]&#10;按最新音量绘制录音强度标记" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_1506" TEXT="widgets.py&#10;复用头像、按钮、输入框、表情选择、提示和滚动组件  (125 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1507" TEXT="ui_font()  [L59]&#10;按大小和字重创建适配本机的界面字体" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1508" TEXT="avatar_colors()  [L81]&#10;按用户标识和已选配色生成头像前景与底色" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1509" TEXT="avatar_letter()  [L87]&#10;从姓名或账号提取默认头像字符" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1510" TEXT="preset_colors()  [L96]&#10;给资料页提供可供选择的头像预设颜色" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1511" TEXT="image_from_avatar()  [L109]&#10;把头像文本或引用转换成可显示的图像" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1512" TEXT="_read_avatar()  [L117]&#10;解码并缓存头像的图片内容" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1513" TEXT="clear_avatar_cache()  [L139]&#10;清除已解码的头像图像缓存" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1514" TEXT="paint_avatar()  [L143]&#10;绘制圆形图片或字母头像及可选状态标记" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1515" TEXT="class AvatarWidget  [L193]&#10;显示联系人头像和在线标记" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1516" TEXT="__init__()  [L194]&#10;初始化头像尺寸、用户信息和在线状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1517" TEXT="bind_portraits()  [L206]&#10;关联共享头像簿以复用照片和接收更新" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1518" TEXT="set_person()  [L211]&#10;绑定当前用户的头像、名称、颜色和在线信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1519" TEXT="paintEvent()  [L225]&#10;按当前资料在控件内绘制头像" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1520" TEXT="class IconButton  [L243]&#10;绘制通用图标按钮" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1521" TEXT="__init__()  [L244]&#10;创建支持图标、悬停和点击反馈的按钮" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1522" TEXT="get_scale()  [L270]&#10;取得当前图标绘制比例" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1523" TEXT="set_scale()  [L273]&#10;应用图标缩放值并触发重绘" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1524" TEXT="_set_hover()  [L279]&#10;调整按钮鼠标悬停的过渡进度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1525" TEXT="apply_colors()  [L283]&#10;更新图标、背景及交互颜色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1526" TEXT="enterEvent()  [L289]&#10;指针进入后启动悬停过渡" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1527" TEXT="leaveEvent()  [L293]&#10;指针移出后撤销悬停显示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1528" TEXT="mousePressEvent()  [L297]&#10;按下时缩小图标并转发点击事件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1529" TEXT="mouseReleaseEvent()  [L301]&#10;松开时恢复图标比例并处理点击结果" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1530" TEXT="_run()  [L305]&#10;将指定动画从当前值平滑过渡到目标值" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1531" TEXT="paintEvent()  [L311]&#10;按悬停和缩放程度绘制图标按钮" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1532" TEXT="class NavButton  [L333]&#10;表示主窗口导航入口" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1533" TEXT="__init__()  [L334]&#10;建立导航图标、当前页和未读标记状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1534" TEXT="set_active()  [L343]&#10;标记导航项是否对应当前工作区" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1535" TEXT="set_badge()  [L347]&#10;设置导航按钮的未读或待办提示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1536" TEXT="apply_nav()  [L351]&#10;按当前主题配置导航按钮外观" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1537" TEXT="paintEvent()  [L358]&#10;绘制导航选中态、图标及角标" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1538" TEXT="class MenuRow  [L383]&#10;呈现菜单中的单项操作" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1539" TEXT="__init__()  [L386]&#10;构造侧栏菜单的一行图标与文字" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1540" TEXT="set_active()  [L403]&#10;同步该菜单项的选中状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1541" TEXT="set_badge()  [L407]&#10;更新菜单行末的提示计数" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1542" TEXT="apply_nav()  [L411]&#10;用主题参数刷新菜单行图标与文字颜色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1543" TEXT="enterEvent()  [L419]&#10;指针进入时显示菜单行悬停反馈" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1544" TEXT="leaveEvent()  [L424]&#10;鼠标离开后撤销当前行的悬停效果" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1545" TEXT="paintEvent()  [L429]&#10;绘制菜单文字、图标、选中色及未读提示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1546" TEXT="class SendButton  [L458]&#10;根据输入状态呈现发送操作" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1547" TEXT="__init__()  [L459]&#10;初始化发送与长按录音共用按钮以及过渡动画" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1548" TEXT="get_scale()  [L485]&#10;返回发送按钮的当前缩放值" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1549" TEXT="set_scale()  [L488]&#10;修改发送按钮的绘制比例" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1550" TEXT="_set_morph()  [L494]&#10;设置麦克风与发送图标间的过渡程度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1551" TEXT="_set_hover()  [L498]&#10;记录发送按钮的悬停反馈进度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1552" TEXT="apply_palette()  [L502]&#10;更新发送和录音操作使用的主题颜色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1553" TEXT="set_recording()  [L510]&#10;根据录音开始或停止改变按钮外观" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1554" TEXT="set_active()  [L514]&#10;按是否有可发送的草稿切换发送与录音状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1555" TEXT="enterEvent()  [L536]&#10;指针进入发送按钮后显示悬停效果" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1556" TEXT="leaveEvent()  [L543]&#10;指针移出发送按钮后恢复外观" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1557" TEXT="mousePressEvent()  [L550]&#10;处理发送或录音按钮的按压反馈" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1558" TEXT="mouseReleaseEvent()  [L557]&#10;处理松开操作并还原按钮比例" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1559" TEXT="paintEvent()  [L564]&#10;结合录音、草稿与交互状态绘制发送控件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1560" TEXT="class FadeScrollBar  [L596]&#10;随滚动临时显示或淡出滚动条" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1561" TEXT="__init__()  [L599]&#10;创建支持淡入淡出的滚动条及定时器" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1562" TEXT="λ@609:42  [L609:42]&#10;等待一段时间后淡出滚动条" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_1563" TEXT="λ@611:35  [L611:35]&#10;滚动时暂时显示滚动条" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_1564" TEXT="sizeHint()  [L613]&#10;按照方向返回滚动条占用的建议尺寸" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1565" TEXT="_set_alpha()  [L618]&#10;改变滑块绘制时使用的不透明度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1566" TEXT="set_color()  [L622]&#10;更新滚动条使用的主题颜色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1567" TEXT="fade_to()  [L626]&#10;把滚动条渐变到期望的透明度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1568" TEXT="flash()  [L632]&#10;滚动时暂时显示滑块并安排延迟隐藏" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1569" TEXT="paintEvent()  [L636]&#10;依照滚动范围、当前位置和透明度绘制滑块" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1570" TEXT="install_overlay_scroll()  [L660]&#10;给指定滚动区域装配浮动滚动条和事件监听器" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_1571" TEXT="class Watcher  [L667]&#10;响应被监视控件的事件以同步覆盖式滚动条" COLOR="#963646" STYLE="bubble" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
              <node ID="ID_1572" TEXT="eventFilter()  [L668]&#10;监听滚动、悬停等事件并更新滑块显隐" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
          </node>
          <node ID="ID_1573" TEXT="class ComposerEdit  [L686]&#10;处理文字、键盘、输入法、粘贴和发送" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1574" TEXT="__init__()  [L692]&#10;配置多行消息编辑器及输入法预编辑状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1575" TEXT="_line()  [L710]&#10;通过当前字体度量求出单行文字高度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1576" TEXT="preedit_text()  [L713]&#10;取得输入法当前尚未确认的候选文字" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1577" TEXT="inputMethodEvent()  [L716]&#10;跟踪输入法预编辑和已确认文本，避免误发送" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1578" TEXT="inputMethodQuery()  [L725]&#10;为输入法提供当前编辑器所需的光标和文本查询结果" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1579" TEXT="keyPressEvent()  [L728]&#10;区分回车发送、换行及输入法仍在编辑等情况" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1580" TEXT="resizeEvent()  [L755]&#10;输入框宽度改变时重新计算换行和显示高度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1581" TEXT="_reflow()  [L759]&#10;根据文档实际行数更新编辑框高度与滚动需求" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1582" TEXT="insert_text()  [L775]&#10;在当前光标处插入外部选定的表情等文本" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1583" TEXT="class ReplyBar  [L780]&#10;显示正在回复的消息引用" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1584" TEXT="__init__()  [L783]&#10;建立引用回复预览及取消入口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1585" TEXT="apply_palette()  [L808]&#10;更新引用条的文字、强调色和背景" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1586" TEXT="set_reply()  [L818]&#10;填入被引用消息的作者及简短正文" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1587" TEXT="clear_reply()  [L825]&#10;移除当前引用内容并收起预览" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1588" TEXT="paintEvent()  [L831]&#10;绘制回复标记和引用文字" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1589" TEXT="class InputShell  [L841]&#10;为消息输入区绘制圆角背景" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1590" TEXT="__init__()  [L844]&#10;建立输入区域容器及焦点过渡状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1591" TEXT="_set_focus()  [L863]&#10;更新焦点动画进度并重绘外框" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1592" TEXT="eventFilter()  [L867]&#10;跟踪内部编辑器获得和失去焦点的事件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1593" TEXT="apply_palette()  [L876]&#10;刷新消息编辑容器的主题颜色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1594" TEXT="paintEvent()  [L893]&#10;根据焦点状态绘制输入框背景和边缘" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1595" TEXT="_mix()  [L902]&#10;按给定比例混合控件配色" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1596" TEXT="class TypingDots  [L908]&#10;绘制对方正在输入的提示" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1597" TEXT="__init__()  [L909]&#10;准备表示对端输入状态的动画与色彩" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1598" TEXT="_set_phase()  [L921]&#10;更新圆点运动阶段并通知重新绘制" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1599" TEXT="set_color()  [L925]&#10;修改输入中提示的圆点颜色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1600" TEXT="set_running()  [L929]&#10;根据输入状态启动或停止圆点动画" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1601" TEXT="paintEvent()  [L936]&#10;按当前相位绘制输入提示圆点" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1602" TEXT="class EmptyState  [L952]&#10;显示空会话或无选择状态" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1603" TEXT="__init__()  [L953]&#10;初始化空内容区域使用的图文和主题" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1604" TEXT="apply_palette()  [L957]&#10;设置空状态文字及插图的颜色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1605" TEXT="paintEvent()  [L961]&#10;在空白区域绘制提示图文" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1606" TEXT="class EmojiPanel  [L982]&#10;提供表情选择控件" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1607" TEXT="__init__()  [L991]&#10;组合表情选择按钮并绑定插入事件" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_1608" TEXT="λ@1016:36  [L1016:36]&#10;把当前按钮对应的表情发给编辑器" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
          </node>
          <node ID="ID_1609" TEXT="class NewMessageButton  [L1025]&#10;提示当前视口外有新消息" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1610" TEXT="__init__()  [L1026]&#10;建立回到底部和新消息计数的浮动按钮" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1611" TEXT="_set_alpha()  [L1041]&#10;调整按钮透明度，完全透明后隐藏控件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1612" TEXT="apply_palette()  [L1047]&#10;更新新消息提示的前景和背景色" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1613" TEXT="set_count()  [L1053]&#10;按屏幕外的新消息数量更新按钮提示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1614" TEXT="paintEvent()  [L1066]&#10;绘制跳到底部的图标及未读计数" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1615" TEXT="class ToggleSwitch  [L1082]&#10;绘制并切换布尔选项" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1616" TEXT="__init__()  [L1083]&#10;配置可切换的开关、滑块和动画" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1617" TEXT="_set_knob()  [L1097]&#10;将开关圆点移动到指定的过渡位置" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1618" TEXT="_start()  [L1101]&#10;根据勾选状态启动滑块移动动画" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1619" TEXT="apply_palette()  [L1107]&#10;设置开关开启与关闭时的外观" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1620" TEXT="paintEvent()  [L1112]&#10;绘制开关轨道与当前位置的滑块" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1621" TEXT="class BlurDialog  [L1124]&#10;显示带背景虚化的临时对话层" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1622" TEXT="__init__()  [L1127]&#10;创建带背景模糊、内容面板和过渡动画的对话框" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1623" TEXT="_set_scale()  [L1148]&#10;按动画比例调整弹窗内容的位置与大小" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1624" TEXT="_set_opacity()  [L1152]&#10;调节对话框淡入或淡出的可见程度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1625" TEXT="apply_palette()  [L1156]&#10;将当前窗口主题应用于弹窗内容与遮罩" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1626" TEXT="present()  [L1162]&#10;准备父窗口背景并展示对话框" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1627" TEXT="dismiss()  [L1183]&#10;执行收起过渡并结束弹窗" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1628" TEXT="resize_to_parent()  [L1190]&#10;使浮层范围随其父窗口尺寸变化" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1629" TEXT="_place_card()  [L1196]&#10;按对话框缩放比例重新放置居中内容" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1630" TEXT="paintEvent()  [L1204]&#10;绘制模糊背景和半透明遮罩" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1631" TEXT="mousePressEvent()  [L1213]&#10;处理内容外部的鼠标点击等关闭动作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1632" TEXT="_frost()  [L1220]&#10;对背景截取画面做缩放和模糊处理" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1633" TEXT="class StatusText  [L1230]&#10;为读屏与测试维护可访问的状态文案" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1634" TEXT="__init__()  [L1233]&#10;初始化消息状态所需的文字与样式存储" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1635" TEXT="text()  [L1238]&#10;取得状态对象当前显示的文字" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1636" TEXT="setText()  [L1241]&#10;更新消息状态文本" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1637" TEXT="setStyleSheet()  [L1244]&#10;保存状态文字使用的样式" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1638" TEXT="class MessageBubble  [L1256]&#10;承载消息气泡显示和交互" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1639" TEXT="__init__()  [L1259]&#10;把消息行与发送结果、状态提示绑定" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1640" TEXT="set_state()  [L1266]&#10;按待发、失败或成功结果更新文字、样式和气泡状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1641" TEXT="class ElideLabel  [L1274]&#10;在空间不足时省略显示过长文字" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1642" TEXT="__init__()  [L1277]&#10;创建能根据可用宽度省略长文字的标签" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1643" TEXT="setText()  [L1286]&#10;保存未裁切的原始文字并重新计算显示值" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1644" TEXT="text()  [L1290]&#10;返回完整原始文本而非屏幕上的省略结果" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1645" TEXT="sizeHint()  [L1293]&#10;提供标签建议大小，避免长标题强制拉宽窗口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1646" TEXT="minimumSizeHint()  [L1297]&#10;给出允许文字省略时的最小控件尺寸" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1647" TEXT="resizeEvent()  [L1301]&#10;可用宽度变化时重新裁切可见文字" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1648" TEXT="_elide()  [L1305]&#10;按内容宽度计算带省略号的标签文字" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1649" TEXT="elide()  [L1315]&#10;利用字体度量把文字截到指定像素宽度" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1650" TEXT="rounded_path()  [L1321]&#10;生成能分别指定四角圆弧的控件轮廓路径" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
      </node>
      <node ID="ID_3" TEXT="client_core/&#10;账号、加密会话、群聊、收件与文件传输  (14 个文件 | 260 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_372" TEXT="__init__.py&#10;界定不依赖图形界面和服务端的客户端核心  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_373" TEXT="calls.py&#10;管理通话邀请、接听、超时、音频收发及通话记录  (22 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_374" TEXT="class CallHost  [L27]&#10;约定通话控制器需要聊天引擎提供的能力" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_375" TEXT="record_call()  [L36]&#10;约定通话结束时由宿主写入通话记录的接口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_376" TEXT="send_call_signal()  [L37]&#10;约定经聊天会话发送通话信令的接口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_377" TEXT="send_call_frame()  [L38]&#10;约定向中继发送实时音频帧的接口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_378" TEXT="class CallController  [L41]&#10;维护呼叫信令、定时器和音频收发状态" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_379" TEXT="__init__()  [L42]&#10;建立通话状态、计时器与音频任务所需的引用" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_380" TEXT="view()  [L49]&#10;生成给通话窗口使用的状态视图" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_381" TEXT="_emit_call()  [L60]&#10;把当前通话状态变化投递到界面事件队列" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_382" TEXT="_emit_call_audio()  [L65]&#10;将解密后的远端音频交给播放端" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_383" TEXT="invite()  [L70]&#10;发起一对一通话，发送邀请并安排等待超时" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_384" TEXT="accept()  [L97]&#10;接听正在等待的来电并启用通话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_385" TEXT="reject()  [L105]&#10;拒绝来电，将拒接结果告知对端" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_386" TEXT="hangup()  [L114]&#10;向对端通知结束并回收本地通话状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_387" TEXT="offer_audio()  [L128]&#10;接收麦克风帧并交给通话发送队列" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_388" TEXT="_call_duration_text()  [L139]&#10;生成展示在通话记录中的时长文字" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_389" TEXT="_stop_call_tasks()  [L142]&#10;取消计时和音频发送任务" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_390" TEXT="_finish_call()  [L151]&#10;结束当前通话并记录原因和持续时间" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_391" TEXT="_activate_call()  [L161]&#10;把会话切到已接通状态，开始收发音频" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_392" TEXT="_arm_call_timer()  [L174]&#10;安排到期时触发的通话计时任务" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_393" TEXT="expire()  [L181]&#10;判断通话是否仍需超时处理，结束过期邀请" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_394" TEXT="_call_audio_pump()  [L198]&#10;持续从队列提取音频，封装并发送实时音频帧" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_395" TEXT="receive_audio()  [L228]&#10;核验来帧来源和序号，认证解密后交给播放端" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_396" TEXT="receive_signal()  [L247]&#10;按邀请、接听、拒绝和挂断信令推进通话状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_397" TEXT="close()  [L302]&#10;客户端关闭时停止通话并释放异步任务" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_398" TEXT="conversations.py&#10;区分会话和聊天线程，校验收到的线程信息  (4 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_399" TEXT="split_dm_conv()  [L9]&#10;从私聊会话标识中拆出对端账号和分会话标识" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_400" TEXT="_thread_token()  [L18]&#10;校验分会话标识使用的字符与长度" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_401" TEXT="class Incoming  [L30]&#10;承载客户端收到的消息或状态通知" COLOR="#963646" STYLE="bubble">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
          </node>
          <node ID="ID_402" TEXT="send_target()  [L41]&#10;解析当前会话对应的用户或群组发送目标" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_403" TEXT="latest_thread()  [L52]&#10;按时间选择最近的分会话，同一时间取最后插入项" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_404" TEXT="device.py&#10;在客户端生成设备标识及签名证明  (2 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_405" TEXT="device_id()  [L13]&#10;由本机设备密钥生成稳定的设备标识" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_406" TEXT="sign_proof()  [L17]&#10;使用设备私钥为服务端挑战和账号绑定信息签名" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_407" TEXT="engine.py&#10;协调账号连接、会话建立、加密发送、重试和收件分发  (97 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_408" TEXT="class ChatEngine  [L96]&#10;连接本机账号、会话加密、网络收发和各项聊天业务" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_409" TEXT="__post_init__()  [L146]&#10;将存储、传输、群状态、媒体和通话组件装配到引擎" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_410" TEXT="open()  [L155]&#10;打开或创建本机账号，载入身份密钥与历史会话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_411" TEXT="persist()  [L184]&#10;把本机身份及每个联系人的会话状态分别写入加密存储" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_412" TEXT="ws  [L190]&#10;取出当前请求通道使用的套接字" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_413" TEXT="request()  [L193]&#10;通过请求通道发送业务请求并等待匹配的应答" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_414" TEXT="connect()  [L199]&#10;连接中继、登录或注册，并恢复未完成的收发任务" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_415" TEXT="_retry_outboxes()  [L243]&#10;重连后逐个恢复发件箱中的原始密文信封" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_416" TEXT="_flush_outbox()  [L253]&#10;发送某位联系人的待发信封，收到确认后清理" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_417" TEXT="_stage_envelope()  [L258]&#10;原子保存新棘轮状态和待发信封，写入成功后更新内存" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_418" TEXT="_transmit_outbox()  [L284]&#10;将已入库的原始信封发给中继并处理回执" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_419" TEXT="_progress()  [L298]&#10;将附件传输进度通知给上层回调" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_420" TEXT="_retry_pending_prekeys()  [L303]&#10;重试上次尚未确认的预密钥上传" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_421" TEXT="_push_prekeys()  [L321]&#10;先持久化待上传的预密钥，再向中继提交公钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_422" TEXT="_ensure_local_prekey_pools()  [L346]&#10;检查本机预密钥余量，按需生成并补充" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_423" TEXT="_register()  [L357]&#10;提交公开身份和预密钥，完成新设备的账号登记" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_424" TEXT="_login()  [L381]&#10;用本机账号和设备密钥完成中继挑战应答" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_425" TEXT="_reader()  [L390]&#10;从网络通道读取消息，断开时清理在线状态并发出通知" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_426" TEXT="_processor()  [L403]&#10;顺序消费入站消息队列，调用各类消息处理器" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_427" TEXT="_on_server()  [L411]&#10;按服务器事件类型分发密文、在线通知和业务更新" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_428" TEXT="_on_group_update()  [L440]&#10;核验群成员更新，按需补齐缺失的群状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_429" TEXT="sync_group()  [L456]&#10;向中继请求缺失的群版本并校验合并" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_430" TEXT="fetch_user()  [L460]&#10;取得并核对指定联系人的公开身份资料" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_431" TEXT="start_session()  [L477]&#10;验证预密钥包并建立与对端的初始密钥会话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_432" TEXT="_ensure_session_for_send()  [L575]&#10;发送前查找已有会话，缺失时建链并检查后量子公钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_433" TEXT="_upgrade_pq_key()  [L588]&#10;重新取公钥包并核验签名，返回固定的后量子公钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_434" TEXT="send_text()  [L609]&#10;将文本发给联系人或按群成员表逐人加密发送" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_435" TEXT="_call  [L677]&#10;读取通话控制器当前维护的会话对象" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_436" TEXT="call_view()  [L680]&#10;取出当前通话状态供上层显示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_437" TEXT="call_invite()  [L683]&#10;向指定好友发起语音通话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_438" TEXT="call_accept()  [L686]&#10;让通话控制器接听当前来电" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_439" TEXT="call_reject()  [L689]&#10;通知通话控制器拒接当前来电" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_440" TEXT="call_hangup()  [L692]&#10;请求挂断当前通话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_441" TEXT="offer_call_audio()  [L695]&#10;把采集的语音帧传给通话控制器" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_442" TEXT="_call_timer()  [L698]&#10;在指定通话的计时截止时处理超时" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_443" TEXT="_on_call_signal()  [L701]&#10;将已解密的呼叫控制消息交给通话状态机" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_444" TEXT="record_call()  [L704]&#10;把通话结果追加到聊天历史并通知窗口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_445" TEXT="send_call_frame()  [L709]&#10;把已封装的实时音频二进制帧写入网络通道" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_446" TEXT="_rollback_call_send()  [L712]&#10;清除失败的通话信令待发项，并恢复发送前的会话状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_447" TEXT="send_call_signal()  [L722]&#10;通过加密聊天链路发送通话邀请、接听或结束信号" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_448" TEXT="send_voice()  [L763]&#10;将语音留言作为加密媒体附件发送" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_449" TEXT="send_file()  [L793]&#10;创建或恢复文件任务，上传分片并分别交付密钥信封" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_450" TEXT="_new_file_job()  [L891]&#10;为选定文件、目标会话与隐私等级建立上传任务" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_451" TEXT="materialize_video()  [L896]&#10;从密文缓存还原临时视频供本机播放器打开" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_452" TEXT="export_video()  [L899]&#10;把视频缓存中的密文分片打包导出到指定位置" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_453" TEXT="_deliver_file_envelope()  [L902]&#10;向单个收件人投递附件元数据与密钥，保存交付进度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_454" TEXT="_send_one()  [L941]&#10;串行处理发往单一联系人的加密、入库、转发和确认" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_455" TEXT="_on_envelope()  [L978]&#10;接收信封，解密校验后分派聊天、附件及控制消息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_456" TEXT="_fail()  [L1040]&#10;把收件异常转换为历史或界面可见的错误事件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_457" TEXT="_retry_incoming_files()  [L1047]&#10;恢复尚未完成下载或确认的收件任务" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_458" TEXT="_accept_incoming()  [L1058]&#10;按文件标识去重，避免登录补拉和实时消息重复下载" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_459" TEXT="_finish_incoming()  [L1072]&#10;完成附件下载、历史登记和确认，更新界面进度" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_460" TEXT="notify()  [L1089]&#10;将当前附件的传输变化通知到收件队列" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_461" TEXT="_confirm_file()  [L1109]&#10;通知中继下载已完成并清除本地待确认记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_462" TEXT="_download_to_cache()  [L1117]&#10;将远端的密文分片取回本机附件缓存" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_463" TEXT="_decrypt_envelope()  [L1120]&#10;解析信封，在候选会话上解密，核对业务字段后提交会话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_464" TEXT="_apply_social()  [L1327]&#10;根据服务器社交快照更新本地资料、好友与隐私状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_465" TEXT="friend_names()  [L1338]&#10;从已同步的关系中提取好友用户名集合" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_466" TEXT="refresh_social()  [L1341]&#10;获取服务端最新的好友与资料快照" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_467" TEXT="show_moments()  [L1350]&#10;告知动态组件当前朋友圈页面是否可见" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_468" TEXT="refresh_moments()  [L1353]&#10;发起一次朋友圈内容同步" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_469" TEXT="_friend_state()  [L1356]&#10;提交指定关系操作并应用返回的社交状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_470" TEXT="friend_request()  [L1361]&#10;向指定账号发出好友申请" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_471" TEXT="friend_respond()  [L1364]&#10;同意或拒绝一条收到的好友申请" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_472" TEXT="friend_remove()  [L1367]&#10;解除当前账号与指定用户的好友关系" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_473" TEXT="friend_block()  [L1370]&#10;向中继请求屏蔽指定用户并同步好友状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_474" TEXT="search_users()  [L1373]&#10;按关键词检索可被发现的用户" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_475" TEXT="fetch_portrait()  [L1376]&#10;按用户与头像版本请求头像，并复核当前访问权限" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_476" TEXT="allowed()  [L1378]&#10;检查当前请求是否仍允许读取该用户头像" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_477" TEXT="_own_profile()  [L1394]&#10;整理本人的资料响应并处理头像缩略图" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_478" TEXT="profile_set()  [L1420]&#10;提交个人资料改动并同步本地显示信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_479" TEXT="privacy_set()  [L1436]&#10;更新隐私偏好并接收服务器返回的状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_480" TEXT="moment_post()  [L1457]&#10;提交文字、可选图片和可见范围以发布动态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_481" TEXT="moment_delete()  [L1462]&#10;删除本人发布的指定动态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_482" TEXT="moment_like()  [L1465]&#10;切换对一条动态的点赞状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_483" TEXT="moment_comment()  [L1468]&#10;向指定动态提交评论内容" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_484" TEXT="list_users()  [L1471]&#10;向中继读取可见用户列表并更新在线名单" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_485" TEXT="_apply_group_invites()  [L1474]&#10;更新本机各类待办，只对已授权且双方同意的邀请尝试签名" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_486" TEXT="_require_group_approval()  [L1490]&#10;确认服务端支持双确认，阻止通过旧流程办理入群" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_487" TEXT="_pending_invite()  [L1496]&#10;查找与页面一致的邀请，通知尚未到达时主动同步一次" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_488" TEXT="_refresh_group_invites_quietly()  [L1510]&#10;后台刷新邀请列表，避免因刷新失败干扰主操作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_489" TEXT="refresh_group_invites()  [L1516]&#10;向中继同步邀请并继续处理待签名变更" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_490" TEXT="_complete_join()  [L1520]&#10;按群串行处理签名，避免并发提交同一版成员名单" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_491" TEXT="_accept_thread()  [L1537]&#10;识别收到的分会话信息，保存会话与隐私等级" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_492" TEXT="privacy_level()  [L1562]&#10;查询指定聊天适用的隐私等级" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_493" TEXT="create_thread()  [L1565]&#10;为同一好友新建具有独立隐私设置的聊天" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_494" TEXT="announce_thread()  [L1582]&#10;通知对端新分会话及相关设置" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_495" TEXT="media_save_allowed()  [L1598]&#10;检查指定媒体是否可以另存为明文" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_496" TEXT="media_plaintext()  [L1604]&#10;读取并认证解密本机保存的媒体内容" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_497" TEXT="save_attachment()  [L1607]&#10;按会话策略将附件写到用户指定的位置" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_498" TEXT="create_group()  [L1611]&#10;签署只含自己的第一版名单并登记选中好友的邀请" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_499" TEXT="invite_group_member()  [L1636]&#10;邀请现有成员的好友，按发起人身份说明需等待谁同意" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_500" TEXT="respond_group()  [L1647]&#10;提交受邀人的决定，区分等待群主与等待名单同步" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_501" TEXT="request_group()  [L1660]&#10;主动申请加入某个现有群组" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_502" TEXT="approve_group()  [L1668]&#10;提交群主决定，确认本机是否可签署指定成员的新名单" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_503" TEXT="search_groups()  [L1690]&#10;检索可申请加入的群组" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_504" TEXT="add_group_member()  [L1693]&#10;核对本机授权和建群人身份，签署并提交仅新增一人的名单" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_505" TEXT="close()  [L1724]&#10;停止后台任务，断开中继并释放客户端资源" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_506" TEXT="feed.py&#10;维护经过可见范围筛选的朋友圈内存状态  (12 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_507" TEXT="class MomentFeed  [L16]&#10;协调可见动态、增量刷新和图片加载" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_508" TEXT="__init__()  [L17]&#10;维护动态列表、刷新任务以及页面是否可见等状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_509" TEXT="friends_changed()  [L29]&#10;好友关系改变时移除已不可见内容并标记需重新同步" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_510" TEXT="show()  [L38]&#10;记录朋友圈页的打开和关闭，显示时触发刷新" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_511" TEXT="schedule()  [L45]&#10;合并并发的刷新请求，避免启动多个重复任务" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_512" TEXT="_finished()  [L55]&#10;回收已完成的刷新任务并处理刷新期间积累的新变化" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_513" TEXT="refresh()  [L59]&#10;请求一轮时间线更新，并等待正在执行的同步完成" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_514" TEXT="_sync()  [L62]&#10;获取当前可见动态，丢弃过期响应并尽量复用已加载图片" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_515" TEXT="_load_images()  [L94]&#10;按批次为优先显示的动态加载尚未取得的图片" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_516" TEXT="key()  [L97]&#10;将动态标识、作者和创建时间组合为图片匹配依据" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_517" TEXT="load()  [L102]&#10;为一条动态请求并提取图片内容" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_518" TEXT="change()  [L125]&#10;提交发布、点赞、评论或删除等动态操作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_519" TEXT="_after_change()  [L132]&#10;动态修改成功后重新拉取列表，单独反馈刷新异常" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_520" TEXT="group_history.py&#10;验证带签名的群状态历史，补齐版本并同步成员  (5 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_521" TEXT="class GroupHistory  [L15]&#10;维护已验证的群状态历史和当前成员名单" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_522" TEXT="restore()  [L20]&#10;从本机持久化记录恢复各群的已验签历史" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_523" TEXT="latest()  [L28]&#10;读出某个群最后一次确认的成员状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_524" TEXT="includes()  [L34]&#10;按状态摘要核对某次群状态是否属于本机已有历史" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_525" TEXT="receive()  [L40]&#10;校验收到的群更新并判断是否需要补齐中间版本" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_526" TEXT="commit()  [L65]&#10;验证连续的新增版本，持久化成功后更新内存群状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_527" TEXT="group_invites.py&#10;将群主的本机签署授权限定在一轮邀请中  (6 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_528" TEXT="invite_key()  [L15]&#10;用群名、目标账号和邀请编号区分每一轮授权" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_529" TEXT="find_invite()  [L19]&#10;查找页面上这一轮邀请，编号不一致时阻止过期操作" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_530" TEXT="class GroupApprovals  [L31]&#10;保存群主确认过的邀请，只为仍有效且双方同意的名单变更排队" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_531" TEXT="__init__()  [L34]&#10;恢复本机按邀请编号保存的授权，忽略缺少编号的旧记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_532" TEXT="_save()  [L49]&#10;把当前有效的群主授权写回本机，供重启后恢复" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_533" TEXT="reconcile()  [L52]&#10;将服务端进度与本机同意记录核对，把缺少本机授权的项交还群主确认" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_534" TEXT="finish()  [L80]&#10;名单更新完成后清除该轮授权和待签任务" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_535" TEXT="media.py&#10;管理附件任务、加密媒体缓存、预览及主动导出  (12 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_536" TEXT="class MediaLibrary  [L40]&#10;创建文件任务，管理媒体缓存、预览和导出" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_537" TEXT="__init__()  [L41]&#10;将本地媒体管理器绑定到客户端的加密存储" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_538" TEXT="new_job()  [L44]&#10;整理新附件任务、收件人和媒体元数据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_539" TEXT="history_body()  [L108]&#10;构造保存到聊天记录的附件描述" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_540" TEXT="_media_folder()  [L124]&#10;按文件标识定位本机密文目录并兼容旧目录布局" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_541" TEXT="materialize_video()  [L130]&#10;解密缓存视频为临时播放文件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_542" TEXT="export_video()  [L136]&#10;读取媒体元数据，将缓存的视频分片导出为密文包" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_543" TEXT="privacy_level()  [L140]&#10;读取并规范化目标会话的隐私等级" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_544" TEXT="media_save_allowed()  [L144]&#10;判定可否另存明文，私密会话限制图片和视频" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_545" TEXT="_media_meta()  [L150]&#10;从本地记录恢复媒体元数据并核对文件标识" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_546" TEXT="media_plaintext()  [L159]&#10;读取缓存分片，校验后返回解密的媒体字节" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_547" TEXT="view()  [L168]&#10;按统一隐私策略生成传输中、刚收到或历史附件的展示信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_548" TEXT="save_attachment()  [L188]&#10;按媒体类别、可见权限和目标路径执行另存" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_549" TEXT="schema.py&#10;创建或迁移本机账号数据库表  (1 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_550" TEXT="initialize()  [L8]&#10;为本机账号创建或迁移会话、历史、任务及界面数据表" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_551" TEXT="store.py&#10;用事务保存会话、待发信封、历史、好友及文件任务  (66 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_552" TEXT="class ClientStore  [L27]&#10;管理本机加密记录、发件箱、历史与配置" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_553" TEXT="__init__()  [L28]&#10;打开本机 SQLite 连接并初始化表结构和缓存" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_554" TEXT="exists()  [L41]&#10;判断本机数据库中是否已有可解锁的账号" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_555" TEXT="create()  [L45]&#10;用随机盐派生保险库密钥并写入初始身份" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_556" TEXT="unlock()  [L53]&#10;用本机口令派生密钥，尝试解密已有账号" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_557" TEXT="_require_key()  [L65]&#10;检查保险库是否已解锁并返回当前密钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_558" TEXT="save_identity()  [L70]&#10;在数据库事务中保存更新后的身份" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_559" TEXT="_write_identity()  [L74]&#10;将身份材料序列化、加密并写入对应记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_560" TEXT="load_identity()  [L81]&#10;读取并解密本机身份对象" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_561" TEXT="save_pending_prekeys()  [L87]&#10;持久化等待向中继上传的预密钥批次" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_562" TEXT="load_pending_prekeys()  [L96]&#10;恢复尚未提交成功的预密钥批次" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_563" TEXT="clear_pending_prekeys()  [L105]&#10;在上传确认后清除该批次待办" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_564" TEXT="save_pending_pq_opks()  [L109]&#10;保存待上传的一次性后量子预密钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_565" TEXT="load_pending_pq_opks()  [L121]&#10;读取未确认的后量子预密钥批次" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_566" TEXT="clear_pending_pq_opks()  [L131]&#10;删除已完成上传的后量子预密钥记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_567" TEXT="save_session()  [L135]&#10;加密持久化与指定对端的棘轮状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_568" TEXT="save_session_with_outbox()  [L148]&#10;在同一事务写入下一会话状态、原密文待发项以及关联文件进度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_569" TEXT="_seal_json()  [L182]&#10;将结构化记录序列化为 JSON 并封入本机保险库" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_570" TEXT="_open_json()  [L186]&#10;认证解密本地记录并还原 JSON 对象" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_571" TEXT="save_file_job()  [L192]&#10;保存可跨重启继续的加密附件发送任务" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_572" TEXT="load_file_job()  [L199]&#10;按任务标识取回附件发送进度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_573" TEXT="list_file_jobs()  [L207]&#10;列出已记录的文件发送任务以供恢复" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_574" TEXT="save_media_meta()  [L211]&#10;保存后续解密或另存媒体所需的元数据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_575" TEXT="load_media_meta()  [L218]&#10;按文件标识读取媒体元数据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_576" TEXT="save_file_cache()  [L227]&#10;通过媒体元数据存储接口保存文件缓存记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_577" TEXT="load_file_cache()  [L230]&#10;通过媒体元数据存储接口读取文件缓存记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_578" TEXT="get_conversation_privacy()  [L233]&#10;获取单个会话的隐私偏好" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_579" TEXT="set_conversation_privacy()  [L239]&#10;保存会话隐私偏好并使旧摘要缓存失效" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_580" TEXT="load_conversation_privacy()  [L249]&#10;批量恢复所有已设置的会话隐私等级" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_581" TEXT="save_thread()  [L255]&#10;记录同一好友名下的独立分会话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_582" TEXT="load_threads()  [L262]&#10;读取已保存的分会话及创建时间" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_583" TEXT="save_incoming_file()  [L276]&#10;将尚待处理的来件任务落盘" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_584" TEXT="delete_incoming_file()  [L283]&#10;清除指定的来件任务" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_585" TEXT="list_incoming_files()  [L287]&#10;读取需要重启后补下载或补确认的来件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_586" TEXT="load_outbox()  [L293]&#10;取回某个对端尚待发送的原始信封" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_587" TEXT="delete_outbox()  [L305]&#10;移除指定的发件箱记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_588" TEXT="list_outbox_peers()  [L309]&#10;找出所有仍有待发信封的对端" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_589" TEXT="load_session()  [L313]&#10;按对端读取并还原一份棘轮会话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_590" TEXT="list_sessions()  [L321]&#10;枚举已持久化的会话记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_591" TEXT="_seal_text()  [L325]&#10;将本机敏感文本转为加密字段" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_592" TEXT="_open_text()  [L330]&#10;解密并解码本机文本字段" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_593" TEXT="add_history()  [L341]&#10;把一条消息写入本地历史" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_594" TEXT="record_received_file()  [L345]&#10;在事务中登记收件历史和待确认状态，避免重启后重复记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_595" TEXT="_insert_history()  [L354]&#10;向历史表插入一条处理好的消息记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_596" TEXT="get_history()  [L361]&#10;读取指定聊天的历史，解密正文后供界面使用" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_597" TEXT="recent_messages()  [L368]&#10;取得最近消息以恢复会话显示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_598" TEXT="recent_previews()  [L381]&#10;读取普通聊天摘要并按密文匹配复用，私密聊天不读取摘要正文" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_599" TEXT="search_history()  [L412]&#10;排除私密聊天后在其余本机历史正文中查找关键词" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_600" TEXT="save_message_status()  [L440]&#10;登记一条本地消息及其当前发送状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_601" TEXT="update_message_status()  [L456]&#10;按本地消息标识更新发送结果" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_602" TEXT="sending_message_ids()  [L463]&#10;列出状态仍为发送中的消息标识" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_603" TEXT="pending_message_statuses()  [L469]&#10;取得待发或失败的消息状态，支持按会话筛选" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_604" TEXT="save_group_updates()  [L479]&#10;只提交新增的已验证群版本和对应的成员名单" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_605" TEXT="load_groups()  [L492]&#10;恢复本机已保存的群组资料" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_606" TEXT="load_group_chain()  [L496]&#10;读取某群按版本顺序保存的签名历史" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_607" TEXT="latest_group_state()  [L505]&#10;查出指定群的最新已保存状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_608" TEXT="save_peer()  [L509]&#10;保存对端的身份资料及已固定的信任信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_609" TEXT="load_peer()  [L522]&#10;读取本机留存的对端身份资料" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_610" TEXT="save_unread()  [L531]&#10;持久化会话未读计数" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_611" TEXT="load_unread()  [L535]&#10;恢复本机各会话的未读计数" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_612" TEXT="save_own_portrait()  [L541]&#10;保存本人的头像数据供重新打开时显示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_613" TEXT="load_own_portrait()  [L552]&#10;从本机数据库恢复个人头像" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_614" TEXT="save_ui_value()  [L562]&#10;保存一项界面偏好或状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_615" TEXT="save_ui_values()  [L565]&#10;用批量写入统一更新多项界面状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_616" TEXT="load_ui_values()  [L569]&#10;一次读取多项界面保存值" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_617" TEXT="load_ui_value()  [L575]&#10;按名称读取单项界面状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_618" TEXT="close()  [L581]&#10;释放本机缓存和数据库连接" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_619" TEXT="transfers.py&#10;限制并发数并协调密文分片上传、下载与重试  (17 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_620" TEXT="_file_io()  [L38]&#10;把阻塞磁盘操作送到工作线程，取消时等待已开始的写入结束" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_621" TEXT="_run_indexed()  [L48]&#10;限制按片号执行的并发任务数量，并等待正在写入的任务结束" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_622" TEXT="worker()  [L53]&#10;依次领取未处理的片号并执行指定操作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_623" TEXT="class FileTransfers  [L68]&#10;组织文件的并发分片上传、下载和校验" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_624" TEXT="__init__()  [L69]&#10;保存网络请求和进度回调以协调文件传输" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_625" TEXT="upload()  [L76]&#10;根据文件任务来源选择原文件上传或已加密缓存上传" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_626" TEXT="_upload_source()  [L95]&#10;按序读取源数据并计算摘要，同时调度分片加密与上传" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_627" TEXT="read_and_hash()  [L109]&#10;从原文件取出指定范围并推进内容摘要" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_628" TEXT="send_one()  [L114]&#10;加密一片源数据，上传并报告本片进度" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_629" TEXT="_upload_sealed()  [L147]&#10;从已封装的本机缓存并发上传分片" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_630" TEXT="one()  [L154]&#10;读取并上传指定片号的现成密文" COLOR="#184a47" FOLDED="true">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                <node ID="ID_631" TEXT="read()  [L157]&#10;从缓存目录获取本次待传的分片文件" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
              </node>
            </node>
            <node ID="ID_632" TEXT="_download()  [L170]&#10;并发请求指定编号的密文片并交给本地写入回调" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_633" TEXT="one()  [L175]&#10;请求、检查并处理一个下载分片" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_634" TEXT="download_to_cache()  [L195]&#10;把收到的分片保存至本机加密缓存" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_635" TEXT="store_chunk()  [L203]&#10;校验并写入当前编号的缓存分片" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_636" TEXT="download_file()  [L215]&#10;分片解密写入目标文件，校验整文件一致性" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_637" TEXT="write_piece()  [L220]&#10;将已解密分片按位置写入输出文件" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
          </node>
        </node>
        <node ID="ID_638" TEXT="transport.py&#10;管理 WebSocket 连接，用请求编号匹配应答并分流推送  (9 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_639" TEXT="class DirectConnect  [L22]&#10;控制 WebSocket 连接的重定向处理" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_640" TEXT="process_redirect()  [L25]&#10;拒绝跟随握手重定向，保持原先确定的中继地址" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_641" TEXT="open_socket()  [L29]&#10;按地址和 TLS 配置创建直连 WebSocket，约束允许的连接类型" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_642" TEXT="class RequestChannel  [L41]&#10;把网络应答匹配到发起请求的协程，并分流推送" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_643" TEXT="__init__()  [L44]&#10;初始化请求编号、等待表和推送消息通道" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_644" TEXT="send()  [L49]&#10;序列化发送操作，把指定数据写入套接字" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_645" TEXT="_exchange()  [L55]&#10;登记等待对象，发送请求并处理应答、错误及超时" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_646" TEXT="request()  [L67]&#10;为普通请求分配编号并返回与其匹配的应答" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_647" TEXT="upload()  [L82]&#10;以适用于文件分片的帧格式发送上传请求" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_648" TEXT="_deliver()  [L90]&#10;按请求标识把应答交还给对应的等待协程" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_649" TEXT="listen()  [L98]&#10;持续区分请求回执与异步推送，并在断线后结束等待" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_650" TEXT="vault.py&#10;序列化并加密保存本机身份与棘轮状态  (7 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_651" TEXT="derive_vault_key()  [L22]&#10;以本机口令和盐通过 PBKDF2-HMAC-SHA256 派生保险库密钥" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_652" TEXT="encrypt_blob()  [L31]&#10;生成随机 nonce，用 AES-GCM 封装一段本机敏感数据" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_653" TEXT="decrypt_blob()  [L36]&#10;核验本机密文认证标签并恢复原始数据" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_654" TEXT="_identity_to_json()  [L40]&#10;将身份和各类预密钥编码为可保存的 JSON 数据" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_655" TEXT="_identity_from_json()  [L65]&#10;从持久化数据恢复身份和各类预密钥" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_656" TEXT="_state_to_json()  [L98]&#10;编码棘轮状态、计数与乱序密钥等会话数据" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_657" TEXT="_state_from_json()  [L123]&#10;从序列化记录恢复内存中的棘轮状态" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
      </node>
      <node ID="ID_4" TEXT="application/&#10;把窗口命令交给引擎，把结果整理成界面数据  (6 个文件 | 24 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_159" TEXT="__init__.py&#10;界定不依赖 Qt 的桌面应用层  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_160" TEXT="actions.py&#10;把发送、好友、群组和资料等界面命令转换成引擎操作  (3 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_161" TEXT="class Result  [L18]&#10;业务操作的返回值与是否刷新界面的标记" COLOR="#963646" STYLE="bubble">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
          </node>
          <node ID="ID_162" TEXT="send_message()  [L23]&#10;解析收件目标，统一提交文本、语音或附件并更新发送状态" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_163" TEXT="_create_thread()  [L55]&#10;建立群会话，补齐成员身份资料并通知相关用户" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_164" TEXT="perform()  [L68]&#10;根据桌面命令调用相应业务操作，封装返回给窗口的结果" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_165" TEXT="config.py&#10;整理桌面账号、路径和连接参数  (2 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_166" TEXT="class ConnectionConfig  [L13]&#10;桌面账号、连接目标和本机存储的配置集合" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_167" TEXT="db_path  [L21]&#10;按连接配置和本机账号确定本地数据库位置" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_168" TEXT="uri  [L25]&#10;根据连接参数构造客户端使用的 WebSocket 地址" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_169" TEXT="diagnostics.py&#10;只读探测目标中继能否响应  (1 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_170" TEXT="check_service()  [L12]&#10;通过指定的证书配置连接中继并检查服务应答" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_171" TEXT="queries.py&#10;构造交给界面的会话快照、历史记录和搜索结果  (3 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_172" TEXT="snapshot()  [L18]&#10;汇总用户、联系人、群组与会话摘要，生成窗口快照" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_173" TEXT="history()  [L66]&#10;读取指定会话的历史及待发送和失败记录" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_174" TEXT="search()  [L89]&#10;在本机可搜索的会话中匹配关键词并整理命中项" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_175" TEXT="session.py&#10;管理异步登录、断线重连、后台命令队列和界面事件  (15 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_176" TEXT="class SessionEvents  [L23]&#10;把后台事件交回显示层的一组回调" COLOR="#963646" STYLE="bubble">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
          </node>
          <node ID="ID_177" TEXT="login_error()  [L38]&#10;将登录、口令或连接异常转换成用户可读的提示" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_178" TEXT="class DesktopSession  [L48]&#10;维护一个桌面账号的异步登录、命令与收件循环" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_179" TEXT="__init__()  [L49]&#10;保存连接参数、命令队列和事件回调并初始化会话状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_180" TEXT="run()  [L59]&#10;打开账号，启动收件和命令协程，在结束时回收任务" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_181" TEXT="_close_engine()  [L82]&#10;关闭聊天引擎并释放连接和存储资源" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_182" TEXT="_snapshot()  [L90]&#10;从当前引擎读取一份供界面使用的数据快照" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_183" TEXT="offer_audio()  [L94]&#10;把麦克风采集的实时音频送入当前通话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_184" TEXT="open()  [L98]&#10;初始化账号与本地存储，安排本次登录连接" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_185" TEXT="_connect()  [L114]&#10;建立到中继的连接并进行身份验证和同步" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_186" TEXT="_pump_inbox()  [L138]&#10;接收引擎事件，合并同一批通知引起的界面刷新" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_187" TEXT="reconnect()  [L158]&#10;断线时重新连接中继并恢复会话显示" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_188" TEXT="_pump_commands()  [L188]&#10;逐个取出界面命令并异步执行，保持操作顺序" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_189" TEXT="_publish_snapshot()  [L221]&#10;将当前会话快照交给界面事件接收者" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_190" TEXT="_cancel_photos()  [L227]&#10;取消仍在执行的头像读取任务" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_191" TEXT="_fetch_photo()  [L234]&#10;异步取得指定用户的头像并传回窗口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_192" TEXT="_handle()  [L242]&#10;分派历史、搜索及其他交互命令，回传结果与错误" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
      </node>
      <node ID="ID_5" TEXT="backend/&#10;账号认证、群聊审批、离线投递和持久化  (7 个文件 | 114 处函数)" COLOR="#135d71" STYLE="bubble">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_233" TEXT="__init__.py&#10;界定服务端存储和认证后的请求处理模块  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_234" TEXT="accounts.py&#10;办理注册、登录、预密钥分发、在线通知和离线补投  (14 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_235" TEXT="_decode_pq_opks()  [L33]&#10;解码并校验客户端上交的一次性后量子预密钥" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_236" TEXT="_uploaded_prekeys()  [L64]&#10;统一解析注册和补充密钥请求中的公开密钥批次" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_237" TEXT="class AccountService  [L81]&#10;管理账号认证、预密钥分发与在线连接" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_238" TEXT="__init__()  [L82]&#10;接入账号存储和活动连接映射" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_239" TEXT="disconnect()  [L90]&#10;清除断开的连接并处理下线通知" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_240" TEXT="authenticate()  [L100]&#10;核验账号登录或注册请求，使用随机挑战确认密钥持有者" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_241" TEXT="on_register()  [L115]&#10;校验注册材料，创建账号并绑定当前连接" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_242" TEXT="on_login()  [L181]&#10;验证已有身份的登录证明，恢复在线会话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_243" TEXT="_bind()  [L218]&#10;登记当前套接字，替换旧连接并安排上线同步" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_244" TEXT="broadcast_presence()  [L229]&#10;按在线状态可见性向相关用户通知状态变化" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_245" TEXT="_push_offline()  [L243]&#10;逐条推送离线队列，发送成功后再删去对应项" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_246" TEXT="on_upload_prekeys()  [L257]&#10;接收并保存用户补充的预密钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_247" TEXT="on_fetch_bundle()  [L290]&#10;取出供对端建链的公钥包并发送应答" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_248" TEXT="on_fetch_user()  [L325]&#10;向请求者返回指定账号的公开身份资料" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_249" TEXT="on_list_users()  [L343]&#10;整理允许显示的用户列表并返回给请求端" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_250" TEXT="blobs.py&#10;接收、暂存、读取并清理加密文件分片  (10 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_251" TEXT="class BlobService  [L28]&#10;处理密文分片的上传、取回和完成确认" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_252" TEXT="__init__()  [L29]&#10;保存附件存储和中继所需的依赖" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_253" TEXT="_require_space()  [L33]&#10;检查存储空间能否容纳本次上传" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_254" TEXT="_blob_id()  [L38]&#10;从消息中提取并校验附件标识" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_255" TEXT="on_blob_begin()  [L43]&#10;验证收件范围和文件信息，登记待上传附件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_256" TEXT="_store_chunk()  [L100]&#10;检查上传权限和片号后持久化密文块" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_257" TEXT="on_blob_chunk_raw()  [L122]&#10;从二进制上传帧中拆出片号与密文并保存" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_258" TEXT="on_blob_chunk()  [L129]&#10;解析消息格式上传的密文片并交给统一写入逻辑" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_259" TEXT="on_blob_finish()  [L134]&#10;核对分片完整性并将上传标记为完成" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_260" TEXT="on_blob_fetch()  [L146]&#10;核准下载权限后向收件端返回所需分片" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_261" TEXT="on_blob_done()  [L177]&#10;登记收件人已下载并按完成情况清理中继副本" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_262" TEXT="devices.py&#10;校验设备绑定并管理额外账号的单次授权  (4 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_263" TEXT="prepare_devices()  [L15]&#10;初始化设备绑定和额外账号授权记录的数据库结构" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_264" TEXT="_digest()  [L28]&#10;计算设备授权信息的摘要值" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_265" TEXT="issue_extra_code()  [L32]&#10;为指定设备和新账号签发一次性额外授权码" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_266" TEXT="bind_device()  [L50]&#10;核验绑定规则及额外授权，将账号关联到指定设备" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_267" TEXT="groups.py&#10;管理建群、群主审批、被邀请人确认和成员名单更新  (23 处函数)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_268" TEXT="_requested_state()  [L30]&#10;解析并检查客户端提交的群状态" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_269" TEXT="class GroupService  [L39]&#10;处理当前登录用户的群聊请求，审核成员变更并分发签名名单" COLOR="#963646" STYLE="bubble">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_270" TEXT="__init__()  [L40]&#10;接入群数据库和在线或离线投递接口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_271" TEXT="on_group_create()  [L44]&#10;只添加建群人，再分别向好友发出邀请" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_272" TEXT="on_group_add()  [L68]&#10;核对双方同意和群主签名后更新名单" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_273" TEXT="_clean_invites()  [L109]&#10;去重并排除本人、未注册用户和非好友" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_274" TEXT="_publish_state()  [L130]&#10;向名单内成员发送新版签名群状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_275" TEXT="_group_invite_state()  [L137]&#10;按当前身份区分邀请、审批与入群进度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_276" TEXT="_push_group_invite()  [L158]&#10;通知群主、邀请人和受邀人刷新进度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_277" TEXT="_check_round()  [L166]&#10;核对邀请编号，拒绝上一轮的操作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_278" TEXT="_eligible()  [L170]&#10;检查邀请人与受邀人是否仍符合好友条件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_279" TEXT="_expire_invite()  [L178]&#10;结束失效邀请并通知有关账号" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_280" TEXT="_open_invite()  [L182]&#10;排除重复申请，检查剩余名额后登记" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_281" TEXT="on_group_invite()  [L193]&#10;确认发起人是群成员且受邀人是其好友" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_282" TEXT="on_group_respond()  [L216]&#10;只让受邀人本人接受或拒绝邀请" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_283" TEXT="_decide()  [L221]&#10;校验身份和本轮决定，拒绝即结束" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_284" TEXT="on_group_join_request()  [L245]&#10;记录本人申请，交给群主审批" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_285" TEXT="on_group_approve()  [L260]&#10;只允许建群人批准或拒绝入群" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_286" TEXT="on_group_invite_sync()  [L269]&#10;返回当前账号的待办与入群进度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_287" TEXT="on_group_search()  [L272]&#10;按群名查找本人有权看到的群" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_288" TEXT="_member_group()  [L280]&#10;确认本人已在群中，再读取成员名单" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_289" TEXT="on_group_info()  [L290]&#10;返回群的当前名单与最近一次签名" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_290" TEXT="on_group_sync()  [L304]&#10;返回从建群开始的完整签名记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_291" TEXT="_fanout_control()  [L317]&#10;逐人投递群更新或邀请提醒" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_292" TEXT="schema.py&#10;创建或升级中继端 SQLite 表  (2 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_293" TEXT="initialize()  [L8]&#10;新建或迁移中继数据库中的业务表和索引" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_294" TEXT="_migrate_group_invites()  [L164]&#10;给旧邀请分配新编号，区分受邀人的意愿和建群人的审批" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_295" TEXT="store.py&#10;保存账号公钥、离线信封、群成员、密文分片索引及社交数据  (61 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_296" TEXT="class ServerStore  [L27]&#10;中继端的数据库与文件存储访问接口" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_297" TEXT="__init__()  [L28]&#10;打开中继 SQLite 数据库，建立业务表及附件存储目录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_298" TEXT="enable_devices()  [L37]&#10;启用设备绑定及额外授权所需的数据表" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_299" TEXT="has_device()  [L40]&#10;判断设备标识是否已登记" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_300" TEXT="user_exists()  [L45]&#10;按用户名判断账号是否存在" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_301" TEXT="create_user()  [L51]&#10;写入新用户、公钥和预密钥，按配置绑定设备" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_302" TEXT="get_user()  [L99]&#10;查询指定用户的身份和公开密钥信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_303" TEXT="list_users()  [L108]&#10;列出已登记的用户账号" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_304" TEXT="_insert_pq_opks()  [L112]&#10;批量登记一次性后量子预密钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_305" TEXT="upload_prekeys()  [L122]&#10;补充用户的经典及后量子公开预密钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_306" TEXT="count_pq_opks()  [L145]&#10;统计指定用户尚未用掉的后量子预密钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_307" TEXT="fetch_bundle()  [L152]&#10;组装离线建链用的公钥包，并领取可用的一次性密钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_308" TEXT="enqueue_offline()  [L203]&#10;将待投递密文信封加入收件人的离线队列" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_309" TEXT="list_offline()  [L210]&#10;按投递顺序读取收件人尚未收到的信封" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_310" TEXT="delete_offline()  [L217]&#10;删除已成功推送的离线队列项" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_311" TEXT="drain_offline()  [L223]&#10;供维护或测试一次性读出并清空指定离线队列" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_312" TEXT="create_invited_group()  [L232]&#10;在同一事务中保存群初始成员、签名状态和待办邀请" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_313" TEXT="group_exists()  [L248]&#10;检查群名是否已被占用" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_314" TEXT="group_members()  [L252]&#10;返回指定群组当前的成员集合" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_315" TEXT="group_owner()  [L259]&#10;从第一版已签名群状态取出建群人，不依赖成员排序" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_316" TEXT="admit_group_member()  [L266]&#10;在同一事务中核销双方同意记录、加入成员并保存签名版本" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_317" TEXT="list_group_names()  [L286]&#10;列出数据库中已创建的群名" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_318" TEXT="start_group_invite()  [L290]&#10;创建新一轮邀请或本人申请，分配编号并初始化两方决定" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_319" TEXT="decide_group_invite()  [L314]&#10;根据操作人的身份只写入其本人的决定，双方同意后标记待签" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_320" TEXT="expire_group_invite()  [L338]&#10;用群名、目标账号与本轮编号关闭已失效的邀请" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_321" TEXT="get_group_invite()  [L349]&#10;读取指定群和候选人的入群进度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_322" TEXT="list_group_invites()  [L353]&#10;按群名、受邀人或当前账号筛选相关的入群记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_323" TEXT="pending_invite_count()  [L393]&#10;统计仍占用名额的待确认和待签署邀请" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_324" TEXT="search_groups()  [L404]&#10;根据好友关系和审批进度返回可见群与可执行操作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_325" TEXT="blob_get()  [L452]&#10;查找一份附件的登记信息与完成状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_326" TEXT="blob_begin()  [L468]&#10;登记附件上传者、收件人及预期分片信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_327" TEXT="_blob_dir()  [L489]&#10;定位指定附件的密文分片存放目录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_328" TEXT="blob_put_chunk()  [L494]&#10;写入一个密文分片并登记其片号" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_329" TEXT="blob_chunk()  [L513]&#10;读取指定文件和片号的密文数据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_330" TEXT="blob_chunk_count()  [L541]&#10;统计该附件已保存的分片数量" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_331" TEXT="blob_mark_complete()  [L548]&#10;将分片齐全的附件标为可下载" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_332" TEXT="blob_mark_download()  [L555]&#10;记录下载确认，在所有收件人完成后回收密文" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_333" TEXT="_insert_group_state()  [L578]&#10;把一条已签名的成员状态追加到群历史" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_334" TEXT="load_group_states()  [L592]&#10;按版本顺序取回群状态记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_335" TEXT="latest_group_state()  [L602]&#10;取出群组最新一条签名成员状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_336" TEXT="get_profile()  [L606]&#10;读取用户资料与头像信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_337" TEXT="get_portrait()  [L630]&#10;读取账号的头像数据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_338" TEXT="set_profile()  [L636]&#10;保存用户昵称、简介、颜色或头像等资料" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_339" TEXT="get_privacy()  [L656]&#10;获取好友确认、在线展示及搜索等隐私选项" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_340" TEXT="set_privacy()  [L676]&#10;写回用户的隐私选项" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_341" TEXT="hidden_online_users()  [L709]&#10;找出不愿公开在线状态的账号" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_342" TEXT="relation()  [L715]&#10;查询指定双方的关系状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_343" TEXT="save_relation()  [L735]&#10;新增或更新申请、好友或屏蔽关系" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_344" TEXT="delete_relation()  [L759]&#10;移除一条用户关系记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_345" TEXT="relations_of()  [L769]&#10;列出与指定账号相关的社交关系" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_346" TEXT="are_friends()  [L790]&#10;判定两个账号是否已建立好友关系" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_347" TEXT="friend_names()  [L796]&#10;列出当前账号的好友用户名" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_348" TEXT="directory_for()  [L803]&#10;结合关键词、关系和可搜索设置生成用户目录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_349" TEXT="insert_moment()  [L821]&#10;持久化一条动态及其内容和可见范围" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_350" TEXT="get_moment_row()  [L836]&#10;按标识读取一条朋友圈动态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_351" TEXT="mark_moment_deleted()  [L858]&#10;给指定动态设置删除标记" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_352" TEXT="toggle_like()  [L862]&#10;在点赞与取消点赞之间切换" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_353" TEXT="add_comment()  [L882]&#10;给指定动态追加一条评论" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_354" TEXT="moment_likes()  [L890]&#10;读取已点赞该动态的用户" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_355" TEXT="moment_comments()  [L897]&#10;取出动态下的评论记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_356" TEXT="recent_moments()  [L908]&#10;按时间倒序读取近期动态，可省略图片字段" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_357" TEXT="close()  [L932]&#10;关闭中继数据库连接" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
      </node>
      <node ID="ID_6" TEXT="shared/&#10;双方共用的通信格式、设备校验和连接参数  (6 个文件 | 34 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_1713" TEXT="__init__.py&#10;界定两端共用的公开协议和校验模块  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1714" TEXT="device.py&#10;编码设备证明并用公开信息验签  (2 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1715" TEXT="proof_message()  [L14]&#10;将账号、请求信息和挑战等整理为稳定的设备签名输入" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1716" TEXT="verify_proof()  [L22]&#10;确认设备公钥与提交的挑战签名相匹配" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1717" TEXT="endpoint.py&#10;读取、校验并写入两端共用的服务器连接资料  (6 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1718" TEXT="check_hostname()  [L22]&#10;校验中继主机地址的格式与允许范围" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1719" TEXT="write_atomic()  [L34]&#10;先写临时文件，再以原子替换方式保存连接配置" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1720" TEXT="class Endpoint  [L47]&#10;表示服务地址和客户端信任的连接参数" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1721" TEXT="read()  [L52]&#10;读取连接文件，验证地址、端口和证书等字段" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1722" TEXT="fingerprint  [L77]&#10;由固定的服务证书材料计算配置指纹" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1723" TEXT="context()  [L80]&#10;建立用于连接该服务的 TLS 验证上下文" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_1724" TEXT="save()  [L86]&#10;序列化并安全写出经过检查的连接文件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_1725" TEXT="frames.py&#10;定义文件传输边界与通话二进制帧  (7 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1726" TEXT="class AttachmentError  [L16]&#10;标识附件格式、大小或分片校验失败" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1727" TEXT="__init__()  [L17]&#10;初始化附件格式或长度相关的错误信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1728" TEXT="expected_chunks()  [L22]&#10;按总大小和规定分片大小计算预期分片数" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1729" TEXT="plaintext_len()  [L32]&#10;核对分片编号并求该片明文应有的长度" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1730" TEXT="cipher_len()  [L40]&#10;在明文片长上计入认证标签得到密文片长" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1731" TEXT="pack_call_frame()  [L44]&#10;把通话标识、方向、序号及音频密文封装成二进制帧" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1732" TEXT="unpack_call_frame()  [L82]&#10;验证通话帧的结构和长度并提取报头与载荷" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_1733" TEXT="take()  [L91]&#10;按请求长度顺序读取帧字段，越界时拒绝解析" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_1734" TEXT="verification.py&#10;验证公开预密钥材料和签名  (3 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1735" TEXT="verify_spk()  [L13]&#10;用身份公钥检查签名预密钥与账号的绑定" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1736" TEXT="verify_pq()  [L21]&#10;验证长期后量子公钥的身份签名" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1737" TEXT="verify_pq_opk()  [L29]&#10;验证带独立用途标识的一次性后量子预密钥签名" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1738" TEXT="wire.py&#10;定义 JSON 传输帧、协议错误及群记录字段  (16 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1739" TEXT="class ProtocolError  [L44]&#10;标识请求或传输帧不符合协议约定" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_1740" TEXT="__init__()  [L45]&#10;封装协议校验失败时使用的错误说明" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1741" TEXT="b64e()  [L50]&#10;将二进制字段编码为 Base64 字符串" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1742" TEXT="b64d()  [L56]&#10;对输入文本做 Base64 检查并还原字节" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1743" TEXT="_fixed()  [L67]&#10;解码指定报文字段并要求恰好满足约定长度" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1744" TEXT="validate_username()  [L74]&#10;检查用户名是否满足字符与长度规则" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1745" TEXT="validate_group_name()  [L79]&#10;验证群组名称并返回可用的规范形式" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1746" TEXT="fingerprint()  [L84]&#10;计算可用于核对公开身份密钥的指纹" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1747" TEXT="fingerprint_short()  [L90]&#10;提取适合在简短界面展示的指纹形式" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1748" TEXT="dumps()  [L94]&#10;将协议对象序列化为 JSON 文本" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1749" TEXT="loads()  [L98]&#10;解析入站 JSON 并检查外层协议结构" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1750" TEXT="check_size()  [L107]&#10;限制收发报文允许的大小" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1751" TEXT="pack_blob_frame()  [L116]&#10;将文件分片的控制信息与密文组装为二进制帧" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1752" TEXT="unpack_blob_frame()  [L142]&#10;拆分附件帧并检查头部、长度和有效载荷" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1753" TEXT="encode_group_state()  [L155]&#10;把已签名群状态编码为可传输的数据结构" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1754" TEXT="decode_group_state()  [L166]&#10;检查和还原群状态的成员、版本、摘要及签名" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1755" TEXT="error_msg()  [L193]&#10;构造返回给请求方的统一错误应答" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
      </node>
      <node ID="ID_158" TEXT="__init__.py&#10;声明 ECNUchat Python 主包  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_193" TEXT="attachments.py&#10;进行附件分片加密、完整性检查和文件还原  (37 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_194" TEXT="class FileMeta  [L42]&#10;保存附件标识、大小、摘要、密钥和分片参数" COLOR="#963646" STYLE="bubble">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
        </node>
        <node ID="ID_195" TEXT="class SealedFile  [L54]&#10;将附件的元数据与已加密分片放在一起" COLOR="#963646" STYLE="bubble">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
        </node>
        <node ID="ID_196" TEXT="new_file_meta()  [L59]&#10;创建附件标识、独立文件密钥、随机数前缀及分片元数据" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_197" TEXT="encrypt_chunk()  [L76]&#10;用文件密钥和当前分片的认证信息加密一片明文" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_198" TEXT="read_plain_chunk()  [L88]&#10;按分片位置从源文件读取对应的明文字节" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_199" TEXT="decrypt_chunk()  [L96]&#10;校验分片认证标签并还原对应的明文" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_200" TEXT="hash_file()  [L116]&#10;按块读取文件并计算整文件摘要" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_201" TEXT="_seal()  [L127]&#10;按统一分片格式加密输入，记录分片并计算文件摘要" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_202" TEXT="seal_path()  [L147]&#10;将本地文件或内存媒体分片加密后写入缓存" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_203" TEXT="write_chunk()  [L162]&#10;把当前密文分片存至附件缓存的对应位置" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_204" TEXT="atomic_output()  [L175]&#10;先写临时文件，完整成功后再原子替换目标文件" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_205" TEXT="verify_chunks()  [L188]&#10;按序验证分片与整文件摘要，可把验证后的内容写入输出流" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_206" TEXT="cached_chunks()  [L201]&#10;从本机附件缓存按序取出密文分片" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_207" TEXT="materialize_plain()  [L206]&#10;从加密缓存还原可供打开或另存的明文文件" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_208" TEXT="export_cipher_pack()  [L212]&#10;把缓存分片封装为不含文件密钥的 ECV1 副本" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_209" TEXT="discard_playback_file()  [L225]&#10;移除为本次播放而生成的临时明文" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_210" TEXT="clear_playback_files()  [L240]&#10;清理播放目录中遗留的临时媒体文件" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_211" TEXT="place_local_copy()  [L254]&#10;为发送方保留本地明文副本，能用硬链接时避免重复复制" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_212" TEXT="chunk_nonce()  [L265]&#10;用随机前缀和分片编号生成该片使用的 nonce" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_213" TEXT="chunk_aad()  [L271]&#10;将文件标识、片号和总片数编码为附加认证数据" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_214" TEXT="clean_name()  [L277]&#10;过滤文件名中的路径与不安全字符" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_215" TEXT="guess_mime()  [L292]&#10;根据附件名推断媒体类型" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_216" TEXT="media_kind()  [L299]&#10;把附件归类为图像、视频、语音或一般文件" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_217" TEXT="format_size()  [L308]&#10;将字节数转换为便于阅读的文件大小" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_218" TEXT="_b64e()  [L318]&#10;将附件二进制字段转成 Base64 文本" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_219" TEXT="_b64d()  [L322]&#10;解析 Base64 字段并校验解码结果" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_220" TEXT="seal_bytes()  [L334]&#10;在内存中加密完整附件并返回密文分片与元数据" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_221" TEXT="λ@340:29  [L340:29]&#10;把每个已加密分片依次追加到内存列表" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_222" TEXT="open_bytes()  [L344]&#10;验证一组密文分片并在内存中还原原始字节" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_223" TEXT="meta_to_dict()  [L350]&#10;把附件元数据转成可序列化的字段字典" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_224" TEXT="meta_from_dict()  [L363]&#10;验证字段并从字典恢复附件元数据" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_225" TEXT="attachment_root()  [L392]&#10;确定本地数据库对应的附件根目录" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_226" TEXT="history_body()  [L397]&#10;将附件及其本地路径等信息编码为历史记录正文" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_227" TEXT="parse_history_body()  [L435]&#10;从历史记录正文识别并解出附件信息" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_228" TEXT="resolve_rel()  [L500]&#10;将相对路径解析到允许的附件目录内" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_229" TEXT="attachment_view()  [L508]&#10;把存储的附件记录转换成界面可用的展示数据" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_230" TEXT="_label()  [L539]&#10;按附件类别生成消息标签" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_231" TEXT="display_text()  [L543]&#10;为聊天区生成文本或附件的可读内容" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_232" TEXT="preview_text()  [L569]&#10;为会话列表生成简短的消息预览" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_358" TEXT="call.py&#10;定义语音通话信令及实时音频帧的加解密  (8 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_359" TEXT="class CallSession  [L29]&#10;保存一对一通话的角色、密钥、序号与连接阶段" COLOR="#963646" STYLE="bubble">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
        </node>
        <node ID="ID_360" TEXT="format_call_clock()  [L41]&#10;将通话持续秒数转换成时钟格式" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_361" TEXT="elapsed_seconds()  [L50]&#10;根据计时起点计算已经通话的秒数" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_362" TEXT="invite_is_fresh()  [L57]&#10;检查通话邀请是否仍在有效时间窗内" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_363" TEXT="parse_call_body()  [L63]&#10;识别并解析聊天消息中的通话控制内容" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_364" TEXT="_nonce()  [L96]&#10;以传输方向和帧序号组成通话帧的 nonce" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_365" TEXT="_aad()  [L100]&#10;将通话标识、方向和序号编码为附加认证数据" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_366" TEXT="seal_frame()  [L104]&#10;加密并认证一帧实时音频" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_367" TEXT="open_frame()  [L120]&#10;验证音频帧认证标签，成功后返回音频数据" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_368" TEXT="client.py&#10;启动传统命令行客户端，并兼容早期引擎导入路径  (3 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_369" TEXT="command_loop()  [L28]&#10;循环读取终端命令并调度对应的聊天或管理操作" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_370" TEXT="async_main()  [L34]&#10;准备终端客户端、账号及异步收发任务" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_371" TEXT="main()  [L44]&#10;解析命令行参数并启动异步终端客户端" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_658" TEXT="desktop_profile.py&#10;管理可信服务器配置、系统凭据和按账号隔离的本机目录  (7 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_659" TEXT="application_dir()  [L20]&#10;确定当前系统用户的应用数据目录" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_660" TEXT="_system_store()  [L30]&#10;按 Windows 或 macOS 选择系统凭据库后端" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_661" TEXT="installation_key()  [L42]&#10;在系统凭据库中查找或生成本机安装密钥" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_662" TEXT="class Profiles  [L62]&#10;为不同服务和账号维护独立的本机配置与数据路径" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_663" TEXT="index  [L68]&#10;按中继证书指纹确定本地账号索引文件" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_664" TEXT="accounts()  [L73]&#10;读取当前服务配置下已经保存的账号名" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_665" TEXT="remember()  [L87]&#10;将刚使用的账号写入本机账号列表" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_666" TEXT="db()  [L93]&#10;计算指定服务和账号对应的本机数据库路径" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
      </node>
      <node ID="ID_667" TEXT="device.py&#10;保留早期设备模块的导入路径  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_668" TEXT="double_ratchet.py&#10;为每条消息派生密钥，推进棘轮，并在认证通过后提交状态  (24 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_669" TEXT="class RatchetError  [L80]&#10;表示棘轮处理失败的公共异常" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_670" TEXT="__init__()  [L83]&#10;初始化棘轮处理错误及其提示" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_671" TEXT="class ReplayError  [L88]&#10;标识重复消息或旧链重放" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_672" TEXT="__init__()  [L89]&#10;标明来件命中已处理消息或旧链的拒收条件" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_673" TEXT="class SkipLimitError  [L93]&#10;标识乱序接收超出跳号窗口" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_674" TEXT="__init__()  [L94]&#10;标明乱序密钥缓存需求超过允许窗口" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_675" TEXT="class GCMError  [L98]&#10;标识密文认证或相关字段检查失败" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_676" TEXT="__init__()  [L99]&#10;标明消息的 GCM 认证未通过" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_677" TEXT="kdf_ck()  [L103]&#10;以不同标签对链密钥做 HMAC，派生下一链密钥和本条消息密钥" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_678" TEXT="kdf_rk()  [L114]&#10;将 DH 共享结果与当前根密钥结合，派生新根和链密钥" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_679" TEXT="kdf_rk_pq()  [L129]&#10;将 DH 与后量子共享结果共同混入根密钥派生" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_680" TEXT="_hmac_sha256()  [L145]&#10;封装以 SHA-256 为摘要的 HMAC 运算" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_681" TEXT="generate_ratchet_keypair()  [L151]&#10;生成新的 X25519 棘轮密钥对" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_682" TEXT="skipped_key()  [L156]&#10;组合发送链公钥与序号，作为跳过密钥的索引" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_683" TEXT="build_aad()  [L160]&#10;把收发双方及报头字段编码为消息的附加认证数据" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_684" TEXT="class Header  [L171]&#10;携带棘轮公钥、本链序号和上一链长度" COLOR="#963646" STYLE="bubble">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
        </node>
        <node ID="ID_685" TEXT="class RatchetMessage  [L178]&#10;保存报头、nonce、认证密文和可选的后量子封装" COLOR="#963646" STYLE="bubble">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
        </node>
        <node ID="ID_686" TEXT="class RatchetState  [L186]&#10;维护根密钥、收发链、计数和乱序密钥等会话状态" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_687" TEXT="to_record()  [L211]&#10;复制会话字段与缓存，生成可保存的状态记录" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_688" TEXT="from_record()  [L234]&#10;从记录重新构造独立的棘轮状态对象" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_689" TEXT="init_sender()  [L257]&#10;利用握手秘密与对端公钥建立发端的第一条发送链" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_690" TEXT="init_receiver()  [L296]&#10;从握手秘密和本地密钥初始化接收端会话" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_691" TEXT="_prepare_sending_chain()  [L337]&#10;首次回复前生成新棘轮密钥并记录上一条发送链长度" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_692" TEXT="_dh_ratchet()  [L363]&#10;处理对端新棘轮公钥，更新根密钥和收发链" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_693" TEXT="encrypt()  [L411]&#10;推进发送链取得本条消息密钥，绑定报头并生成认证密文" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_694" TEXT="_skip_message_keys()  [L441]&#10;为序号空缺预先派生并限量保存消息密钥，以便迟到消息解密" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_695" TEXT="decrypt()  [L466]&#10;先在会话副本验证并解密，成功才将候选状态提交" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_696" TEXT="_commit_state()  [L483]&#10;把通过认证的候选会话字段写回原状态" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_697" TEXT="_decrypt_mutating()  [L493]&#10;在副本上处理跳过密钥、换链、重放检查和本次解密" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_698" TEXT="_mark_seen()  [L545]&#10;登记已经成功处理的消息并限制去重集合大小" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_699" TEXT="_open()  [L551]&#10;用消息密钥、nonce 和认证数据解密，将标签错误转换成 GCMError" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_700" TEXT="groups.py&#10;构建、签名和验证可追溯前一版本的群状态  (9 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_701" TEXT="class GroupStateError  [L33]&#10;报告签名群状态或成员变更不符合规则" COLOR="#963646" STYLE="bubble">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
        </node>
        <node ID="ID_702" TEXT="canonical_group_state()  [L37]&#10;将群名、成员、版本与前一状态等编码为统一的签名输入" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_703" TEXT="group_state_hash()  [L62]&#10;对规范化群状态计算摘要用于串联相邻版本" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_704" TEXT="class GroupState  [L75]&#10;表示特定版本的成员表、前序摘要和签名" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_705" TEXT="canonical()  [L83]&#10;返回当前群状态对象的规范化字节表示" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_706" TEXT="state_hash()  [L88]&#10;计算当前签名群状态的状态摘要" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_707" TEXT="sign_group_state()  [L92]&#10;使用获授权成员的签名私钥签署群状态" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_708" TEXT="verify_group_state_sig()  [L124]&#10;用相应身份公钥验证群状态签名" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_709" TEXT="verify_state_transition()  [L136]&#10;核对新旧版本、前序摘要与成员变更是否合法" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_710" TEXT="build_genesis_state()  [L169]&#10;为创建人构造并签署首个群状态" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_711" TEXT="build_add_state()  [L182]&#10;在已有成员表基础上构造增加一名成员的签名状态" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_1651" TEXT="native_service.py&#10;启动原生加密中继，管理服务配置与设备额外授权  (8 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1652" TEXT="initialize()  [L29]&#10;初始化中继的状态目录、TLS 证书和可分发的连接文件" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1653" TEXT="certificate()  [L45]&#10;按证书用途建立指定主体和有效期的证书" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1654" TEXT="class NativeRelay  [L71]&#10;在聊天中继基础上启用设备约束、磁盘余量和连接限制" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_1655" TEXT="__init__()  [L72]&#10;建立启用设备绑定规则的原生客户端中继" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1656" TEXT="handler()  [L77]&#10;检查入站连接是否满足原生服务要求并接管后续请求" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1657" TEXT="dispatch()  [L87]&#10;对原生版请求应用额外约束，再交给通用路由" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1658" TEXT="listener()  [L103]&#10;从状态目录加载证书和密钥，建立加密 WebSocket 监听" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1659" TEXT="run()  [L122]&#10;在指定地址持续运行原生中继服务并在结束后清理" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1660" TEXT="main()  [L127]&#10;按命令行参数选择初始化服务、开始监听或授权例外账号" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_1661" TEXT="pio.py&#10;跨平台按偏移量读写二进制附件  (3 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1662" TEXT="_at_offset()  [L13]&#10;在没有原生定位读写接口的环境里切换文件偏移量以执行读写" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1663" TEXT="read_at()  [L25]&#10;按给定位置和长度读取字节，适配不同平台的文件接口" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1664" TEXT="write_at()  [L32]&#10;把指定字节写入目标偏移量，处理未一次写完的情况" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_1665" TEXT="prekeys.py&#10;生成身份、签名预密钥和一次性预密钥，管理 ML-KEM 接口  (22 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1666" TEXT="generate_ed25519()  [L58]&#10;创建 Ed25519 签名密钥对" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1667" TEXT="generate_x25519()  [L63]&#10;生成 X25519 密钥协商所需的一对公私钥" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1668" TEXT="sign_spk()  [L68]&#10;用身份签名密钥给预密钥生成可验证的签名" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1669" TEXT="sign_bytes()  [L73]&#10;用本机 Ed25519 私钥为给定字节签名" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1670" TEXT="verify_bytes()  [L77]&#10;核验指定公钥对应的 Ed25519 签名" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1671" TEXT="generate_mlkem768()  [L84]&#10;在后端可用时生成 ML-KEM-768 私钥种子及公钥" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1672" TEXT="clear_mlkem_cache()  [L96]&#10;清空已解析的 ML-KEM 公钥和私钥对象缓存" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1673" TEXT="_remember()  [L103]&#10;记录最近使用的密钥对象并淘汰超过容量的旧项" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1674" TEXT="_cached_public()  [L111]&#10;按公钥字节复用或解析 ML-KEM 公钥对象" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1675" TEXT="_cached_private()  [L126]&#10;按种子复用或恢复 ML-KEM 私钥对象" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1676" TEXT="encapsulate_mlkem()  [L141]&#10;利用接收方公钥封装，输出共享秘密与封装密文" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1677" TEXT="decapsulate_mlkem()  [L152]&#10;利用本机私钥从有效的封装密文恢复共享秘密" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1678" TEXT="sign_pq()  [L159]&#10;对长期后量子公钥及账号信息作身份签名" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1679" TEXT="sign_pq_opk()  [L165]&#10;使用独立的签名输入标识签署一次性后量子预密钥" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1680" TEXT="class SignedPrekey  [L172]&#10;带身份签名的传统预密钥记录" COLOR="#963646" STYLE="bubble">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
        </node>
        <node ID="ID_1681" TEXT="class OneTimePrekey  [L180]&#10;仅供一次初始协商使用的传统预密钥" COLOR="#963646" STYLE="bubble">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
        </node>
        <node ID="ID_1682" TEXT="class PqOneTimePrekey  [L186]&#10;带签名的后量子一次性预密钥记录" COLOR="#963646" STYLE="bubble">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
        </node>
        <node ID="ID_1683" TEXT="class IdentityKeys  [L195]&#10;保存本机身份、签名预密钥和可补充的预密钥池" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_1684" TEXT="unused_opk_count()  [L208]&#10;统计尚未使用的一次性经典预密钥" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1685" TEXT="take_opk()  [L211]&#10;按标识取出一次性 X25519 私钥并更新可用状态" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1686" TEXT="take_pq_opk()  [L217]&#10;领取对应的一次性后量子私钥材料并更新可用状态" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1687" TEXT="needs_refill()  [L223]&#10;判断经典一次性预密钥池是否低于补充阈值" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1688" TEXT="needs_pq_refill()  [L226]&#10;判断后量子一次性预密钥池是否应补充" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1689" TEXT="refill_opks()  [L231]&#10;为身份生成并加入一批经典一次性预密钥" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1690" TEXT="refill_pq_opks()  [L241]&#10;生成并签署新的一批后量子一次性预密钥" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1691" TEXT="generate_identity()  [L260]&#10;组装新账号的签名、协商、预密钥及可用后量子材料" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_1692" TEXT="protocol.py&#10;编解码客户端信封并保留早期协议导入路径  (4 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1693" TEXT="encode_x3dh()  [L19]&#10;将初始握手公钥、签名、密钥标识和可选后量子字段编码为报文字段" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1694" TEXT="decode_x3dh()  [L35]&#10;核对初始握手字段并重建握手消息对象" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1695" TEXT="encode_ratchet_payload()  [L65]&#10;将棘轮报头、随机数、密文与可选的握手信息封装为传输载荷" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1696" TEXT="decode_ratchet_payload()  [L94]&#10;校验传输字段并还原棘轮消息及可能存在的首包数据" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_1697" TEXT="server.py&#10;接收 WebSocket 请求，按连接身份路由信封及通话帧  (13 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1698" TEXT="class RequestSocket  [L42]&#10;为应答附上对应请求编号的连接包装器" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_1699" TEXT="__init__()  [L45]&#10;给现有 WebSocket 增加按请求匹配回执的上下文" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1700" TEXT="send()  [L51]&#10;把当前请求编号附加到适用的应答中并写出消息" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1701" TEXT="begin_request()  [L77]&#10;记录处理当前请求时使用的请求标识" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1702" TEXT="end_request()  [L82]&#10;在一次请求结束时还原原来的上下文" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1703" TEXT="__getattr__()  [L85]&#10;将包装器未定义的属性访问转交给底层连接" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1704" TEXT="class ChatServer  [L89]&#10;负责连接、请求分派和消息转发的中继主对象" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_1705" TEXT="__init__()  [L90]&#10;创建并串联账号、群、社交和附件处理服务" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1706" TEXT="handler()  [L119]&#10;接收和校验连接上的请求或二进制帧，断线时注销会话" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1707" TEXT="dispatch()  [L173]&#10;识别请求类别并交给对应业务处理器" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1708" TEXT="on_envelope()  [L187]&#10;核对加密信封的收发关系并安排转交" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1709" TEXT="on_call_frame()  [L219]&#10;验证实时通话帧后尝试在线转发" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1710" TEXT="_forward()  [L236]&#10;优先交给在线收件人，无法在线送达时仅将可排队信封落库" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1711" TEXT="run_server()  [L256]&#10;启动开发用回环中继并管理数据库生命周期" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1712" TEXT="main()  [L268]&#10;读取本地中继命令行选项并运行异步服务" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_1756" TEXT="social.py&#10;检查好友、个人资料、隐私和动态的字段及大小  (15 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1757" TEXT="clean_display_name()  [L35]&#10;清理个人显示名称并核对允许长度" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1758" TEXT="clean_bio()  [L44]&#10;限制个人简介的文字长度和格式" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1759" TEXT="clean_avatar()  [L51]&#10;校验默认头像的颜色或标识" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1760" TEXT="clean_portrait()  [L71]&#10;校验头像图像编码和容量" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1761" TEXT="portrait_id()  [L84]&#10;为头像内容生成版本标识，供缓存识别变化" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1762" TEXT="clean_account_visibility()  [L89]&#10;限制个人主页允许的可见范围值" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1763" TEXT="clean_post_visibility()  [L96]&#10;校验单条朋友圈动态可选的可见范围" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1764" TEXT="clean_greeting()  [L103]&#10;清理好友申请的附言信息" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1765" TEXT="clean_moment_body()  [L110]&#10;检查朋友圈正文的格式及长度" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1766" TEXT="clean_moment_image()  [L117]&#10;检查动态配图的编码与大小" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1767" TEXT="clean_comment()  [L132]&#10;清理并验证动态评论的内容" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1768" TEXT="clean_filename()  [L141]&#10;规范传入文件名，移除路径等不允许的部分" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1769" TEXT="clean_file_payload()  [L147]&#10;核对文件对象中名称、数据编码与长度" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1770" TEXT="other_of()  [L167]&#10;根据一条双人关系记录定位当前用户的另一方" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1771" TEXT="pair_key()  [L171]&#10;为两个账号构造与输入顺序无关的关系键" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_1772" TEXT="social_api.py&#10;处理好友关系、资料、隐私和朋友圈的服务端请求  (27 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1773" TEXT="_card()  [L31]&#10;组装允许向查看者展示的用户资料卡" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1774" TEXT="friend_state()  [L45]&#10;按当前用户生成好友、申请、屏蔽和资料快照" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1775" TEXT="λ@65:22  [L65:22]&#10;用用户名作为好友列表的排序键" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1776" TEXT="λ@66:23  [L66:23]&#10;用用户名作为已拒绝列表的排序键" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1777" TEXT="push_social()  [L77]&#10;向需要更新关系状态的在线账号推送通知" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1778" TEXT="_can_see_moment()  [L89]&#10;结合发布范围及双方关系判断是否能查看某条动态" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1779" TEXT="_public_moment()  [L110]&#10;整理查看者可见的帖子、点赞及评论信息" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1780" TEXT="profile_for()  [L117]&#10;在同一响应内复用对应账号的公开资料，减少重复读取" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1781" TEXT="_require_visible()  [L154]&#10;查找目标动态并在无权查看时拒绝操作" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1782" TEXT="_notify_moment()  [L163]&#10;只向允许获知该动态的用户发送变化提示" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1783" TEXT="on_profile_get()  [L178]&#10;按当前访问条件读取个人资料或头像" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1784" TEXT="on_profile_set()  [L202]&#10;检查昵称、简介和头像等修改并保存个人资料" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1785" TEXT="on_privacy_get()  [L216]&#10;返回本人的隐私设置" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1786" TEXT="on_privacy_set()  [L220]&#10;更新隐私设置，并通知受可见范围影响的用户" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1787" TEXT="on_friend_list()  [L236]&#10;向当前账号返回可用的好友关系快照" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1788" TEXT="on_user_search()  [L240]&#10;按关键词和可搜索设置返回用户目录结果" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1789" TEXT="on_friend_request()  [L262]&#10;检查双方关系，发起好友申请或按规则直接建立关系" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1790" TEXT="on_friend_respond()  [L297]&#10;处理收到的好友申请并同步双方关系" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1791" TEXT="on_friend_remove()  [L323]&#10;移除好友关系并通知受影响的两端" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1792" TEXT="on_friend_block()  [L335]&#10;设置或撤销对目标账号的屏蔽" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1793" TEXT="on_moment_post()  [L345]&#10;检查动态内容与可见范围，保存后发送更新通知" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1794" TEXT="on_moment_delete()  [L367]&#10;检查作者权限并将动态标为删除" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1795" TEXT="on_moment_like()  [L378]&#10;核验可见性后切换一条动态的点赞状态" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1796" TEXT="on_moment_comment()  [L394]&#10;校验访问权限及评论内容并写入记录" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1797" TEXT="on_moment_feed()  [L411]&#10;过滤近期可见动态，优先返回列表所需信息" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1798" TEXT="on_moment_get()  [L423]&#10;重新检查可见性后获取动态详情或单独的图片内容" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1799" TEXT="handle_social()  [L454]&#10;按社交命令名将请求映射到对应处理函数" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_1800" TEXT="store.py&#10;兼容原先合并的客户端和服务端存储导入  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_1801" TEXT="terminal.py&#10;解析终端命令并运行文本输入循环  (7 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1802" TEXT="class CommandResult  [L68]&#10;表示一条终端命令的执行结果" COLOR="#963646" STYLE="bubble">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
        </node>
        <node ID="ID_1803" TEXT="status_line()  [L73]&#10;组合账号和连接等信息，生成命令行状态文字" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1804" TEXT="print_banner()  [L97]&#10;在传统终端模式打印启动信息与可用操作" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1805" TEXT="_history_text()  [L109]&#10;把聊天记录转换成适合终端展示的正文" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1806" TEXT="legacy_command_loop()  [L122]&#10;协调终端输入、来信显示与命令执行" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1807" TEXT="render_incoming()  [L125]&#10;按入站事件类型整理一条终端通知" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1808" TEXT="printer()  [L138]&#10;持续从收件队列读取事件并打印" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1809" TEXT="handle_line()  [L177]&#10;解析用户输入的普通文本或斜杠命令，分派到聊天引擎" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_1810" TEXT="ui.py&#10;在命令行绘制双栏会话、消息和状态提示  (47 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1811" TEXT="apply_theme()  [L62]&#10;按当前选择替换终端界面的颜色主题" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1812" TEXT="avatar_color()  [L77]&#10;根据账号名稳定选择终端头像配色" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1813" TEXT="clip()  [L82]&#10;按终端单元格宽度裁切文字" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1814" TEXT="wrap_cells()  [L98]&#10;依据中英文字符的实际列宽进行折行" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1815" TEXT="short_clock()  [L117]&#10;把时间戳显示为紧凑的时分" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1816" TEXT="day_label()  [L127]&#10;为终端消息生成日期分隔标记" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1817" TEXT="_utf8_len()  [L138]&#10;判断 UTF-8 起始字节对应的字符编码长度" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1818" TEXT="_esc_pending()  [L150]&#10;判断键盘缓冲中是否还有未接收完整的转义序列" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1819" TEXT="drain_keys()  [L160]&#10;从终端输入缓冲中拆出可处理的按键" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1820" TEXT="class ConvItem  [L249]&#10;表示终端左栏的一条会话" COLOR="#963646" STYLE="bubble">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
        </node>
        <node ID="ID_1821" TEXT="class UIState  [L259]&#10;维护当前终端的选中内容与输入状态" COLOR="#963646" STYLE="bubble">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
        </node>
        <node ID="ID_1822" TEXT="current_key()  [L269]&#10;取得当前选中的聊天会话标识" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1823" TEXT="list_conversations()  [L277]&#10;按会话状态与展示顺序列出可选的聊天" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1824" TEXT="λ@299:39  [L299:39]&#10;优先显示有历史的会话，按时间倒序排列，同一时间按标题排序" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1825" TEXT="note_incoming()  [L302]&#10;在收到新消息后更新终端会话与未读等状态" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1826" TEXT="_line()  [L319]&#10;将一行内容整理为带有样式的终端文本" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1827" TEXT="_bubble_lines()  [L340]&#10;按可用列宽构造消息气泡的多行输出" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1828" TEXT="class Frame  [L351]&#10;组合终端布局与绘制上下文" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_1829" TEXT="__init__()  [L352]&#10;保存终端外框的尺寸、内容与风格参数" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1830" TEXT="__rich_console__()  [L356]&#10;通过 Rich 向控制台逐行输出外框及内容" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1831" TEXT="build()  [L359]&#10;按可用尺寸创建终端界面的区域布局" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1832" TEXT="class TopBar  [L388]&#10;呈现终端顶部状态" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_1833" TEXT="__init__()  [L389]&#10;绑定顶部栏所需的应用状态" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1834" TEXT="__rich_console__()  [L392]&#10;渲染顶部账号、连接与操作提示" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1835" TEXT="class SideBar  [L405]&#10;绘制会话列表和侧边状态" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_1836" TEXT="__init__()  [L406]&#10;保存侧栏所需的会话目录与当前选择" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1837" TEXT="__rich_console__()  [L410]&#10;根据终端区域高度逐行渲染侧栏列表" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_1838" TEXT="line()  [L415]&#10;在指定列宽内填入一行侧栏内容" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_1839" TEXT="_row()  [L445]&#10;为某个会话生成含选中和未读状态的侧栏行" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1840" TEXT="class ChatPane  [L481]&#10;绘制聊天内容与提示" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_1841" TEXT="__init__()  [L482]&#10;准备当前会话展示区域的数据与尺寸" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1842" TEXT="__rich_console__()  [L486]&#10;组合会话头、消息区域及临时浮层的输出" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1843" TEXT="_header()  [L503]&#10;生成当前会话的标题与补充状态" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1844" TEXT="_overlay()  [L530]&#10;生成聊天区的临时覆盖内容" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1845" TEXT="_messages()  [L556]&#10;根据历史、可用高度和滚动位置渲染消息" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1846" TEXT="class Composer  [L612]&#10;处理终端输入区布局和编辑" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_1847" TEXT="__init__()  [L615]&#10;初始化命令行编辑区使用的数据" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1848" TEXT="__rich_console__()  [L618]&#10;通过 Rich 输出编辑框当前内容" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1849" TEXT="render_composer()  [L622]&#10;将输入提示、正文、光标和边缘组合成终端输入区" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1850" TEXT="_box_edge()  [L634]&#10;按宽度与方向绘制输入框横边" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1851" TEXT="_composer_middle()  [L648]&#10;渲染编辑框中间带文字和光标的部分" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1852" TEXT="_peer_subtitle()  [L679]&#10;为当前对端生成简要状态说明" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1853" TEXT="_composer_window()  [L693]&#10;截取当前编辑宽度内能容纳光标的正文片段" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1854" TEXT="edit()  [L710]&#10;处理按键对文本、光标和输入历史的修改" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1855" TEXT="_activate()  [L772]&#10;将指定会话切换为活动状态" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1856" TEXT="_cycle()  [L788]&#10;按方向循环切换可选会话" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1857" TEXT="_submit()  [L798]&#10;解析并提交当前编辑框内容，处理命令或正常聊天" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1858" TEXT="_refresh_directory()  [L830]&#10;从引擎同步可用用户和会话资料" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1859" TEXT="render_app()  [L839]&#10;将顶栏、侧栏、聊天内容与输入区组合成终端整屏" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1860" TEXT="_set_dark_chrome()  [L843]&#10;应用深色终端窗口的相关显示设置" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1861" TEXT="_reset_dark_chrome()  [L848]&#10;退出时恢复进入终端模式前的相关外观" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1862" TEXT="telegram_loop()  [L853]&#10;协调全屏交互、按键读取、界面重绘和消息收发" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1863" TEXT="on_readable()  [L866]&#10;文件描述符可读时唤醒输入处理逻辑" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1864" TEXT="run_interface()  [L958]&#10;选择终端交互模式并启动对应的界面循环" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_1865" TEXT="voice.py&#10;处理语音消息的 WAV、时长和波形  (8 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1866" TEXT="duration_ms()  [L14]&#10;按 PCM 的字节数、采样率和采样宽度换算时长" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1867" TEXT="format_duration()  [L20]&#10;把语音时长整理为语音条可用的短标签" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1868" TEXT="hold_should_cancel()  [L30]&#10;按手指或鼠标移动距离判断是否触发上滑取消" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1869" TEXT="read_voice()  [L35]&#10;校验语音时长与波形数据，忽略不合格的附加信息" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1870" TEXT="peaks_from_pcm()  [L55]&#10;按固定区间提取 PCM 峰值供绘制整段波形" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1871" TEXT="level_from_pcm()  [L76]&#10;估计当前录音片段的强度以显示实时音量" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1872" TEXT="pcm_to_wav()  [L81]&#10;给 PCM 加入规定音频参数，封装为 WAV 数据" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1873" TEXT="wav_to_pcm()  [L105]&#10;校验 WAV 格式并取出播放所需的 PCM 数据" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_1874" TEXT="x3dh.py&#10;以 X25519 完成 X3DH，混合路径加入 ML-KEM，派生会话初始秘密  (13 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1875" TEXT="class X3DHError  [L51]&#10;标识初始密钥协商或身份验证异常" COLOR="#963646" STYLE="bubble">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
        </node>
        <node ID="ID_1876" TEXT="x25519_dh()  [L55]&#10;使用本方私钥与对端公钥计算一项 X25519 共享结果" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1877" TEXT="hkdf_sk()  [L62]&#10;从经典协商材料派生初始共享秘密" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1878" TEXT="hkdf_pq_sk()  [L77]&#10;在独立的派生域内结合 DH、后量子秘密和公钥绑定数据" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1879" TEXT="_initiator_dh_material()  [L99]&#10;按发起者视角计算必要的三项及可选一次性预密钥对应的 DH 结果" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1880" TEXT="initiator_secret()  [L115]&#10;从发起方经典协商结果得到会话初始秘密" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1881" TEXT="initiator_hybrid_secret()  [L132]&#10;发起方执行后量子封装并与经典材料共同派生初始秘密" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1882" TEXT="_responder_dh_material()  [L154]&#10;按接收方视角以对应私钥恢复相同顺序的 DH 材料" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1883" TEXT="responder_secret()  [L170]&#10;接收方用经典协商结果重建初始秘密" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1884" TEXT="responder_hybrid_secret()  [L187]&#10;接收方解封后量子密文并结合 DH 恢复初始秘密" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1885" TEXT="initial_signed_payload()  [L211]&#10;按固定顺序拼接首次握手要求签名的字段" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1886" TEXT="sign_initial()  [L229]&#10;对首包使用的身份、临时公钥与封装相关材料签名" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1887" TEXT="verify_initial()  [L244]&#10;使用发送方身份公钥核验首包签名与绑定字段" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1888" TEXT="class InitialMessage  [L264]&#10;封装初始握手的公钥、签名与可选后量子字段" COLOR="#963646" STYLE="bubble">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
        </node>
        <node ID="ID_1889" TEXT="build_initial_message()  [L274]&#10;把握手材料和签名组合为对端可以验证的首包对象" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
    </node>
    <node ID="ID_8" TEXT="tests/&#10;自动化用例与测试辅助工具  (28 个文件 | 276 处函数)" COLOR="#135d71" POSITION="right" STYLE="bubble" FOLDED="true">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="true" />
      <node ID="ID_1890" TEXT="__init__.py&#10;将测试目录声明为可导入的包  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_1891" TEXT="conftest.py&#10;准备测试环境并处理 Windows 平台差异  (2 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1892" TEXT="pytest_ignore_collect()  [L16]&#10;根据平台或运行条件决定是否收集特定测试文件" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1893" TEXT="pytest_collection_modifyitems()  [L23]&#10;在收集后按环境标记需要跳过或单独启用的用例" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_1894" TEXT="large_file.py&#10;创建用于大文件边界测试的稀疏文件  (1 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1895" TEXT="large_test_file()  [L6]&#10;构造指定逻辑大小的测试文件，用于验证大文件限制" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_1896" TEXT="test_attachments.py&#10;验证分片交换、内容篡改、文件摘要和大小边界  (5 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1897" TEXT="test_roundtrip_and_history_omits_key()  [L26]&#10;检查分片往返可恢复内容且历史正文不泄露文件密钥" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1898" TEXT="test_tamper_swap_and_digest()  [L49]&#10;检查分片修改、交换次序及整文件摘要不符时的处理" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1899" TEXT="test_over_8gib_is_rejected()  [L78]&#10;验证超过 8 GiB 上限的文件被拒收" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1900" TEXT="test_video_cache_roundtrip_hides_plaintext()  [L99]&#10;确认本机视频密文缓存可还原且不直接保存明文" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1901" TEXT="test_stream_roundtrip_and_blob_frame_fits()  [L141]&#10;验证流式分片往返及编码后的帧大小限制" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_1902" TEXT="test_call.py&#10;覆盖语音信令、音频帧和中继转发  (8 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1903" TEXT="test_call_frames_reject_tampering_and_direction_mixups()  [L30]&#10;验证修改后的音频帧及错误方向的帧不能被接受" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1904" TEXT="invite_key()  [L82]&#10;从测试邀请材料中取出通话所用的密钥" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1905" TEXT="test_encrypted_call_is_relayed_not_stored()  [L86]&#10;检查通话帧仅由中继实时转发且不进入离线存储" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1906" TEXT="_wait_phase()  [L90]&#10;等待通话状态进入指定阶段，超时时结束用例" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1907" TEXT="_bodies()  [L105]&#10;收集测试产生的消息正文用于核对" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1908" TEXT="_call()  [L109]&#10;运行两端呼叫、接听、音频收发及结束的异步场景" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1909" TEXT="class _LogGrab  [L257]&#10;捕获并检查通话测试的日志" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_1910" TEXT="__init__()  [L258]&#10;初始化用于收集测试日志的处理器" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1911" TEXT="emit()  [L262]&#10;捕获一条服务日志供后续检查" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
      </node>
      <node ID="ID_1912" TEXT="test_desktop_access.py&#10;用隔离中继验证桌面设备注册和额外账号绑定  (7 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1913" TEXT="test_device_bound_accounts_and_one_use_exception()  [L17]&#10;检查每台设备的默认账号限制以及例外授权的单次使用" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1914" TEXT="run_enrollment()  [L21]&#10;执行注册、绑定和额外账号授权的异步流程" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1915" TEXT="account()  [L31]&#10;为设备注册场景建立指定测试账号" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1916" TEXT="λ@46:34  [L46:34]&#10;确认收到内容为 native one 的测试消息" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1917" TEXT="λ@78:36  [L78:36]&#10;确认收到内容为 native two 的测试消息" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1918" TEXT="test_device_proof_is_for_one_message_and_challenge()  [L90]&#10;确认设备签名只匹配原始请求和本次挑战" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1919" TEXT="test_expired_or_rolled_back_authorization_does_not_grant_access()  [L112]&#10;检查已过期或由回滚撤销的授权不能用于新增账号" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_1920" TEXT="test_double_ratchet.py&#10;验证普通双棘轮、乱序收取和重放处理  (11 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1921" TEXT="_bootstrap()  [L29]&#10;为两端建立可进行模拟收发的初始棘轮会话" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1922" TEXT="test_roundtrip_three_each_way()  [L46]&#10;确认双方各发三条后均能正确恢复消息" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1923" TEXT="test_same_dh_pub_two_messages_different_mk()  [L66]&#10;检查同一发送链复用公钥时每条消息仍有不同密钥" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1924" TEXT="test_dh_ratchet_increments_after_reply_and_mk_changes()  [L76]&#10;检查收到回复后发生 DH 换链且消息密钥改变" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1925" TEXT="test_out_of_order_still_decrypts()  [L102]&#10;以不同于发送的次序交付消息并检查解密结果" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1926" TEXT="test_late_old_chain_message_uses_pn_cache_after_dh_ratchet()  [L114]&#10;换链后投递旧链迟到消息，检查上一链长度产生的缓存" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1927" TEXT="test_replay_rejected()  [L127]&#10;重复投递已处理消息，确认触发重放拒收" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1928" TEXT="test_gcm_fails_on_flipped_byte()  [L135]&#10;修改密文字节，检查 GCM 拒绝且有效原包仍可解密" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1929" TEXT="test_forged_new_dh_header_does_not_advance_state()  [L150]&#10;验证未通过认证的新报头不会改变原会话" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1930" TEXT="test_skip_more_than_40_rejected()  [L171]&#10;检查要求跳过超过 40 条消息时触发窗口限制" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1931" TEXT="test_skip_exactly_40_then_decrypt()  [L183]&#10;检查恰好跳过 40 条时仍可恢复消息" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_1932" TEXT="test_e2e.py&#10;覆盖登录、私聊、群发、离线补投和拒收异常消息  (19 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1933" TEXT="wait_pred()  [L21]&#10;在限定时间内等待异步条件满足" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1934" TEXT="engine()  [L33]&#10;为指定测试账号构建独立聊天引擎" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1935" TEXT="make_friends()  [L37]&#10;让两个测试用户建立好友关系" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1936" TEXT="accept_group()  [L42]&#10;完成测试成员接受群邀请的必要步骤" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1937" TEXT="test_e2e_chat_group_tamper_and_offline()  [L58]&#10;启动覆盖私聊、群聊、异常信封和离线恢复的端到端场景" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1938" TEXT="_e2e()  [L62]&#10;运行测试中继与多个账号，依次检查投递、拒收和重启结果" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1939" TEXT="λ@100:38  [L100:38]&#10;等待 Bob 收到 Alice 的第一条问候" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1940" TEXT="λ@111:40  [L111:40]&#10;等待 Alice 收到 Bob 的回复" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1941" TEXT="λ@117:40  [L117:40]&#10;匹配 Carol 收到的私聊正文" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1942" TEXT="λ@119:40  [L119:40]&#10;匹配 Alice 收到的 Carol 回信" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1943" TEXT="λ@122:38  [L122:38]&#10;等待 Bob 收到同一会话的第二封信" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1944" TEXT="λ@129:38  [L129:38]&#10;确认再次投递同一信封触发重放拒绝" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1945" TEXT="λ@136:38  [L136:38]&#10;检查修改后的信封被重放检查或 GCM 认证拒绝" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1946" TEXT="λ@146:37  [L146:37]&#10;确认 Bob 收到群发问候" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1947" TEXT="λ@147:39  [L147:39]&#10;确认 Carol 也收到同一条群发问候" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1948" TEXT="λ@155:37  [L155:37]&#10;等待 Bob 收到属于三人组的事件" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1949" TEXT="λ@158:38  [L158:38]&#10;确认新成员 Dave 收到入群后的新消息" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1950" TEXT="λ@181:34  [L181:34]&#10;筛选群状态校验错误" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1951" TEXT="λ@203:38  [L203:38]&#10;确认 Bob 重连后能够收到离线消息" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
      </node>
      <node ID="ID_1952" TEXT="test_file_e2e.py&#10;验证加密文件上传、群隔离、重试及离线下载  (18 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1953" TEXT="test_file_upload_group_tamper_offline_and_retry()  [L29]&#10;运行附件上传、群交付、异常数据、离线和重试的集成测试" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1954" TEXT="_all()  [L33]&#10;创建独立中继及客户端，按顺序执行附件测试场景" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1955" TEXT="_capture_server_log()  [L70]&#10;捕获中继日志，检查附件敏感信息是否出现在日志中" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1956" TEXT="_roundtrip_and_blind()  [L79]&#10;检查收件内容一致、服务端不可直接读取正文以及文件上限" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1957" TEXT="capture()  [L83]&#10;观察服务端实际收到的附件信封以供断言" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1958" TEXT="λ@93:33  [L93:33]&#10;等待 Bob 收到带附件元数据的文件消息" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1959" TEXT="_group_isolation()  [L137]&#10;核对不同群成员的文件交付范围和收件权限" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1960" TEXT="capture()  [L144]&#10;记录群发中逐个投递的信封供收件人核对" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1961" TEXT="λ@153:9  [L153:9]&#10;匹配 Bob 的同名群附件 same.txt" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1962" TEXT="λ@159:9  [L159:9]&#10;匹配 Carol 的同名群附件 same.txt" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1963" TEXT="_retry_does_not_ratchet_twice()  [L175]&#10;检查重试使用原始待发内容而不重复推进棘轮" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1964" TEXT="λ@177:26  [L177:26]&#10;等待用于建立初始会话的消息" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1965" TEXT="flaky()  [L182]&#10;模拟一次临时投递失败来触发附件重试" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1966" TEXT="λ@205:9  [L205:9]&#10;匹配重试发送后的 retry.txt 附件" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1967" TEXT="_video_cache()  [L212]&#10;核验视频密文缓存、本机播放与保存行为" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1968" TEXT="λ@223:9  [L223:9]&#10;等待视频附件 clip.mp4 到达" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1969" TEXT="_offline_tamper_and_delivery()  [L271]&#10;在离线投递时检查异常分片和后续正常附件的处理结果" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1970" TEXT="λ@306:13  [L306:13]&#10;等待认证失败事件或离线附件 later.bin 到达" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
      </node>
      <node ID="ID_1971" TEXT="test_groups.py&#10;检查签名群状态的创建、加人和版本连续性  (8 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1972" TEXT="_genesis()  [L16]&#10;生成群组测试使用的初始成员和签名状态" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1973" TEXT="test_genesis_state_self_consistent()  [L22]&#10;验证新建群的状态字段与签名互相一致" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1974" TEXT="test_genesis_signature_binds_members()  [L32]&#10;检查初始签名绑定实际成员列表" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1975" TEXT="test_add_links_epoch_and_prev_hash()  [L49]&#10;检查新增成员后版本递增且引用正确的上一摘要" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1976" TEXT="test_add_by_non_member_rejected()  [L61]&#10;确认非成员不能签署可接受的成员增加操作" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1977" TEXT="test_epoch_gap_rejected()  [L70]&#10;检查缺少中间版本的状态变更被拒绝" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1978" TEXT="test_prev_hash_tamper_rejected()  [L87]&#10;验证不匹配的上一状态摘要无法通过检查" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1979" TEXT="test_member_removal_rejected()  [L104]&#10;确认当前只支持增加成员的流程拒绝删除成员" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_1980" TEXT="test_gui.py&#10;回归桌面输入、联系人、消息列表与媒体交互  (25 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_1981" TEXT="class FakeWorker  [L16]&#10;模拟后台线程，记录界面提交的业务命令" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_1982" TEXT="__init__()  [L29]&#10;初始化界面测试中的模拟工作线程和命令记录" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1983" TEXT="submit()  [L33]&#10;记录界面提交的命令与参数供断言" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1984" TEXT="push_call_audio()  [L36]&#10;模拟向后台提交麦克风帧的接口" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1985" TEXT="stop_async()  [L39]&#10;模拟后台线程发起异步停止" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1986" TEXT="wait()  [L42]&#10;模拟等待线程结束并返回结果" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1987" TEXT="app()  [L46]&#10;构造或复用离屏 Qt 应用实例" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1988" TEXT="snapshot()  [L50]&#10;生成带示例好友、会话和资料的界面快照" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1989" TEXT="test_login_and_modern_chat_window()  [L82]&#10;检查登录窗口与聊天主窗口的主要交互入口" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1990" TEXT="test_composer_enter_shift_and_ime()  [L134]&#10;检查回车、组合键与输入法预编辑的输入行为" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_1991" TEXT="λ@144:32  [L144:32]&#10;统计输入框发出的发送信号" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_1992" TEXT="λ@163:37  [L163:37]&#10;记录输入法组合输入期间是否误发发送信号" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_1993" TEXT="test_composer_grows_then_caps_at_six_lines()  [L191]&#10;确认多行输入时自动增高并在第六行封顶" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1994" TEXT="test_message_groups_only_show_avatar_on_the_first()  [L217]&#10;确认连续同一发言者的首条消息才显示头像" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1995" TEXT="test_incoming_friend_request_can_be_accepted()  [L258]&#10;从界面接受一条收到的好友申请并核对命令" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1996" TEXT="test_stage_send_and_paint_file_bubble()  [L306]&#10;检查附件暂存、确认发送及文件气泡绘制" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1997" TEXT="test_people_picker_cancel_and_finish()  [L396]&#10;检查人员选择器的取消与完成两条路径" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1998" TEXT="test_contacts_sections_partial_search_and_preview()  [L432]&#10;核对通讯录分节、部分关键词查找及预览" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_1999" TEXT="test_large_video_preview_and_receive_progress()  [L512]&#10;验证大视频的预览状态与接收进度显示" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2000" TEXT="test_encrypted_video_requests_cache_playback()  [L591]&#10;检查打开加密视频时请求缓存播放并在失败后复原" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2001" TEXT="_jpeg_b64()  [L646]&#10;生成用来测试图片展示的 JPEG Base64 样本" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2002" TEXT="test_moment_cards_stay_in_a_centered_column()  [L660]&#10;检查朋友圈动态列在不同窗口宽度下居中" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2003" TEXT="test_empty_group_invite_and_group_search()  [L704]&#10;验证空成员建群、后续邀请和群组查找入口" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2004" TEXT="test_pending_group_does_not_unlock_chat()  [L780]&#10;检查等待时不能发送消息、拒绝后关闭入口和群主审批按钮" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2005" TEXT="test_voice_message_bubble_and_hold_to_send()  [L808]&#10;检查语音气泡和长按录制后发送的界面操作" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2006" TEXT="test_voice_call_overlay_answers_and_hangs_up()  [L891]&#10;检查通话浮层的接听与挂断命令" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_2007" TEXT="test_hybrid_ratchet.py&#10;验证混合棘轮的换链、降级拒绝和旧状态迁移  (8 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2008" TEXT="_hybrid_bootstrap()  [L23]&#10;初始化带后量子材料的双端棘轮测试会话" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2009" TEXT="test_hybrid_roundtrip_both_directions()  [L58]&#10;核对混合链双方来回通信均可解密" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2010" TEXT="test_missing_pq_on_new_chain_rejected()  [L73]&#10;确认新混合链缺少后量子封装时拒绝处理" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2011" TEXT="test_tampered_pq_ct_fails_cleanly()  [L86]&#10;确认后量子封装内容不符时安全失败" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2012" TEXT="test_legacy_session_migrates_to_hybrid_on_reply()  [L99]&#10;验证符合升级条件的旧会话在回复时转入混合链" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2013" TEXT="test_pq_state_survives_store_roundtrip()  [L128]&#10;检查后量子状态在本机保存和重新读取后保持一致" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2014" TEXT="test_engine_upgrades_legacy_session_before_send()  [L147]&#10;检查引擎发送前能按条件补齐旧会话的后量子材料" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2015" TEXT="fake_request()  [L176]&#10;为旧会话升级测试返回预先准备的请求应答" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
      </node>
      <node ID="ID_2016" TEXT="test_local_messages.py&#10;验证本机消息与重试文本密封保存、重开后搜索及元数据校验  (1 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2017" TEXT="test_message_and_retry_text_are_sealed_and_searchable_after_reopen()  [L8]&#10;检查本机消息和重试文本加密存储，并在重新打开账号后可正常检索" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_2018" TEXT="test_logic.py&#10;检查输入规则及消息的分组逻辑  (5 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2019" TEXT="test_enter_action_respects_shift_and_composition()  [L17]&#10;覆盖回车发送、Shift 换行和输入法组合输入的判断" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2020" TEXT="test_composer_height_caps_at_six_lines()  [L26]&#10;检查消息编辑器高度最多容纳六行" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2021" TEXT="test_consecutive_messages_share_one_avatar()  [L35]&#10;确认同一人连续发言时共用一个头像" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2022" TEXT="test_thousand_messages_still_group()  [L51]&#10;检查千条消息下仍能正确划分连续发言" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2023" TEXT="test_day_reply_and_security_copy()  [L63]&#10;核对日期分隔、引用回复以及加密提示文案" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_2024" TEXT="test_native_app.py&#10;在本地 TLS 服务上驱动真实桌面工作线程和窗口  (33 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2025" TEXT="test_service()  [L23]&#10;创建供原生桌面界面测试连接的临时中继服务" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2026" TEXT="serve()  [L30]&#10;在独立事件循环里运行测试监听服务" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2027" TEXT="λ@37:38  [L37:38]&#10;在线程中启动异步测试服务" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2028" TEXT="wait_for()  [L47]&#10;轮询 Qt 事件，等待待测界面达到指定状态" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2029" TEXT="desktop()  [L58]&#10;准备临时桌面配置、控制器和账号环境" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2030" TEXT="close_options()  [L74]&#10;定位窗口关闭时提供的操作选项" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2031" TEXT="register()  [L84]&#10;从测试登录界面完成账号注册" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2032" TEXT="test_cancel_close_preserves_login_form_and_only_one_prompt()  [L93]&#10;验证取消关闭会保留登录表单并且只出现一个确认框" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2033" TEXT="test_escape_in_login_does_not_bypass_choices_and_exit_is_explicit()  [L112]&#10;确认 Esc 不会绕过关闭选择，只有明确退出才结束应用" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2034" TEXT="test_close_chat_minimize_and_cancel_keep_draft_and_session()  [L126]&#10;检查最小化及取消关闭后会话和草稿仍然存在" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2035" TEXT="λ@128:27  [L128:27]&#10;等待关闭确认测试的主窗口出现" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2036" TEXT="λ@146:27  [L146:27]&#10;确认退出后工作线程已停止" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2037" TEXT="test_receive_messages_during_close_dialog_and_while_minimized()  [L150]&#10;验证关闭确认框可见和窗口最小化时仍能收件" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2038" TEXT="λ@152:27  [L152:27]&#10;等待接收消息测试的主窗口出现" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2039" TEXT="until()  [L157]&#10;等待指定来件或窗口条件成立" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2040" TEXT="exercise()  [L163]&#10;在另一端发消息并分别检查两个窗口状态下的收件" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2041" TEXT="λ@170:25  [L170:25]&#10;等待对方好友列表出现 laptop" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2042" TEXT="λ@174:25  [L174:25]&#10;确认关闭确认框显示时仍收到消息" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2043" TEXT="λ@177:25  [L177:25]&#10;确认窗口最小化后仍收到消息" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_2044" TEXT="test_login_completing_during_close_choice_preserves_user_intent()  [L186]&#10;覆盖登录完成与关闭选择并发时用户意图的保留" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2045" TEXT="λ@191:27  [L191:27]&#10;等待登录与关闭选择并发时出现主窗口" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2046" TEXT="test_reconnect_after_long_network_loss_and_reject_an_untrusted_service()  [L200]&#10;核验长时间断网后重连以及对不受信服务的处理" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2047" TEXT="delay()  [L212]&#10;缩短或控制重试等待，使测试按预期时序执行" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2048" TEXT="flaky()  [L215]&#10;模拟多次网络故障再恢复连接" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2049" TEXT="untrusted()  [L220]&#10;模拟服务身份不符合已固定配置的情况" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2050" TEXT="exercise()  [L223]&#10;驱动网络故障、重连和不可信服务的完整测试步骤" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2051" TEXT="test_window_login_restart_and_profile_lock()  [L235]&#10;验证界面登录、重新启动和同一配置的单实例锁" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2052" TEXT="start()  [L239]&#10;启动一个隔离的应用控制器" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2053" TEXT="attempt()  [L245]&#10;尝试获取同一配置的应用锁或再次进入登录流程" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2054" TEXT="stop()  [L252]&#10;停止测试应用并释放所用资源" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2055" TEXT="λ@262:23  [L262:23]&#10;等待首次登录成功或按钮恢复可用" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2056" TEXT="λ@279:23  [L279:23]&#10;等待重开窗口的连接按钮可用" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2057" TEXT="λ@283:23  [L283:23]&#10;等待重开后的登录得到结果" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
      </node>
      <node ID="ID_2058" TEXT="test_native_gui.py&#10;覆盖注册、解锁和添加账号的 Qt 表单  (8 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2059" TEXT="test_native_login_has_no_web_entry_or_prefilled_credentials()  [L15]&#10;检查登录界面没有网页端入口且没有预填凭据" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2060" TEXT="test_disconnected_installer_requires_trusted_profile()  [L76]&#10;确认通用安装包首次启动必须取得受信任的连接配置" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2061" TEXT="test_desktop_and_narrow_layout()  [L86]&#10;检查标准桌面宽度与窄窗口两种布局" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2062" TEXT="test_science_building_fits_login_and_keeps_both_towers_in_view()  [L130]&#10;检查登录背景取景能同时保留理科大楼两座楼体" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2063" TEXT="test_login_still_works_without_the_campus_image()  [L160]&#10;确认校园插图缺失时仍可使用登录控件" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2064" TEXT="test_private_thread_hides_previews_and_checks_the_right_identity()  [L172]&#10;检查私密分会话隐藏摘要且核对的是实际对端身份" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2065" TEXT="test_switching_recipients_does_not_move_drafts_or_attachments()  [L201]&#10;确认切换收件人时不会把草稿或待发附件带给其他人" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2066" TEXT="test_resizing_reflows_message_height_before_paint()  [L232]&#10;验证消息宽度改变后在绘制前已重新计算行高" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_2067" TEXT="test_native_service.py&#10;验证 TLS 服务、连接资料、设备密钥持久化和来源限制  (6 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2068" TEXT="test_native_tls_accepts_only_the_expected_server()  [L14]&#10;核对原生 TLS 连接仅接受预先配置的服务身份" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2069" TEXT="exercise_tls()  [L18]&#10;创建临时 TLS 服务并执行受信与不受信两种连接" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2070" TEXT="test_credentials_survive_restart_and_bad_credentials_never_regenerate()  [L53]&#10;验证重启后密钥仍可读取，损坏凭据不会触发静默重建" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2071" TEXT="class Store  [L58]&#10;在测试中模拟操作系统的凭据存储" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_2072" TEXT="get_password()  [L61]&#10;从测试替身读取保存的凭据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2073" TEXT="set_password()  [L64]&#10;在内存凭据替身中写入指定账号值" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_2074" TEXT="test_reject_incomplete_or_redirected_profile()  [L94]&#10;检查不完整或被改到其他目的地的服务配置遭拒" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_2075" TEXT="test_pio.py&#10;检查定位读写的兼容实现、短写与游标保护  (3 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2076" TEXT="test_positioned_io_without_native_calls()  [L9]&#10;在缺少原生定位接口的环境里验证偏移读写" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2077" TEXT="λ@14:38  [L14:38]&#10;模拟每次最多只写五个字节的系统调用" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2078" TEXT="transfer()  [L20]&#10;并发执行指定区间的数据传输并检查内容" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
      </node>
      <node ID="ID_2079" TEXT="test_pq_opk.py&#10;检查一次性后量子预密钥的发放、验证、消耗和补充  (9 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2080" TEXT="test_identity_roundtrip_keeps_pq_opks()  [L30]&#10;检查身份材料保存再加载后仍包含一次性后量子密钥" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2081" TEXT="test_fetch_bundle_pops_pq_opk_only_when_asked()  [L45]&#10;检查只有明确请求才会取走一次性后量子预密钥" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2082" TEXT="test_register_payload_stays_under_frame_limit()  [L75]&#10;核对注册报文在约定的最大帧范围内" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2083" TEXT="test_server_rejects_bad_pq_opk_signature()  [L98]&#10;验证中继拒绝签名不合法的一次性后量子预密钥" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2084" TEXT="test_old_vault_refills_pq_opks()  [L112]&#10;验证旧版保险库可以补齐一次性后量子密钥" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2085" TEXT="fake_request()  [L123]&#10;模拟中继对补充公钥请求的应答" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2086" TEXT="test_classic_handshake_refused_when_pq_present()  [L137]&#10;检查已有后量子材料的收端拒绝缺少混合材料的经典握手" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2087" TEXT="test_upgrade_fetch_does_not_ask_to_consume_pq_opk()  [L171]&#10;检查旧会话升级时仅取所需的长期公钥" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2088" TEXT="fake_request()  [L185]&#10;记录升级时发出的取包参数并返回测试公钥包" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
      </node>
      <node ID="ID_2089" TEXT="test_pqxdh.py&#10;检查混合握手两端的一致性与传统会话路径  (8 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2090" TEXT="_hybrid_sk_pair()  [L19]&#10;构造混合握手双方并分别计算共享秘密" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2091" TEXT="test_hybrid_sk_equal_with_opk()  [L42]&#10;检查带经典一次性预密钥时混合握手结果一致" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2092" TEXT="test_hybrid_sk_equal_without_opk()  [L48]&#10;检查没有经典一次性预密钥时混合握手结果仍一致" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2093" TEXT="test_hybrid_sk_differs_from_classic()  [L53]&#10;确认混合与经典派生路径在相同场景使用不同材料" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2094" TEXT="test_initial_signature_binds_pq_ct_and_pq_pub()  [L70]&#10;检查初始签名覆盖后量子封装密文和所用公钥" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2095" TEXT="test_one_time_pq_matches_and_long_term_key_does_not()  [L118]&#10;验证一次性预密钥的配对结果与长期密钥情形有别" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2096" TEXT="test_encapsulation_key_is_bound_into_hkdf_and_signature()  [L159]&#10;检查封装公钥同时参与密钥派生和首包签名绑定" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2097" TEXT="test_classic_path_still_works()  [L207]&#10;验证双方只支持经典方式时仍可正常协商" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_2098" TEXT="test_privacy.py&#10;验证私密等级、多条会话和本机媒体缓存  (15 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2099" TEXT="_sealed_record()  [L22]&#10;为隐私用例生成本机加密的媒体记录" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2100" TEXT="test_history_body_with_blob_id_is_unsaved()  [L34]&#10;核验只有远端附件标识时历史不会误显为已另存" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2101" TEXT="test_conversation_privacy_store_roundtrip()  [L52]&#10;检查隐私等级写入、重新打开及恢复" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2102" TEXT="test_media_save_allowed_logic()  [L63]&#10;覆盖普通与高隐私级别下不同媒体类型的另存规则" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2103" TEXT="_finish()  [L82]&#10;模拟一个入站媒体任务的下载完成过程" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2104" TEXT="fake_download_to_cache()  [L83]&#10;用预备好的缓存替代真实的网络分片下载" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2105" TEXT="fake_request()  [L91]&#10;模拟中继完成回执以便检查本机状态" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2106" TEXT="test_media_not_saved_by_default_and_save_writes_plaintext()  [L100]&#10;确认收到媒体不自动另存，用户明确保存时能导出明文" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2107" TEXT="test_high_privacy_cannot_save()  [L132]&#10;确认私密会话中受限媒体不能另存为明文" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2108" TEXT="test_new_file_job_avoids_sqlite_in_worker_thread()  [L152]&#10;检查创建附件任务时后台文件线程不会直接操作 SQLite 连接" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2109" TEXT="run()  [L167]&#10;在异步环境中实际执行新建文件任务的测试步骤" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2110" TEXT="test_thread_is_announced_and_keeps_its_privacy()  [L188]&#10;核对新分会话会通知对端且保留自己的隐私等级" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2111" TEXT="_thread()  [L192]&#10;建立双方分会话并检查通知、存储和等级恢复" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2112" TEXT="λ@206:30  [L206:30]&#10;筛选标志新会话开始的消息" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2113" TEXT="λ@211:36  [L211:36]&#10;确认收到仅属于该聊天的正文" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
      </node>
      <node ID="ID_2114" TEXT="test_security_regressions.py&#10;验证固定身份、异常网络字段与可靠离线队列  (4 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2115" TEXT="test_pinned_identity_cannot_be_silently_replaced()  [L14]&#10;验证已固定的对端身份不能无提示被替换" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2116" TEXT="fake_request()  [L29]&#10;模拟返回与原身份不符的公开资料" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2117" TEXT="test_malformed_ratchet_payload_rejected()  [L61]&#10;确认结构错误的棘轮载荷在解码时被拒收" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2118" TEXT="test_offline_queue_can_delete_only_delivered_prefix()  [L74]&#10;检查离线推送中断时只删除已成功交付的队首记录" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_2119" TEXT="test_session_recovery.py&#10;结合真实本机库验证丢包、重试、乱序和会话恢复  (20 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2120" TEXT="class Link  [L15]&#10;在可控传输条件下连接两个真实本机引擎" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_2121" TEXT="__init__()  [L16]&#10;为会话恢复场景准备两端账号、存储和模拟链路" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2122" TEXT="reopen()  [L22]&#10;从同一份本机数据库重启用户引擎" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2123" TEXT="close()  [L36]&#10;关闭模拟链路及两端的本机资源" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2124" TEXT="request()  [L40]&#10;模拟中继收发、取公钥与应答操作" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2125" TEXT="send()  [L54]&#10;运行一端发送并保留其实际信封" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2126" TEXT="receive()  [L59]&#10;把选定的信封交给收件侧处理" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2127" TEXT="link()  [L68]&#10;构造供测试使用的完整双端通信环境" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2128" TEXT="test_full_envelopes_and_late_messages_across_restarts()  [L76]&#10;验证全封装信封在多次重启后仍能接收迟到消息" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2129" TEXT="scenario()  [L77]&#10;按乱序交付、双向换链和重新打开的次序核对补收与重复拒绝" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2130" TEXT="test_failure_to_store_session_does_not_consume_prekeys()  [L104]&#10;检查会话写入失败时不会耗用一次性预密钥" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2131" TEXT="scenario()  [L105]&#10;模拟持久化异常，比较前后预密钥状态并再次处理有效信封" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2132" TEXT="test_rejected_metadata_and_wrong_peer_leave_valid_message_usable()  [L124]&#10;验证元数据或发送者不符的输入不会破坏随后合法消息的解密" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2133" TEXT="scenario()  [L125]&#10;依次送入不符的元数据、错误对端和合法原件，比较会话结果" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2134" TEXT="test_failed_outbox_transaction_never_advances_a_chain()  [L142]&#10;检查发件箱事务写入失败不会提前推进发送链" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2135" TEXT="scenario()  [L143]&#10;模拟 SQLite 写入失败并核对内存、磁盘和网络发送记录" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2136" TEXT="test_outbox_after_restart_retries_exact_frame()  [L162]&#10;验证重启后按原始密文帧重发，避免二次推链" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2137" TEXT="scenario()  [L163]&#10;模拟确认丢失、重启与清队列并核对实际发出的信封" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2138" TEXT="timeout()  [L164]&#10;在请求阶段模拟中继确认超时" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_2139" TEXT="test_hybrid_state_requires_full_encapsulation()  [L185]&#10;核验已有混合状态收到缺少完整封装的信封时拒绝处理" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2140" TEXT="scenario()  [L188]&#10;比较缺少封装与完整信封下的会话状态与解密结果" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
      </node>
      <node ID="ID_2141" TEXT="test_social.py&#10;覆盖好友申请、隐私、群同意流程和动态互动  (27 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2142" TEXT="engine()  [L22]&#10;为社交集成场景创建可连接的用户引擎" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2143" TEXT="wait_until()  [L26]&#10;等待异步社交事件满足断言条件" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2144" TEXT="test_cleaners_reject_oversize_avatar_and_file()  [L36]&#10;检查头像及文件内容的允许大小边界" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2145" TEXT="test_social_friends_moments_privacy_and_files()  [L45]&#10;启动好友、动态、可见性与文件的联动验证" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2146" TEXT="_social()  [L49]&#10;按多用户操作次序核验关系、动态权限与传输结果" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2147" TEXT="λ@67:26  [L67:26]&#10;检查 Bob 收到 Alice 的好友申请" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2148" TEXT="λ@70:26  [L70:26]&#10;检查 Alice 能看到 Bob 的拒绝记录" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2149" TEXT="λ@75:26  [L75:26]&#10;等待 Bob 收到 Alice 重新发起的申请" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2150" TEXT="λ@77:26  [L77:26]&#10;检查 Alice 与 Bob 的好友关系双向同步" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2151" TEXT="λ@79:26  [L79:26]&#10;在 Bob 的私聊记录中查找同意后发送的消息" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2152" TEXT="λ@82:26  [L82:26]&#10;确认 Bob 和 Carol 的好友关系已同步" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2153" TEXT="λ@102:26  [L102:26]&#10;检查 Dave 的好友列表已出现 Alice" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2154" TEXT="λ@105:26  [L105:26]&#10;确认 Bob 已看到 Alice 的新显示名" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2155" TEXT="λ@121:13  [L121:13]&#10;等待指定动态同时出现 Bob 的点赞和目标评论" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2156" TEXT="λ@157:26  [L157:26]&#10;验证隐身对好友和本人的显示不同" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2157" TEXT="λ@166:26  [L166:26]&#10;确认已删除的动态从 Alice 的列表消失" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2158" TEXT="λ@170:26  [L170:26]&#10;在 Bob 的历史记录中查找 note.txt" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2159" TEXT="test_group_consent_search_and_empty_group()  [L182]&#10;验证空群创建、群搜索与同意后入群流程" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2160" TEXT="_wait_member()  [L186]&#10;等到指定账号出现在目标群成员表中" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2161" TEXT="λ@188:9  [L188:9]&#10;确认所有参与端都看到了指定群成员" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2162" TEXT="_group_consent()  [L193]&#10;模拟邀请、拒绝与主动申请，检查各端的成员状态同步" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2163" TEXT="λ@209:26  [L209:26]&#10;确认群同意测试所需的双方好友关系" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2164" TEXT="λ@212:26  [L212:26]&#10;等待 Alice 的好友名单包含 Carol" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2165" TEXT="λ@248:13  [L248:13]&#10;检查 Alice 的群申请列表中是否出现 Carol" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2166" TEXT="test_member_invitation_needs_both_decisions()  [L267]&#10;运行普通成员邀请好友时的双方确认用例" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2167" TEXT="_member_invitation()  [L271]&#10;覆盖任意确认顺序、拒绝重邀、过期提交和群主重启" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2168" TEXT="test_upgrade_does_not_treat_member_as_owner()  [L340]&#10;核对旧审批数据迁移不会把普通成员的决定当成群主同意" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_2169" TEXT="test_store.py&#10;验证使用本机口令解锁后恢复持久化会话  (2 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2170" TEXT="test_password_unlocks_ratchet_and_continues()  [L9]&#10;检查输入正确口令后可恢复会话并继续加密收发" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2171" TEXT="test_session_and_outbox_commit_together()  [L39]&#10;检查棘轮会话和待发信封必须在同一事务提交" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_2172" TEXT="test_ui.py&#10;检查终端键盘操作、布局与安全提示  (10 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2173" TEXT="class MemStore  [L18]&#10;为终端界面测试提供内存中的历史数据" COLOR="#963646" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_2174" TEXT="__init__()  [L19]&#10;建立终端界面测试用的内存历史数据" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2175" TEXT="get_history()  [L29]&#10;从模拟存储返回指定会话记录" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2176" TEXT="recent_messages()  [L32]&#10;从模拟存储返回近期消息" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2177" TEXT="_engine()  [L40]&#10;为终端画面准备具有测试数据的聊天引擎" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2178" TEXT="test_drain_keys_utf8_and_arrows()  [L55]&#10;检查中文多字节按键与方向键序列的输入解析" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2179" TEXT="test_edit_composer_and_chat_switch()  [L83]&#10;核验文本编辑与当前会话切换操作" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2180" TEXT="test_sidebar_orders_recent_chat_first()  [L96]&#10;核对侧栏按最近会话优先的规则排序" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2181" TEXT="test_render_shows_project_bubbles_and_security()  [L107]&#10;检查应用名、聊天气泡和安全信息可被渲染" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2182" TEXT="test_narrow_layout_hides_sidebar_but_keeps_chat()  [L125]&#10;确认窄终端隐藏侧栏后仍保留聊天区域" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2183" TEXT="test_tty_boots_project_name()  [L139]&#10;用伪终端检查程序启动时能显示项目名称" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_2184" TEXT="test_voice.py&#10;检查语音波形、语音附件和密文缓存  (7 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2185" TEXT="_pcm()  [L35]&#10;生成已知采样长度的 PCM 测试音频" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2186" TEXT="test_wav_duration_and_cancel_gesture()  [L41]&#10;检查 WAV 转换、时长换算和上滑取消手势" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2187" TEXT="test_voice_history_has_no_key()  [L61]&#10;确认语音历史不含附件解密密钥" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2188" TEXT="test_plain_wav_attachment_is_not_a_voice_message()  [L92]&#10;验证普通 WAV 附件不会自动变成语音留言" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2189" TEXT="test_voice_is_sealed_and_delivered()  [L126]&#10;核对语音内容加密后能在对端还原、展示和播放" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2190" TEXT="_deliver()  [L130]&#10;启动语音收发双方并检查实际传输及历史记录" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2191" TEXT="λ@152:13  [L152:13]&#10;筛选附件元数据中标为语音的文件消息" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
      </node>
      <node ID="ID_2192" TEXT="test_x3dh.py&#10;验证有无一次性预密钥时传统握手的双方结果  (6 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2193" TEXT="_sk_pair()  [L19]&#10;生成经典握手的两端协商结果供断言" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2194" TEXT="test_both_sides_sk_equal_with_opk()  [L34]&#10;检查存在一次性预密钥时双方派生值一致" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2195" TEXT="test_both_sides_sk_equal_without_opk()  [L40]&#10;检查缺少一次性预密钥时双方仍能协商一致" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2196" TEXT="test_with_and_without_opk_produce_different_sk()  [L46]&#10;对比是否使用一次性预密钥这两种路径的结果" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2197" TEXT="test_spk_signature_binds_username()  [L57]&#10;确认签名预密钥的认证输入绑定账号名称" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2198" TEXT="test_initial_message_signature()  [L67]&#10;检查首包签名对握手材料的约束与验证" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
    </node>
    <node ID="ID_9" TEXT="scripts/&#10;实验、演示与辅助脚本  (4 个文件 | 10 处函数)" COLOR="#135d71" POSITION="right" STYLE="bubble" FOLDED="true">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="true" />
      <node ID="ID_144" TEXT="check_architecture.py&#10;静态检查模块依赖、循环导入和打包清单  (5 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_145" TEXT="module()  [L20]&#10;把源码相对路径转换成 Python 模块导入名" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_146" TEXT="imports()  [L24]&#10;提取运行时导入依赖并排除仅供类型检查的引用" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_147" TEXT="check_edge()  [L41]&#10;检查一次导入是否跨越桌面、共享代码或服务端的依赖边界" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_148" TEXT="reachable()  [L71]&#10;从指定入口遍历可到达的全部模块" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_149" TEXT="main()  [L82]&#10;检查循环依赖、服务部署清单与桌面打包范围是否符合约束" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_150" TEXT="demo_attack.py&#10;在本地演示核对身份指纹的意义  (1 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_151" TEXT="main()  [L19]&#10;运行仓库自带的消息认证与异常处理演示，报告各项校验结果" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_152" TEXT="demo_group_attack.py&#10;在本地演示对伪造群成员信息的拒绝  (2 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_153" TEXT="try_verify()  [L24]&#10;执行群状态验证示例并显示接受或拒绝结果" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_154" TEXT="main()  [L34]&#10;组织群成员变更及异常状态样例，演示签名链校验" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_155" TEXT="demo_paper_binding.py&#10;说明三篇论文与项目实现的对应关系  (2 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_156" TEXT="section()  [L54]&#10;在控制台输出演示分节标题" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_157" TEXT="main()  [L59]&#10;串联实现与设计依据的教学示例并报告检查结果" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
    </node>
    <node ID="ID_10" TEXT="desktop/&#10;原生客户端打包、版本与安装支持  (12 个文件 | 7 处函数)" COLOR="#135d71" POSITION="right" STYLE="bubble" FOLDED="true">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="true" />
      <node ID="ID_11" TEXT="licenses/&#10;随安装包分发的软件许可证  (3 个文件 | 0 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_66" TEXT="GPL-3.0-only.txt&#10;GNU 通用公共许可证第 3 版文本  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_67" TEXT="LGPL-2.1-or-later.txt&#10;GNU 宽通用公共许可证第 2.1 版文本  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_68" TEXT="LGPL-3.0-only.txt&#10;GNU 宽通用公共许可证第 3 版文本  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_55" TEXT="build_macos.sh&#10;构建 macOS 应用镜像并执行成品检查  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_56" TEXT="build_msi.py&#10;把已构建的 Windows 文件封装成按用户安装的 x64 MSI  (5 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_57" TEXT="ident()  [L20]&#10;按文件相对路径计算稳定的 WiX 对象标识" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_58" TEXT="component()  [L24]&#10;为文件或目录创建安装组件和按用户登记的注册表项" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_59" TEXT="build()  [L34]&#10;核对冻结产物，定义升级规则和快捷方式并调用 WiX 生成 MSI" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_60" TEXT="populate()  [L68]&#10;递归遍历已核验的应用目录，为每个文件和子目录生成安装条目" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_61" TEXT="λ@72:50  [L72:50]&#10;按小写文件名排序，保持安装包目录遍历顺序一致" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
      </node>
      <node ID="ID_62" TEXT="bundle_policy.py&#10;定义客户端允许打包的模块及排除范围  (1 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_63" TEXT="excluded()  [L15]&#10;判断模块是否属于桌面安装包必须排除的模块或子模块" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_64" TEXT="check_bundle.py&#10;检查冻结后的应用是否遵守桌面打包约束  (1 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_65" TEXT="audit()  [L23]&#10;检查桌面成品的模块、资源、运行库与配置边界并执行安装自检" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_52" TEXT="ECNUchat.spec&#10;声明 PyInstaller 需要的客户端入口、资源和排除项  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_53" TEXT="NOTICE.txt&#10;说明桌面软件使用的第三方组件与许可  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_69" TEXT="requirements-build.txt&#10;列出构建原生安装包所需的工具和依赖  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_70" TEXT="test_msi.ps1&#10;提取并检查 Windows 安装包内的客户端成品  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_54" TEXT="VERSION&#10;指定桌面版发布版本号  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
    </node>
    <node ID="ID_12" TEXT="deploy/&#10;服务安装配置与设备授权工具  (4 个文件 | 1 处函数)" COLOR="#135d71" POSITION="right" STYLE="bubble" FOLDED="true">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="true" />
      <node ID="ID_47" TEXT="ecnuchat-allow-extra&#10;在服务端控制台为指定设备和新账号申请额外授权码  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_48" TEXT="ecnuchat-native.service&#10;以系统服务启动原生中继，指定运行环境和权限  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_49" TEXT="package_server.py&#10;按明确的文件清单生成独立服务端压缩包  (1 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_50" TEXT="package()  [L18]&#10;根据中继模块白名单生成服务端部署压缩包和摘要" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_51" TEXT="requirements.txt&#10;声明中继服务运行依赖  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
    </node>
    <node ID="ID_13" TEXT="data/&#10;本机数据目录的占位文件  (1 个文件 | 0 处函数)" COLOR="#135d71" POSITION="right" STYLE="bubble" FOLDED="true">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="true" />
      <node ID="ID_46" TEXT=".gitkeep&#10;为数据目录保留路径，不包含用户数据  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
    </node>
    <node ID="ID_14" TEXT="docs/&#10;项目架构、使用指南及参考资料  (35 个文件 | 0 处函数)" COLOR="#135d71" POSITION="right" STYLE="bubble" FOLDED="true">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="true" />
      <node ID="ID_15" TEXT="images/&#10;项目说明配图  (11 个文件 | 0 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_74" TEXT="architecture.png&#10;早期系统组成与通信示意图  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_75" TEXT="desktop-gui.png&#10;桌面聊天界面示例  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_76" TEXT="keys.png&#10;身份密钥与预密钥示意图  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_77" TEXT="ratchet.png&#10;双棘轮密钥推进示意图  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_78" TEXT="threat-model.png&#10;威胁模型及信任边界图  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_79" TEXT="ui-composer.png&#10;消息输入区示例  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_80" TEXT="ui-telegram-light.png&#10;浅色主题效果示例  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_81" TEXT="ui-terminal.png&#10;命令行双栏界面示例  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_82" TEXT="ui-three-clients.png&#10;多个客户端并行运行示例  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_83" TEXT="ui-wechat.png&#10;绿色主题界面示例  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_84" TEXT="x3dh.png&#10;X3DH 初始密钥协商示意图  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_16" TEXT="media/&#10;项目操作演示  (2 个文件 | 0 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_86" TEXT="ui-demo.gif&#10;以 GIF 演示界面操作  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_87" TEXT="ui-demo.mp4&#10;以视频演示界面操作  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_17" TEXT="native/&#10;原生桌面版相关资料  (5 个文件 | 0 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_88" TEXT="campus.md&#10;说明登录页校园背景素材的来源  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_89" TEXT="chat.png&#10;原生客户端对话界面  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_90" TEXT="compact.png&#10;窄窗口下的紧凑布局  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_91" TEXT="login.png&#10;原生版登录页面  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_92" TEXT="register.png&#10;原生版账号注册页面  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_18" TEXT="papers/&#10;协议与系统设计参考论文  (13 个文件 | 0 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_93" TEXT="2004-193-mcgrew-viega-gcm.pdf&#10;GCM 认证加密论文  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_94" TEXT="2010-264-krawczyk-hkdf.pdf&#10;HKDF 提取与扩展密钥的论文  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_95" TEXT="2011-368-bernstein-etal-ed25519.pdf&#10;Ed25519 数字签名论文  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_96" TEXT="2016-1013-cohn-gordon-etal-signal.pdf&#10;Signal 协议研究论文  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_97" TEXT="2016-221-cohn-gordon-etal-post-compromise.pdf&#10;密钥泄露后恢复能力的研究论文  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_98" TEXT="2016-564-bellare-tackmann-aes-gcm.pdf&#10;AES-GCM 相关研究论文  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_99" TEXT="2017-713-rosler-etal-group-chats.pdf&#10;群聊协议研究论文  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_100" TEXT="2018-1037-alwen-etal-double-ratchet.pdf&#10;双棘轮机制研究论文  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_101" TEXT="2022-355-bienstock-etal-double-ratchet.pdf&#10;双棘轮协议模型与分析论文  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_102" TEXT="2024-702-fiedler-guenther-pqxdh.pdf&#10;PQXDH 混合握手研究论文  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_103" TEXT="NOTICES.md&#10;说明收录论文的来源和使用限制  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_104" TEXT="README.md&#10;按主题介绍参考文献  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_105" TEXT="references.bib&#10;可导入文献工具的 BibTeX 书目  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_71" TEXT="architecture.md&#10;说明前后端职责、依赖方向及一次收发的数据流  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_72" TEXT="build-native.md&#10;原生安装包和独立服务端的构建手册  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_73" TEXT="desktop.md&#10;桌面版使用与实现说明  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_85" TEXT="local-optimizations.md&#10;记录本地性能改动、适用条件与验证范围  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
    </node>
    <node ID="ID_19" TEXT="v2/&#10;早期网页与跨端实验，独立于当前原生客户端  (46 个文件 | 605 处函数)" COLOR="#135d71" POSITION="right" STYLE="bubble" FOLDED="true">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="true" />
      <node ID="ID_20" TEXT="backup/&#10;早期备份与恢复实现  (2 个文件 | 14 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_2202" TEXT="backup.js&#10;在网页端导出和恢复用口令加密的备份  (14 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2203" TEXT="λ@51:2  [L51:2]&#10;初始化备份格式与口令派生模块，导出备份接口" COLOR="#684277" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2204" TEXT="subtle()  [L58]&#10;确认运行环境支持浏览器密码学接口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2205" TEXT="enc()  [L63]&#10;把字符串编码为 UTF-8 字节" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2206" TEXT="dec()  [L64]&#10;把 UTF-8 字节还原成字符串" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2207" TEXT="b64()  [L65]&#10;把二进制内容编码为 Base64 以便存放在备份中" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2208" TEXT="λ@67:31  [L67:31]&#10;将单字节追加到待编码的二进制字符串" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2209" TEXT="unb64()  [L70]&#10;将备份中的 Base64 文本还原为字节" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2210" TEXT="randomBytes()  [L76]&#10;为备份盐值和随机数生成安全随机字节" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2211" TEXT="checkPassphrase()  [L83]&#10;检查备份口令类型与长度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2212" TEXT="deriveKey()  [L88]&#10;用备份口令和盐经规定的派生过程得到加密密钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2213" TEXT="exportBundle()  [L94]&#10;将备份内容序列化并用口令派生密钥加密导出" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2214" TEXT="λ@105:21  [L105:21]&#10;把备份标识的每个字节写成两位十六进制" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2215" TEXT="importBundle()  [L115]&#10;检查备份格式，用口令验证密文再恢复内容" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2216" TEXT="verifyBundle()  [L144]&#10;通过尝试导入检查备份能否被当前口令正确打开" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_2201" TEXT="README.md&#10;说明加密备份实验的使用条件  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_21" TEXT="desktop/&#10;早期桌面浏览器外壳  (5 个文件 | 9 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_2218" TEXT="config.js&#10;设置实验窗口与网页内容的运行限制  (3 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2219" TEXT="normalize()  [L25]&#10;把传入的中继地址整理成可用的规范格式" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2220" TEXT="isLoopback()  [L31]&#10;判断给定主机是否指向本机回环地址" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2221" TEXT="resolveRelayUrl()  [L37]&#10;按配置来源选择并验证旧版桌面壳的中继地址" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2222" TEXT="main.js&#10;启动 Electron 实验窗口并管理应用生命周期  (5 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2223" TEXT="loadFileConfig()  [L34]&#10;从旧版桌面壳的配置文件中读取连接参数" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2224" TEXT="start()  [L40]&#10;初始化 Electron 进程和应用生命周期" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2225" TEXT="createWindow()  [L49]&#10;创建独立窗口，载入指定聊天页面并限制导航" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2226" TEXT="λ@57:43  [L57:43]&#10;窗口页面加载完毕后执行页面初始化脚本" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2227" TEXT="λ@64:31  [L64:31]&#10;所有窗口关闭时，在 macOS 以外的平台退出应用" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_2228" TEXT="package.json&#10;声明 Electron 实验项目的命令和依赖  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2229" TEXT="preload.js&#10;向实验页面提供受限的预加载接口  (1 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2230" TEXT="getRelayUrl()  [L12]&#10;向旧网页界面提供预加载阶段确定的中继地址" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2217" TEXT="README.md&#10;说明旧 Electron 实验客户端的启动方式  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_22" TEXT="docs/&#10;第二版设计说明  (5 个文件 | 0 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_2231" TEXT="backup-encrypted.md&#10;记录口令保护备份的设计  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2232" TEXT="large-groups-sender-keys.md&#10;说明大群发送者密钥实验  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2233" TEXT="push-wake-only.md&#10;说明只唤醒客户端的推送设计  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2234" TEXT="v1-interop-gap.md&#10;列出与旧协议的互操作差距  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2235" TEXT="voice-webrtc.md&#10;记录 WebRTC 通话方案  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_23" TEXT="groups/&#10;网页端群聊发送者密钥实验  (2 个文件 | 26 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_2236" TEXT="README.md&#10;说明群消息发送者密钥实验  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2237" TEXT="sender_keys.js&#10;实现网页实验中的发送者密钥分发和群消息处理  (26 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2238" TEXT="λ@51:2  [L51:2]&#10;初始化发送者密钥模块，选择环境可用的 NaCl 接口" COLOR="#684277" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2239" TEXT="subtle()  [L59]&#10;取得浏览器提供的密码运算接口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2240" TEXT="enc()  [L64]&#10;将群消息文本转成 UTF-8 字节" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2241" TEXT="dec()  [L65]&#10;从 UTF-8 数据还原群消息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2242" TEXT="concat()  [L66]&#10;把多个字节数组按顺序拼接" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2243" TEXT="u32be()  [L73]&#10;将无符号计数器编码为四字节大端序" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2244" TEXT="b64()  [L78]&#10;把发送者密钥相关的字节字段转成 Base64" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2245" TEXT="λ@80:31  [L80:31]&#10;逐字节拼接 Base64 编码前的原始字符串" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2246" TEXT="unb64()  [L83]&#10;解码 Base64 形式的群密钥数据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2247" TEXT="eq()  [L89]&#10;比较两组字节是否一致" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2248" TEXT="randomBytes()  [L94]&#10;生成初始化群发送链所需的随机字节" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2249" TEXT="hmac()  [L101]&#10;用 HMAC 派生发送链和消息所需的密钥材料" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2250" TEXT="aesEncrypt()  [L106]&#10;绑定认证数据并执行群消息认证加密" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2251" TEXT="aesDecrypt()  [L111]&#10;核验认证信息并解密群消息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2252" TEXT="createSenderKey()  [L120]&#10;为一个发送者建立新的链密钥和签名状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2253" TEXT="distributionFor()  [L126]&#10;整理可经已加密通道分发给其他成员的公开及链信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2254" TEXT="parseDistribution()  [L134]&#10;检查并还原收到的发送者密钥分发对象" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2255" TEXT="Group()  [L145]&#10;初始化旧版大群实验的成员表和各发送者状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2256" TEXT="Group.prototype.getOwnDistribution()  [L155]&#10;取得当前用户要分发的发送者密钥记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2257" TEXT="Group.prototype.applyDistribution()  [L161]&#10;接收并安装其他成员的发送链信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2258" TEXT="Group.prototype.addMember()  [L174]&#10;将成员加入本地群成员集合" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2259" TEXT="Group.prototype.hasMember()  [L178]&#10;按身份检查当前群是否包含某个成员" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2260" TEXT="Group.prototype.encrypt()  [L180]&#10;推进本方发送链并生成签名与加密后的群消息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2261" TEXT="Group.prototype.decrypt()  [L199]&#10;按发送方状态验证并解开一条群消息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2262" TEXT="Group.prototype.rotateForKick()  [L247]&#10;移除成员后为剩余成员生成新一轮密钥材料" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2263" TEXT="Group.prototype.applyRekey()  [L259]&#10;检查轮换消息，将本地状态切换到新的密钥轮次" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
      </node>
      <node ID="ID_24" TEXT="push/&#10;浏览器推送与唤醒  (3 个文件 | 13 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_2265" TEXT="push_sw.js&#10;在浏览器后台接收唤醒推送并处理通知点击  (6 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2266" TEXT="λ@18:2  [L18:2]&#10;加载唤醒推送依赖并注册后台事件" COLOR="#684277" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2267" TEXT="isWakeOnly()  [L26]&#10;检查推送载荷是否仅表示唤醒事件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2268" TEXT="genericNotification()  [L36]&#10;生成不携带聊天正文和发送方信息的通用系统通知" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2269" TEXT="λ@40:33  [L40:33]&#10;解析推送载荷并处理通知" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2270" TEXT="λ@47:46  [L47:46]&#10;用户点击通知时关闭通知并查找应用窗口" COLOR="#684277" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2271" TEXT="λ@51:95  [L51:95]&#10;有窗口时切到前台，否则打开应用页" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
          </node>
        </node>
        <node ID="ID_2264" TEXT="README.md&#10;说明推送唤醒实验的边界  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2272" TEXT="wake_push.js&#10;限定推送负载允许携带的字段  (7 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2273" TEXT="λ@37:2  [L37:2]&#10;定义受限的推送字段并导出唤醒消息工具" COLOR="#684277" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2274" TEXT="isWakeOnly()  [L49]&#10;判断收到的推送是否为约定的纯唤醒格式" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2275" TEXT="forbiddenKeysFound()  [L59]&#10;查找推送中不允许出现的敏感字段" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2276" TEXT="λ@61:40  [L61:40]&#10;挑出推送对象中不允许携带的字段名" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2277" TEXT="handlePush()  [L65]&#10;核对推送格式后决定是否显示通用通知" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2278" TEXT="notificationClickAction()  [L75]&#10;通知被点击时返回打开或聚焦应用的动作" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2279" TEXT="fetchAndDecrypt()  [L86]&#10;唤醒后通过调用方提供的收件接口取回信封并在本地解密" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
      </node>
      <node ID="ID_25" TEXT="pwa/&#10;网页客户端界面与浏览器端加密  (18 个文件 | 433 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_26" TEXT="vendor/&#10;网页客户端使用的第三方依赖  (8 个文件 | 231 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="true" />
          <node ID="ID_27" TEXT="mlkem/&#10;后量子算法依赖与许可证  (5 个文件 | 149 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_2494" TEXT="LICENSE-noble-curves&#10;曲线运算组件许可条款  (无函数定义)" COLOR="#304864">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2495" TEXT="LICENSE-noble-hashes&#10;摘要组件许可条款  (无函数定义)" COLOR="#304864">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2496" TEXT="LICENSE-noble-post-quantum&#10;后量子组件许可条款  (无函数定义)" COLOR="#304864">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2498" TEXT="mlkem-bundle.js&#10;网页实验随附的 ML-KEM 及其依赖的打包代码  (149 处函数)" COLOR="#304864" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2499" TEXT="λ@3:21  [L3:21]&#10;初始化网页端打包的 ML-KEM 库并导出接口" COLOR="#684277" FOLDED="true">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                <node ID="ID_2500" TEXT="__defNormalProp()  [L8]&#10;在目标对象定义可枚举的数据属性" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2501" TEXT="__export()  [L9]&#10;把各个导出项挂接到模块对象" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2502" TEXT="__copyProps()  [L13]&#10;拷贝模块属性并保留访问行为" COLOR="#184a47" FOLDED="true">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  <node ID="ID_2503" TEXT="get()  [L17]&#10;读取原始模块上对应名称的导出值" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                </node>
                <node ID="ID_2504" TEXT="__toCommonJS()  [L21]&#10;将模块导出包装为 CommonJS 可用接口" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2505" TEXT="__publicField()  [L22]&#10;定义构建产物中的公开字段" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2506" TEXT="ml_kem768()  [L27]&#10;向使用该依赖的代码提供 ML-KEM-768 实例" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2507" TEXT="λ@31:37  [L31:37]&#10;创建用于提取低 32 位的整数掩码" COLOR="#684277">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2508" TEXT="fromBig()  [L33]&#10;把大整数拆成对应的高低位表示" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2509" TEXT="split()  [L38]&#10;将大整数序列拆入高位和低位数组" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2510" TEXT="isBytes()  [L50]&#10;判断输入是否为字节数组" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2511" TEXT="atitle()  [L53]&#10;校验错误信息所用的字段名称" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2512" TEXT="anumber()  [L54]&#10;检查数字是否符合安全整数范围" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2513" TEXT="abool()  [L61]&#10;校验参数是否为布尔类型" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2514" TEXT="abytes()  [L66]&#10;检查字节数组类型和约定长度" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2515" TEXT="aobject()  [L79]&#10;校验输入是否为对象" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2516" TEXT="aopts()  [L83]&#10;检查选项对象的结构" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2517" TEXT="aexists()  [L91]&#10;检查哈希状态是否已销毁或已结束" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2518" TEXT="aoutput()  [L97]&#10;检查摘要输出缓冲的空间是否足够" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2519" TEXT="u32()  [L104]&#10;建立同一内存的无符号 32 位整数视图" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2520" TEXT="clean()  [L107]&#10;把指定临时数组中的值清零" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2521" TEXT="λ@112:31  [L112:31]&#10;通过字节视图判断运行环境的字节序" COLOR="#684277">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2522" TEXT="byteSwap()  [L113]&#10;调整一个整数的字节序" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2523" TEXT="byteSwap32()  [L116]&#10;批量转换数组中各个字的字节序" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2524" TEXT="λ@122:27  [L122:27]&#10;字节序一致时原样返回输入" COLOR="#684277">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2525" TEXT="checkOpts()  [L123]&#10;验证并合并默认参数与调用方的选项" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2526" TEXT="createHasher()  [L130]&#10;把哈希实例构造器封装成统一的摘要接口" COLOR="#184a47" FOLDED="true">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  <node ID="ID_2527" TEXT="hashC()  [L134]&#10;从输入字节计算一次性摘要并返回结果" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2528" TEXT="hashC.create()  [L139]&#10;为增量计算创建一个新的哈希上下文" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                </node>
                <node ID="ID_2529" TEXT="randomBytes()  [L143]&#10;调用系统随机源分配指定长度的随机字节" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2530" TEXT="oidNist()  [L152]&#10;生成 NIST 算法对应的对象标识数据" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2531" TEXT="rotlSH()  [L183]&#10;在小于一个字的旋转中取结果高位" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2532" TEXT="rotlSL()  [L184]&#10;在小于一个字的旋转中取结果低位" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2533" TEXT="rotlBH()  [L185]&#10;在跨字左旋中产生高位部分" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2534" TEXT="rotlBL()  [L186]&#10;在跨字左旋中产生低位部分" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2535" TEXT="rotlH()  [L187]&#10;计算左旋后的高位字" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2536" TEXT="rotlL()  [L188]&#10;计算左旋后的低位字" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2537" TEXT="keccakP()  [L190]&#10;在当前状态上执行 Keccak 置换" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2538" TEXT="class Keccak  [L243]&#10;网页依赖中 Keccak 摘要及可扩展输出的内部状态" COLOR="#963646" STYLE="bubble" FOLDED="true">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
                  <node ID="ID_2539" TEXT="constructor()  [L245]&#10;创建 Keccak 实例并检查输出长度等配置" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2540" TEXT="clone()  [L274]&#10;克隆当前哈希上下文" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2541" TEXT="keccak()  [L277]&#10;对内部状态执行置换并重置读写位置" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2542" TEXT="update()  [L284]&#10;将后续字节吸收到当前哈希状态中" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2543" TEXT="finish()  [L309]&#10;处理最后一个输入块并准备输出" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2544" TEXT="writeInto()  [L320]&#10;从已完成的状态中读出字节至指定缓冲区" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2545" TEXT="xofInto()  [L336]&#10;把可扩展输出写入调用方提供的内存" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2546" TEXT="xof()  [L341]&#10;按请求长度取得可扩展输出字节" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2547" TEXT="digestInto()  [L345]&#10;把固定长度摘要写入输出并结束本次哈希" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2548" TEXT="digest()  [L352]&#10;分配缓冲并返回本次固定长度摘要" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2549" TEXT="destroy()  [L357]&#10;清理哈希状态，使当前对象停止使用" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2550" TEXT="_cloneInto()  [L361]&#10;把状态与当前读写进度复制到另一个实例" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                </node>
                <node ID="ID_2551" TEXT="genKeccak()  [L378]&#10;创建具有指定参数的 Keccak 哈希接口" COLOR="#184a47" FOLDED="true">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  <node ID="ID_2552" TEXT="λ@378:76  [L378:76]&#10;按固定参数创建 Keccak 摘要实例" COLOR="#684277">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                </node>
                <node ID="ID_2553" TEXT="genShake()  [L391]&#10;生成允许指定输出长度的 SHAKE 接口" COLOR="#184a47" FOLDED="true">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  <node ID="ID_2554" TEXT="λ@391:75  [L391:75]&#10;检查调用参数并创建可变输出长度的 SHAKE 实例" COLOR="#684277">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                </node>
                <node ID="ID_2555" TEXT="aobject2()  [L399]&#10;检查算法参数表是否为对象" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2556" TEXT="validateObject()  [L404]&#10;按给定规则逐项核对必填和可选参数" COLOR="#184a47" FOLDED="true">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  <node ID="ID_2557" TEXT="checkField()  [L408]&#10;检查一个字段是否满足对应验证器" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2558" TEXT="iter()  [L420]&#10;遍历某组字段并分别执行检查" COLOR="#184a47" FOLDED="true">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                    <node ID="ID_2559" TEXT="λ@420:58  [L420:58]&#10;遍历字段规则并逐项校验对象" COLOR="#684277">
                      <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                    </node>
                  </node>
                </node>
                <node ID="ID_2560" TEXT="checkU32()  [L426]&#10;检查输入在无符号 32 位整数范围内" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2561" TEXT="isPowerOfTwo()  [L433]&#10;判断长度参数是否为二的幂" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2562" TEXT="reverseBits()  [L437]&#10;将指定数量的比特按相反次序排列" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2563" TEXT="log2()  [L448]&#10;返回二进制长度所需的阶数" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2564" TEXT="bitReversalInplace()  [L452]&#10;在原数组中按位逆序重排数据" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2565" TEXT="FFTCore()  [L469]&#10;依据长度与域运算参数建立变换函数" COLOR="#184a47" FOLDED="true">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  <node ID="ID_2566" TEXT="λ@483:12  [L483:12]&#10;检查数组长度并执行预先配置的变换" COLOR="#684277">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                </node>
                <node ID="ID_2567" TEXT="aarray2()  [L524]&#10;验证输入为规定长度的数组" COLOR="#184a47" FOLDED="true">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  <node ID="ID_2568" TEXT="λ@524:41  [L524:41]&#10;提供空的默认数组处理回调" COLOR="#684277">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                </node>
                <node ID="ID_2569" TEXT="equalBytes()  [L532]&#10;逐字节核对两段数据是否相同" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2570" TEXT="copyBytes()  [L542]&#10;为输入字节建立独立副本" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2571" TEXT="splitCoder()  [L545]&#10;组合多段定长编码器并计算整体边界" COLOR="#184a47" FOLDED="true">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  <node ID="ID_2572" TEXT="getLength()  [L546]&#10;取得组件或固定段的序列化长度" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2573" TEXT="λ@547:37  [L547:37]&#10;把各编码段的长度累加为总长度" COLOR="#684277">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2574" TEXT="encode()  [L550]&#10;将各段编码结果顺序写入一个字节数组" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2575" TEXT="decode()  [L564]&#10;按组件长度切分输入并还原各段" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                </node>
                <node ID="ID_2576" TEXT="vecCoder()  [L577]&#10;为固定数量的同类型元素建立向量编码器" COLOR="#184a47" FOLDED="true">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  <node ID="ID_2577" TEXT="encode()  [L582]&#10;按元素顺序编码整个向量" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2578" TEXT="decode()  [L595]&#10;将向量字节逐项解码到数组" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                </node>
                <node ID="ID_2579" TEXT="cleanBytes()  [L604]&#10;清除临时字节数组中的内容" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2580" TEXT="getMask()  [L613]&#10;生成保留指定低位宽度的掩码" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2581" TEXT="genCrystals()  [L621]&#10;构造依赖库使用的多项式运算与编码组件" COLOR="#184a47" FOLDED="true">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  <node ID="ID_2582" TEXT="mod()  [L623]&#10;将一个数规范到非负的模表示" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2583" TEXT="smod()  [L627]&#10;将剩余类整理成居中的有符号表示" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2584" TEXT="getZettas()  [L631]&#10;生成变换所用的常量表" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2585" TEXT="inv()  [L641]&#10;占位接口，调用时明确报告未实现" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2586" TEXT="add()  [L645]&#10;完成已规范化系数的模加法" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2587" TEXT="sub()  [L649]&#10;完成已规范化系数的模减法" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2588" TEXT="mul()  [L653]&#10;计算系数乘积并作模约简" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2589" TEXT="add()  [L656]&#10;对一般系数执行加法和规范化" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2590" TEXT="sub()  [L657]&#10;对一般系数执行减法和规范化" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2591" TEXT="mul()  [L658]&#10;计算一般系数的模乘积" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2592" TEXT="encode()  [L671]&#10;按库内部约定把多项式转换到变换域" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2593" TEXT="decode()  [L674]&#10;执行逆变换并恢复系数表示" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2594" TEXT="bitsCoder()  [L681]&#10;按位宽和系数变换创建多项式位编码器" COLOR="#184a47" FOLDED="true">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                    <node ID="ID_2595" TEXT="encode()  [L692]&#10;将规定宽度的多项式系数打包成字节" COLOR="#184a47">
                      <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                    </node>
                    <node ID="ID_2596" TEXT="decode()  [L703]&#10;从打包字节恢复给定数量的多项式系数" COLOR="#184a47">
                      <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                    </node>
                  </node>
                  <node ID="ID_2597" TEXT="encode()  [L720]&#10;调用当前模块的正向 NTT 接口" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2598" TEXT="decode()  [L721]&#10;调用当前模块的逆向 NTT 接口" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                </node>
                <node ID="ID_2599" TEXT="createXofShake()  [L726]&#10;创建按种子与位置提供可扩展输出的 SHAKE 工具" COLOR="#184a47" FOLDED="true">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  <node ID="ID_2600" TEXT="λ@726:35  [L726:35]&#10;用种子和块长建立可按坐标读取的 SHAKE 输出流" COLOR="#684277" FOLDED="true">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                    <node ID="ID_2601" TEXT="stats()  [L737]&#10;返回当前取样器累计调用及扩展输出次数" COLOR="#184a47">
                      <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                    </node>
                    <node ID="ID_2602" TEXT="get()  [L738]&#10;按坐标初始化一条可重复读取的输出流" COLOR="#184a47" FOLDED="true">
                      <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                      <node ID="ID_2603" TEXT="λ@744:16  [L744:16]&#10;记录读取次数并将下一段可扩展输出写入缓冲区" COLOR="#684277">
                        <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                      </node>
                    </node>
                    <node ID="ID_2604" TEXT="clean()  [L749]&#10;释放哈希实例并清理工作缓冲与种子副本" COLOR="#184a47">
                      <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                    </node>
                  </node>
                </node>
                <node ID="ID_2605" TEXT="newPoly()  [L767]&#10;为多项式分配无符号系数数组" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2606" TEXT="λ@771:33  [L771:33]&#10;建立并冻结不同 ML-KEM 参数集的常量表" COLOR="#684277">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2607" TEXT="compress()  [L776]&#10;按压缩位宽选择系数的编码和还原规则" COLOR="#184a47" FOLDED="true">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  <node ID="ID_2608" TEXT="encode()  [L778]&#10;在无需降低精度时保留输入系数" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2609" TEXT="decode()  [L778]&#10;将非压缩编码值还原到允许范围" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2610" TEXT="encode()  [L782]&#10;将原系数量化到给定的较小位宽" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2611" TEXT="decode()  [L784]&#10;将压缩值映射回相应的系数尺度" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                </node>
                <node ID="ID_2612" TEXT="byteCoder()  [L787]&#10;按字节表示方式组合系数编码与位打包" COLOR="#184a47" FOLDED="true">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  <node ID="ID_2613" TEXT="encode()  [L787]&#10;对完整位宽的系数保留原值" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2614" TEXT="decode()  [L787]&#10;还原完整位宽的规范化系数" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2615" TEXT="encode()  [L787]&#10;将系数映射成用于字节打包的压缩值" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2616" TEXT="decode()  [L787]&#10;解开打包系数对应的量化尺度" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                </node>
                <node ID="ID_2617" TEXT="polyCoder()  [L788]&#10;为固定长度多项式向量建立编码组件" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2618" TEXT="polyAdd()  [L789]&#10;计算多项式对应系数的模加法" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2619" TEXT="polySub()  [L797]&#10;计算多项式对应系数的模减法" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2620" TEXT="BaseCaseMultiply()  [L805]&#10;实现依赖库中变换域的基础乘积步骤" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2621" TEXT="MultiplyNTTs()  [L810]&#10;对变换域的多项式分组计算乘积" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2622" TEXT="SampleNTT()  [L823]&#10;按库的规定从字节流生成变换域多项式" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2623" TEXT="sampleCBDBytes()  [L841]&#10;将采样用的字节映射成多项式系数" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2624" TEXT="sampleCBD()  [L867]&#10;根据种子和编号取得一次噪声采样结果" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2625" TEXT="genKPKE()  [L871]&#10;生成内部公钥加密组件及其密钥与报文编码器" COLOR="#184a47" FOLDED="true">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  <node ID="ID_2626" TEXT="encryptCore()  [L881]&#10;执行内部加密的共用部分并编码密文" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2627" TEXT="keygen()  [L913]&#10;为内部公钥加密组件生成公钥和私钥" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2628" TEXT="encrypt()  [L941]&#10;按传入的公钥、消息及随机材料生成密文" COLOR="#184a47" FOLDED="true">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                    <node ID="ID_2629" TEXT="λ@944:39  [L944:39]&#10;从给定行列对应的输出流取得矩阵元素" COLOR="#684277">
                      <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                    </node>
                  </node>
                  <node ID="ID_2630" TEXT="prepare()  [L951]&#10;为同一把密钥准备可以重复使用的运算上下文" COLOR="#184a47" FOLDED="true">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                    <node ID="ID_2631" TEXT="encrypt()  [L960]&#10;利用已准备好的公钥数据完成加密" COLOR="#184a47" FOLDED="true">
                      <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                      <node ID="ID_2632" TEXT="λ@960:56  [L960:56]&#10;复制预处理公钥的各个多项式" COLOR="#684277">
                        <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                      </node>
                      <node ID="ID_2633" TEXT="λ@960:75  [L960:75]&#10;按行列读取预计算的矩阵条目并复制" COLOR="#684277">
                        <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                      </node>
                    </node>
                    <node ID="ID_2634" TEXT="clean()  [L961]&#10;释放预处理过程中暂存的数据" COLOR="#184a47">
                      <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                    </node>
                  </node>
                  <node ID="ID_2635" TEXT="decrypt()  [L964]&#10;使用内部解密密钥还原消息数据" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                </node>
                <node ID="ID_2636" TEXT="createKyber()  [L977]&#10;把内部公钥加密、哈希和参数表组合为密钥封装接口" COLOR="#184a47" FOLDED="true">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  <node ID="ID_2637" TEXT="validateModulus()  [L985]&#10;检查公钥编码中的系数是否符合规范" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2638" TEXT="keygen()  [L1003]&#10;生成一对封装和解封密钥" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2639" TEXT="getPublicKey()  [L1028]&#10;从已有的解封密钥数据取出配套公钥" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2640" TEXT="encapsulate()  [L1032]&#10;用封装公钥返回密文及共享秘密" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2641" TEXT="decapsulate()  [L1053]&#10;从密文和解封密钥取得共享秘密" COLOR="#184a47">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                  </node>
                  <node ID="ID_2642" TEXT="prepare()  [L1076]&#10;准备可重复调用的封装或解封上下文" COLOR="#184a47" FOLDED="true">
                    <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                    <node ID="ID_2643" TEXT="encapsulate()  [L1084]&#10;利用预处理的公钥上下文完成封装" COLOR="#184a47">
                      <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                    </node>
                    <node ID="ID_2644" TEXT="decapsulate()  [L1103]&#10;利用预处理的私钥上下文完成解封" COLOR="#184a47">
                      <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                    </node>
                  </node>
                </node>
                <node ID="ID_2645" TEXT="shakePRF()  [L1123]&#10;从输入材料生成采样所需的 SHAKE 伪随机字节" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2646" TEXT="λ@1126:31  [L1126:31]&#10;组装库使用的摘要、派生与可扩展输出接口" COLOR="#684277">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2647" TEXT="mk()  [L1133]&#10;为给定参数集构造最终的 ML-KEM 实例" COLOR="#184a47">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2648" TEXT="λ@1137:36  [L1137:36]&#10;按 768 参数集构造 ML-KEM 实例" COLOR="#684277">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
              </node>
            </node>
            <node ID="ID_2497" TEXT="README.md&#10;说明打包的 ML-KEM 第三方库  (无函数定义)" COLOR="#304864">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2492" TEXT="LICENSE-tweetnacl&#10;TweetNaCl 的许可条款  (无函数定义)" COLOR="#304864">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2649" TEXT="nacl-fast.min.js&#10;网页实验随附的压缩版 TweetNaCl 加密与签名实现  (82 处函数)" COLOR="#304864" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2650" TEXT="λ@1:2  [L1:2]&#10;为当前环境初始化并导出 TweetNaCl 接口" COLOR="#684277" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2651" TEXT="v()  [L1:33]&#10;初始化或复制当前有限域元素的存储数组" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2652" TEXT="h()  [L1:124]&#10;在运行环境尚未接入随机源时停止并报告错误" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2653" TEXT="f()  [L1:745]&#10;把分成两个字的整数写入指定字节位置" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2654" TEXT="w()  [L1:889]&#10;按指定偏移和长度逐字节比较输入" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2655" TEXT="b()  [L1:974]&#10;比较两段长度为 16 字节的值" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2656" TEXT="g()  [L1:1015]&#10;比较两段长度为 32 字节的值" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2657" TEXT="A()  [L1:1056]&#10;调用库内 Salsa20 核心生成块数据" COLOR="#184a47" FOLDED="true">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                <node ID="ID_2658" TEXT="λ@1:1077  [L1:1077]&#10;执行库内部 Salsa20 的核心变换" COLOR="#684277">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
              </node>
              <node ID="ID_2659" TEXT="_()  [L1:4033]&#10;调用库内 HSalsa20 核心计算子密钥" COLOR="#184a47" FOLDED="true">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                <node ID="ID_2660" TEXT="λ@1:4054  [L1:4054]&#10;执行库内部 HSalsa20 的核心变换" COLOR="#684277">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
              </node>
              <node ID="ID_2661" TEXT="d()  [L1:6371]&#10;用 Salsa20 密钥流处理指定区间的输入" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2662" TEXT="E()  [L1:6693]&#10;生成指定长度的 Salsa20 密钥流" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2663" TEXT="x()  [L1:6991]&#10;以扩展随机数初始化 XSalsa20 密钥流" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2664" TEXT="M()  [L1:7122]&#10;用扩展随机数和密钥流对一段数据做变换" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2665" TEXT="m()  [L1:7267]&#10;初始化 Poly1305 认证器中的累积状态与缓冲" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2666" TEXT="B()  [L1:8198]&#10;计算输入数据的 Poly1305 消息认证值" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2667" TEXT="S()  [L1:8276]&#10;核验给定消息认证标签与数据是否一致" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2668" TEXT="k()  [L1:8358]&#10;执行底层 secretbox 对称认证加密" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2669" TEXT="K()  [L1:8473]&#10;核验并打开一条底层 secretbox 密文" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2670" TEXT="Y()  [L1:8639]&#10;复制一个域元素中的各个数值分量" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2671" TEXT="L()  [L1:8690]&#10;整理域元素运算后的进位" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2672" TEXT="T()  [L1:8804]&#10;按选择标记交换两组域元素分量" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2673" TEXT="z()  [L1:8886]&#10;把域元素编码成固定长度字节串" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2674" TEXT="R()  [L1:9181]&#10;核对两个域元素规范化后的表示" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2675" TEXT="P()  [L1:9275]&#10;取得域元素编码所用的奇偶标志" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2676" TEXT="N()  [L1:9335]&#10;从字节数据读取域元素" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2677" TEXT="O()  [L1:9413]&#10;对两组域元素分量做加法" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2678" TEXT="C()  [L1:9467]&#10;对两组域元素分量做减法" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2679" TEXT="F()  [L1:9521]&#10;计算两个域元素的乘积" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2680" TEXT="I()  [L1:13449]&#10;计算域元素的平方" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2681" TEXT="Z()  [L1:13474]&#10;计算当前域元素的乘法逆元" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2682" TEXT="G()  [L1:13605]&#10;完成曲线点解码使用的固定指数运算" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2683" TEXT="q()  [L1:13729]&#10;按 Curve25519 接口计算标量乘法结果" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2684" TEXT="D()  [L1:14321]&#10;用曲线基点生成对应公钥" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2685" TEXT="V()  [L1:14353]&#10;为底层公钥加密接口产生新的密钥对" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2686" TEXT="X()  [L1:14391]&#10;预先计算通信双方的共享密钥材料" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2687" TEXT="m.prototype.blocks()  [L1:14480]&#10;按完整分组更新 Poly1305 认证状态" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2688" TEXT="m.prototype.finish()  [L1:16701]&#10;处理末尾数据并写出认证标签" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2689" TEXT="m.prototype.update()  [L1:18183]&#10;向认证器加入新输入并保留不足一块的字节" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2690" TEXT="Q()  [L1:20273]&#10;按分组更新 SHA-512 摘要状态" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2691" TEXT="W()  [L1:23584]&#10;计算指定输入的完整 SHA-512 摘要" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2692" TEXT="$()  [L1:24098]&#10;对签名算法中的曲线点执行加法" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2693" TEXT="rr()  [L1:24382]&#10;依标记交换两个曲线点的坐标" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2694" TEXT="tr()  [L1:24438]&#10;将签名曲线上的点编码为字节串" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2695" TEXT="nr()  [L1:24533]&#10;执行签名曲线的标量乘法" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2696" TEXT="er()  [L1:24671]&#10;按签名算法的基点完成标量乘法" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2697" TEXT="or()  [L1:24764]&#10;生成签名密钥对或从种子建立密钥数据" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2698" TEXT="hr()  [L1:25055]&#10;按签名标量的模数规范化中间值" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2699" TEXT="ar()  [L1:25361]&#10;将输入字节按签名标量范围进行约简" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2700" TEXT="fr()  [L1:25464]&#10;产生包含签名与消息的底层输出" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2701" TEXT="sr()  [L1:25939]&#10;核验签名并在通过时恢复对应消息" COLOR="#184a47" FOLDED="true">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                <node ID="ID_2702" TEXT="λ@1:26068  [L1:26068]&#10;在签名验证过程中解码公钥点" COLOR="#684277">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
              </node>
              <node ID="ID_2703" TEXT="ur()  [L1:26634]&#10;检查对称密钥和 nonce 的字节长度" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2704" TEXT="cr()  [L1:26751]&#10;核对公开接口收到的输入是否为字节数组" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2705" TEXT="yr()  [L1:26895]&#10;清空指定的临时字节数据" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2706" TEXT="crypto_box()  [L1:27296]&#10;提供底层公钥认证加密入口" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2707" TEXT="crypto_box_open()  [L1:27389]&#10;提供底层公钥认证解密入口" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2708" TEXT="i.randomBytes()  [L1:28165]&#10;从已配置的随机源申请给定长度的字节" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2709" TEXT="i.secretbox()  [L1:28230]&#10;对给定消息执行带认证的对称加密" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2710" TEXT="i.secretbox.open()  [L1:28421]&#10;验证并解密 secretbox 密文" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2711" TEXT="i.scalarMult()  [L1:28712]&#10;使用给定私钥和对端公钥计算共享结果" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2712" TEXT="i.scalarMult.base()  [L1:28890]&#10;由本机私钥导出协商公钥" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2713" TEXT="i.box()  [L1:29067]&#10;使用收件方公钥和发送方私钥加密消息" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2714" TEXT="i.box.before()  [L1:29149]&#10;预计算双方公钥加密共用的密钥" COLOR="#184a47" FOLDED="true">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                <node ID="ID_2715" TEXT="λ@1:29171  [L1:29171]&#10;检查传给共享密钥接口的公钥和私钥长度" COLOR="#684277">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
              </node>
              <node ID="ID_2716" TEXT="i.box.open()  [L1:29382]&#10;核验并解开公钥认证加密的消息" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2717" TEXT="i.box.keyPair()  [L1:29504]&#10;新建公钥加密所需的随机密钥对" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2718" TEXT="i.box.keyPair.fromSecretKey()  [L1:29630]&#10;从既有私钥恢复对应的加密公钥" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2719" TEXT="i.sign()  [L1:29937]&#10;返回带 Ed25519 签名的消息" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2720" TEXT="i.sign.open()  [L1:30090]&#10;验证已签名消息并返回原始正文" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2721" TEXT="i.sign.detached()  [L1:30322]&#10;仅返回与输入消息对应的分离签名" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2722" TEXT="i.sign.detached.verify()  [L1:30441]&#10;用消息和公钥验证独立的签名字节" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2723" TEXT="i.sign.keyPair()  [L1:30752]&#10;创建随机生成的签名密钥对" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2724" TEXT="i.sign.keyPair.fromSecretKey()  [L1:30880]&#10;从完整签名私钥中取出公钥和私钥对" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2725" TEXT="i.sign.keyPair.fromSeed()  [L1:31088]&#10;从给定种子确定性地建立签名密钥对" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2726" TEXT="i.hash()  [L1:31380]&#10;向调用者返回 SHA-512 摘要" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2727" TEXT="i.verify()  [L1:31479]&#10;比较两段非空字节数组是否相同" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2728" TEXT="i.setPRNG()  [L1:31594]&#10;登记浏览器或 Node 运行时提供的随机字节生成函数" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2729" TEXT="λ@1:31611  [L1:31611]&#10;根据浏览器或 Node 环境选择随机数来源" COLOR="#684277" FOLDED="true">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                <node ID="ID_2730" TEXT="λ@1:31720  [L1:31720]&#10;分批调用浏览器的随机数接口填充输出" COLOR="#684277">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
                <node ID="ID_2731" TEXT="λ@1:31951  [L1:31951]&#10;从 Node 随机数接口取值并清理临时副本" COLOR="#684277">
                  <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
                </node>
              </node>
            </node>
          </node>
          <node ID="ID_2493" TEXT="README.md&#10;说明网页端随附依赖的来源  (无函数定义)" COLOR="#304864">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2281" TEXT="app.js&#10;连接网页表单、身份管理、好友和中继消息  (64 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2282" TEXT="channel.onmessage()  [L61]&#10;接收其他演示标签页发来的模拟消息" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2283" TEXT="load()  [L69]&#10;从当前浏览器配置的本地存储恢复状态" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2284" TEXT="save()  [L81]&#10;把当前网页身份、好友及会话数据保存在相应命名空间" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2285" TEXT="$()  [L82]&#10;按元素标识查找界面控件" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2286" TEXT="setStatus()  [L83]&#10;向状态栏显示当前操作进度或错误" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2287" TEXT="esc()  [L84]&#10;对展示文本做 HTML 转义" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2288" TEXT="λ@84:73  [L84:73]&#10;将 HTML 特殊字符替换成相应的实体" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2289" TEXT="b64()  [L85]&#10;把浏览器处理的字节序列编码成 Base64" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2290" TEXT="λ@85:49  [L85:49]&#10;拼接用于 Base64 编码的原始字节字符" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2291" TEXT="unb64()  [L86]&#10;解码界面和本地存储中的 Base64 内容" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2292" TEXT="envId()  [L87]&#10;为发送或演示信封生成可区分的标识" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2293" TEXT="randomDeviceId()  [L88]&#10;为新浏览器身份分配随机设备编号" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2294" TEXT="λ@88:117  [L88:117]&#10;把随机字节写成两位十六进制设备编号片段" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2295" TEXT="meAddress()  [L89]&#10;组合当前用户名和设备名得到收件地址" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2296" TEXT="myIdentity()  [L90]&#10;读取并解析本机的经典身份材料" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2297" TEXT="pqModule()  [L95]&#10;定位网页加载的后量子协议模块" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2298" TEXT="myPq()  [L96]&#10;恢复当前浏览器身份的后量子密钥状态" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2299" TEXT="myPqSeed()  [L101]&#10;取出本机后量子私钥种子供解封使用" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2300" TEXT="ensurePq()  [L107]&#10;按运行环境和现有身份准备后量子材料" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2301" TEXT="sessionKey()  [L117]&#10;按好友账号和具体设备构造会话存储键" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2302" TEXT="loadSession()  [L118]&#10;从本机记录还原与指定对端设备的会话" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2303" TEXT="storeSession()  [L130]&#10;将最新会话按设备写回本地记录" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2304" TEXT="encryptFor()  [L139]&#10;选择已有会话或为目标设备建链，生成要发送的密文" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2305" TEXT="decryptFor()  [L143]&#10;按来源设备和协商模式解密信封并更新接收会话" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2306" TEXT="demoKey()  [L149]&#10;为历史标签页演示构造模拟所需的密钥数据" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2307" TEXT="demoEncrypt()  [L154]&#10;把演示消息封装为带演示标志的数据" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2308" TEXT="demoDecrypt()  [L160]&#10;还原同一演示模式下生成的消息内容" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2309" TEXT="receiveDemoEnvelope()  [L165]&#10;接收本地演示信封并追加到演示历史" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2310" TEXT="renderProfile()  [L176]&#10;刷新当前账号资料、指纹及连接控件" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2311" TEXT="renderFriends()  [L190]&#10;重建好友和已知设备列表及相应操作入口" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2312" TEXT="λ@194:25  [L194:25]&#10;为每位好友建立列表项" COLOR="#684277" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2313" TEXT="rm.onclick()  [L201]&#10;移除当前选中的本地好友或设备条目并刷新界面" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
          </node>
          <node ID="ID_2314" TEXT="currentFriend()  [L208]&#10;取出聊天下拉框当前选择的好友" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2315" TEXT="λ@208:86  [L208:86]&#10;在好友数组中找到当前选中的用户" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2316" TEXT="renderChat()  [L209]&#10;绘制所选好友的聊天历史与可用操作" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2317" TEXT="λ@214:17  [L214:17]&#10;生成转义后的用户名和设备名组合" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2318" TEXT="λ@215:36  [L215:36]&#10;只保留当前好友的会话消息" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2319" TEXT="λ@217:16  [L217:16]&#10;为当前会话的每条消息创建显示节点" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2320" TEXT="renderAll()  [L225]&#10;同步刷新身份、好友和聊天区" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2321" TEXT="relayBase()  [L228]&#10;读取并规范化当前中继服务根地址" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2322" TEXT="relayJson()  [L229]&#10;向中继发出 JSON 请求并整理成功或错误结果" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2323" TEXT="registerDeviceWithRelay()  [L236]&#10;把本机设备与公开预密钥登记到中继" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2324" TEXT="listDevices()  [L277]&#10;向中继查询指定账号的现有设备" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2325" TEXT="refreshFriendDevices()  [L281]&#10;刷新好友设备目录并处理新增或变更的指纹" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2326" TEXT="λ@285:29  [L285:29]&#10;从设备记录中提取设备编号" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2327" TEXT="peerBundleFor()  [L290]&#10;为指定对端设备取得公开身份和建链所需的预密钥" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2328" TEXT="λ@332:24  [L332:24]&#10;根据目标设备编号找到对应的密钥包条目" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2329" TEXT="sendViaRelay()  [L350]&#10;为允许收信的目标设备逐一准备并投递消息" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2330" TEXT="fetchInbox()  [L393]&#10;从中继拉取本机收件箱，解密并更新历史" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2331" TEXT="λ@479:47  [L479:47]&#10;读取注册表单并创建本地身份" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2332" TEXT="λ@504:38  [L504:38]&#10;切换演示和中继模式，保存并更新状态" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2333" TEXT="λ@505:43  [L505:43]&#10;保存去掉首尾空格的中继地址" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2334" TEXT="λ@507:49  [L507:49]&#10;解析提交的邀请并处理好友添加" COLOR="#684277" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2335" TEXT="λ@512:37  [L512:37]&#10;清理多行邀请中每一行两端的空格" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2336" TEXT="λ@516:26  [L516:26]&#10;按用户名检查是否已添加这个好友" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2337" TEXT="λ@524:43  [L524:43]&#10;读取输入内容并向选中的好友发送消息" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2338" TEXT="λ@550:47  [L550:47]&#10;为演示会话生成模拟回复" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2339" TEXT="λ@562:46  [L562:46]&#10;打开使用独立身份的对端标签页" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2340" TEXT="λ@565:44  [L565:44]&#10;准备当前身份的邀请内容并尝试复制" COLOR="#684277" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2341" TEXT="λ@568:71  [L568:71]&#10;复制成功时在界面上显示提示" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2342" TEXT="λ@568:117  [L568:117]&#10;剪贴板操作失败时打开手动复制窗口" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2343" TEXT="λ@571:43  [L571:43]&#10;确认后移除本地演示状态" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2344" TEXT="λ@576:13  [L576:13]&#10;在中继模式且已注册时定期收取信箱" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2345" TEXT="λ@579:87  [L579:87]&#10;忽略浏览器后台服务注册失败" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2346" TEXT="crypto-pq.js&#10;在网页实验中执行混合握手并保存混合会话  (60 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2347" TEXT="λ@88:2  [L88:2]&#10;加载传统密码模块并初始化网页混合协议接口" COLOR="#684277" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2348" TEXT="enc()  [L112]&#10;把协议文本标签编码为字节" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2349" TEXT="concat()  [L113]&#10;依次连接握手或派生所需的各段二进制材料" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2350" TEXT="eq()  [L120]&#10;比较二进制标识和公钥字段是否一致" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2351" TEXT="sha256()  [L125]&#10;为协议绑定材料计算 SHA-256 摘要" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2352" TEXT="b64()  [L130]&#10;将二进制密钥或密文编码成 Base64" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2353" TEXT="unb64()  [L131]&#10;将协议中的 Base64 字段恢复为字节" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2354" TEXT="kem()  [L143]&#10;取得网页端装载的 ML-KEM 接口" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2355" TEXT="needLen()  [L144]&#10;验证密钥与密文字段是否具有所需的字节长度" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2356" TEXT="pqKeygen()  [L150]&#10;生成用于网页混合握手的后量子密钥对" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2357" TEXT="pqPublicKeyFromSeed()  [L158]&#10;利用本地种子恢复对应的后量子公钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2358" TEXT="pqEncapsulate()  [L161]&#10;为接收者封装并取得密文和共享秘密" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2359" TEXT="pqDecapsulateDk()  [L168]&#10;利用已还原的解封密钥处理封装密文" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2360" TEXT="pqDecapsulateSeed()  [L175]&#10;用私钥种子恢复密钥并执行解封" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2361" TEXT="signPq()  [L181]&#10;使用身份密钥签署长期后量子公钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2362" TEXT="verifyPq()  [L184]&#10;验证长期后量子公钥与发送者的身份绑定" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2363" TEXT="signPqOpk()  [L187]&#10;签署一次性后量子预密钥分发材料" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2364" TEXT="verifyPqOpk()  [L190]&#10;核验一次性后量子预密钥的签名和标识" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2365" TEXT="generatePqForIdentity()  [L197]&#10;为现有网页身份增加后量子密钥与可用预密钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2366" TEXT="pqBundleFrom()  [L208]&#10;将本机后量子公开材料整理为可上传的公钥包" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2367" TEXT="λ@212:38  [L212:38]&#10;输出经过 Base64 编码的后量子一次性公钥和签名" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2368" TEXT="parsePqBundle()  [L218]&#10;解析对端提交的后量子公开材料并验证" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2369" TEXT="λ@236:21  [L236:21]&#10;解析并校验密钥包中的后量子一次性预密钥" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2370" TEXT="serializePq()  [L244]&#10;把本机后量子状态编码成可保存的数据" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2371" TEXT="λ@247:43  [L247:43]&#10;分别编码一次性密钥的种子" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2372" TEXT="λ@248:42  [L248:42]&#10;分别编码一次性预密钥的公钥" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2373" TEXT="λ@249:42  [L249:42]&#10;分别编码一次性预密钥的签名" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2374" TEXT="parsePq()  [L252]&#10;还原已保存的后量子身份状态" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2375" TEXT="λ@255:35  [L255:35]&#10;按相同下标恢复种子、公钥和签名" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2376" TEXT="findPqOpk()  [L261]&#10;按标识查找指定的一次性后量子密钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2377" TEXT="dropPqOpk()  [L268]&#10;移除已经成功使用的一次性后量子密钥" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2378" TEXT="λ@270:42  [L270:42]&#10;过滤掉已经使用的后量子一次性预密钥" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2379" TEXT="refillPqOpks()  [L272]&#10;补充剩余不足的后量子预密钥并生成签名" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2380" TEXT="decideMode()  [L282]&#10;结合两端公开能力决定使用经典还是混合会话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2381" TEXT="isHybridInitial()  [L287]&#10;识别首包中是否含有混合握手材料" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2382" TEXT="assertReceiverMode()  [L290]&#10;检查来件协商模式是否与本机身份能力匹配" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2383" TEXT="dhMaterialInitiator()  [L298]&#10;按发起端角色整理混合握手中的 DH 共享数据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2384" TEXT="dhMaterialResponder()  [L307]&#10;按接收端角色还原发起方对应的 DH 数据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2385" TEXT="pqxdhSk()  [L316]&#10;把协商结果与后量子材料组合派生混合握手秘密" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2386" TEXT="pqxdhInitiatorSecret()  [L324]&#10;在网页发送端计算混合握手结果和首包封装字段" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2387" TEXT="pqxdhResponderSecret()  [L349]&#10;在网页接收端解封并重建混合握手的共享秘密" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2388" TEXT="kdfRkPq()  [L376]&#10;将后量子共享秘密和 DH 结果共同混入根密钥更新" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2389" TEXT="cloneHybridState()  [L380]&#10;复制混合会话对象，隔离当前待认证的状态更改" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2390" TEXT="copyBytes()  [L381]&#10;为会话副本单独复制可变字节数组" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2391" TEXT="λ@387:61  [L387:61]&#10;为候选会话复制缓存的跳号消息密钥" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2392" TEXT="commitHybridState()  [L391]&#10;把通过验证的混合会话副本写回现用会话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2393" TEXT="skippedKey()  [L395]&#10;把公钥和序号编码成乱序密钥的索引" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2394" TEXT="createHybridInitiatorSession()  [L397]&#10;发起混合会话，建立发送链并生成初始握手信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2395" TEXT="createHybridReceiverSession()  [L416]&#10;校验混合首包并初始化收端会话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2396" TEXT="hybridSessionEncrypt()  [L431]&#10;为同向或新发送链生成消息密钥并封装混合消息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2397" TEXT="hybridDecryptOn()  [L464]&#10;在候选混合状态上处理乱序、换链与认证解密" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2398" TEXT="openWith()  [L478]&#10;用选定的消息密钥认证解密当前消息" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2399" TEXT="hybridSkipKeys()  [L529]&#10;为混合会话跳过的序号预先派生并缓存密钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2400" TEXT="hybridSessionDecrypt()  [L543]&#10;在副本上解密成功后才提交混合接收状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2401" TEXT="hybridSessionToJSON()  [L556]&#10;将混合会话与乱序缓存转换成 JSON 可保存内容" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2402" TEXT="b()  [L557]&#10;将可选的会话字节字段编码为 Base64" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2403" TEXT="λ@565:53  [L565:53]&#10;将跳号消息密钥缓存编码为可保存的条目" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2404" TEXT="hybridSessionFromJSON()  [L571]&#10;从 JSON 还原混合会话并恢复字节字段" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2405" TEXT="u()  [L573]&#10;把可选 Base64 字段还原为字节" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2406" TEXT="λ@581:50  [L581:50]&#10;从保存的条目恢复混合会话的跳号密钥" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
          </node>
        </node>
        <node ID="ID_2407" TEXT="crypto.js&#10;在网页实验中执行传统握手与双棘轮收发  (68 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2408" TEXT="λ@72:2  [L72:2]&#10;加载 NaCl 和浏览器密码接口并导出会话工具" COLOR="#684277" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2409" TEXT="needSubtle()  [L82]&#10;检查 WebCrypto 的加解密接口是否可用" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2410" TEXT="enc()  [L86]&#10;把网页正文和协议标签编码成 UTF-8" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2411" TEXT="dec()  [L87]&#10;从 UTF-8 字节恢复字符串" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2412" TEXT="concat()  [L88]&#10;拼接不同来源的二进制协议字段" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2413" TEXT="u32be()  [L95]&#10;以大端字节序编码四字节无符号数" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2414" TEXT="b64()  [L100]&#10;把字节数组转换成 Base64 文本" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2415" TEXT="λ@103:19  [L103:19]&#10;将字节追加为待编码的单字节字符" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2416" TEXT="unb64()  [L106]&#10;将 Base64 文本恢复为字节数组" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2417" TEXT="hex()  [L112]&#10;为指纹等生成十六进制表示" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2418" TEXT="λ@113:34  [L113:34]&#10;将单个字节转换成两位十六进制文本" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2419" TEXT="eq()  [L115]&#10;比较两段二进制数据是否相等" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2420" TEXT="randomBytes()  [L120]&#10;调用浏览器随机源取得指定数量的字节" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2421" TEXT="hmacSha256()  [L130]&#10;利用 WebCrypto 计算 HMAC-SHA256" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2422" TEXT="hkdf()  [L136]&#10;按给定盐值、上下文和输出长度进行 HKDF 派生" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2423" TEXT="sha256()  [L148]&#10;为给定数据计算 SHA-256 摘要" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2424" TEXT="fingerprintOf()  [L153]&#10;从身份签名公钥生成用于当面核对的指纹" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2425" TEXT="aesGcmEncrypt()  [L160]&#10;使用 AES-GCM 对消息和附加认证数据执行加密" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2426" TEXT="aesGcmDecrypt()  [L166]&#10;用同一组认证上下文验证密文并恢复明文" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2427" TEXT="x25519()  [L172]&#10;通过网页密码库完成 X25519 共享密钥协商" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2428" TEXT="edSign()  [L176]&#10;用 Ed25519 身份私钥对输入材料签名" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2429" TEXT="edVerify()  [L177]&#10;用 Ed25519 公钥核验签名" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2430" TEXT="generateIdentity()  [L182]&#10;生成网页身份、签名预密钥和一次性密钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2431" TEXT="opkPubs()  [L196]&#10;提取可用于发布的一次性预密钥公有部分" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2432" TEXT="λ@197:55  [L197:55]&#10;从一次性预密钥对提取公钥" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2433" TEXT="bundleFromIdentity()  [L201]&#10;从身份数据组装不包含私钥的公开预密钥包" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2434" TEXT="λ@211:22  [L211:22]&#10;将待发布的一次性公钥编码为 Base64" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2435" TEXT="parseBundle()  [L214]&#10;解析对端公钥包并检查签名及字段长度" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2436" TEXT="f()  [L219]&#10;对公钥包中的指定字段进行解码与格式检查" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2437" TEXT="λ@235:29  [L235:29]&#10;解码并检查收到的一次性公钥长度" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2438" TEXT="serializeIdentity()  [L250]&#10;把当前身份材料序列化到浏览器存储格式" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2439" TEXT="λ@253:55  [L253:55]&#10;从本机预密钥对提取私钥供序列化" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2440" TEXT="λ@263:26  [L263:26]&#10;将本机一次性公钥编码后保存" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2441" TEXT="λ@264:26  [L264:26]&#10;将本机一次性私钥编码后保存" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2442" TEXT="parseIdentity()  [L267]&#10;从保存的字符串和密钥字段恢复网页身份" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2443" TEXT="kp()  [L268]&#10;还原身份记录里的公私钥对象" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2444" TEXT="λ@272:31  [L272:31]&#10;按数组下标恢复本机的一次性预密钥对" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2445" TEXT="findOpk()  [L286]&#10;按标识查找可用的一次性预密钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2446" TEXT="dropOpk()  [L298]&#10;在成功接收后移除已使用的一次性预密钥" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2447" TEXT="λ@300:43  [L300:43]&#10;按公钥排除已消耗的预密钥" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2448" TEXT="refillOpks()  [L305]&#10;为当前网页身份补充新的一次性预密钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2449" TEXT="hkdfSk()  [L311]&#10;从经典 X3DH 协商材料派生初始秘密" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2450" TEXT="kdfRk()  [L315]&#10;根据 DH 结果更新根密钥和链密钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2451" TEXT="kdfCk()  [L319]&#10;从当前链密钥得到本条消息密钥和下一链密钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2452" TEXT="buildAad()  [L324]&#10;将收发者和棘轮报头编码成附加认证数据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2453" TEXT="x3dhInitiatorSecret()  [L327]&#10;在网页发起端完成经典握手并生成初始秘密" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2454" TEXT="x3dhResponderSecret()  [L346]&#10;在网页收件端利用对应私钥恢复经典握手结果" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2455" TEXT="cloneState()  [L365]&#10;深复制当前棘轮状态以便试处理来件" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2456" TEXT="copyBytes()  [L366]&#10;单独复制会话中的字节数组避免共享可变内容" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2457" TEXT="λ@371:61  [L371:61]&#10;逐条复制乱序接收所需的消息密钥" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2458" TEXT="commitState()  [L375]&#10;将已认证的候选状态写回当前会话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2459" TEXT="skippedKey()  [L379]&#10;组合发送链公钥与序号，标记可能迟到的消息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2460" TEXT="wrapInnerText()  [L383]&#10;把正文和业务类型封装为内部 JSON 数据" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2461" TEXT="parseInnerText()  [L390]&#10;检查解密后的内部消息格式并核对外层类型" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2462" TEXT="sessionEncrypt()  [L412]&#10;推进发送链并产生携带认证信息的加密消息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2463" TEXT="decryptOn()  [L442]&#10;在候选会话上处理换链和乱序密钥并尝试解密" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2464" TEXT="openWith()  [L451]&#10;用选定的消息密钥打开当前 AES-GCM 密文" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2465" TEXT="skipKeys()  [L502]&#10;在乱序窗口内预先推导尚未收到的消息密钥" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2466" TEXT="sessionDecrypt()  [L516]&#10;完成认证后提交候选会话并返回明文" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2467" TEXT="createInitiatorSession()  [L534]&#10;用对端公钥包创建发起方的首条发送链" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2468" TEXT="createReceiverSession()  [L550]&#10;由接收到的握手材料初始化经典接收会话" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2469" TEXT="λ@555:13  [L555:13]&#10;异步计算接收方的握手结果并创建接收会话" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2470" TEXT="sessionToJSON()  [L569]&#10;把经典会话和缓存状态序列化为 JSON 对象" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2471" TEXT="b()  [L570]&#10;为持久化编码可选的二进制字段" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2472" TEXT="λ@577:53  [L577:53]&#10;把跳号密钥缓存写成可序列化条目" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2473" TEXT="sessionFromJSON()  [L583]&#10;把保存在 JSON 中的经典会话恢复到内存" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2474" TEXT="u()  [L584]&#10;解码可选会话字段的 Base64 表示" COLOR="#184a47">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2475" TEXT="λ@591:50  [L591:50]&#10;解码并还原保存的跳号密钥" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
          </node>
        </node>
        <node ID="ID_2476" TEXT="icon-192.png&#10;网页应用小尺寸安装图标  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2477" TEXT="icon-512.png&#10;网页应用大尺寸安装图标  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2478" TEXT="index.html&#10;网页实验的表单与聊天容器  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2479" TEXT="manifest.json&#10;描述可安装网页的名称、启动路径和图标  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2280" TEXT="README.md&#10;旧版网页实验的运行说明  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2480" TEXT="styles.css&#10;网页实验的布局与视觉样式  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2481" TEXT="sw.js&#10;缓存网页基础资源并管理后台脚本的版本切换  (10 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2482" TEXT="λ@8:34  [L8:34]&#10;安装时预缓存应用基础资源" COLOR="#684277" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2483" TEXT="λ@9:43  [L9:43]&#10;将基础资源列表整体写入缓存" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2484" TEXT="λ@9:90  [L9:90]&#10;安装资源后请求立即启用新的后台脚本" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2485" TEXT="λ@11:35  [L11:35]&#10;激活时清理旧版本缓存并接管页面" COLOR="#684277" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2486" TEXT="λ@12:38  [L12:38]&#10;枚举所有缓存并批量删除过期项" COLOR="#684277" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2487" TEXT="λ@13:36  [L13:36]&#10;挑出名称与当前缓存版本不符的条目" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
              <node ID="ID_2488" TEXT="λ@13:78  [L13:78]&#10;按名称删除单个旧缓存" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2489" TEXT="λ@14:11  [L14:11]&#10;清理完成后接管已打开的客户端" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2490" TEXT="λ@16:32  [L16:32]&#10;处理网页资源请求并按条件选择缓存" COLOR="#684277" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2491" TEXT="λ@21:78  [L21:78]&#10;有缓存就直接返回，否则发起网络请求" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
      </node>
      <node ID="ID_28" TEXT="relay/&#10;本地网页中继  (3 个文件 | 46 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_2785" TEXT="README.md&#10;说明 Python 本地试验中继的用法  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2786" TEXT="relay.py&#10;为网页实验提供 HTTP 设备目录和离线信箱  (44 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2787" TEXT="now_iso()  [L102]&#10;生成中继记录使用的当前时间字符串" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2788" TEXT="parse_address()  [L106]&#10;解析用户名和设备号组成的地址" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2789" TEXT="check_no_forbidden()  [L118]&#10;检查载荷是否含有不应上交给中继的字段" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2790" TEXT="class ApiError  [L142]&#10;携带本地试验中继的 HTTP 错误信息" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_2791" TEXT="__init__()  [L143]&#10;保存本地中继 API 错误状态和提示文字" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2792" TEXT="class MemoryStore  [L152]&#10;保存进程内试验设备和信箱记录" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_2793" TEXT="__init__()  [L155]&#10;创建内存中的设备登记表和密文队列" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2794" TEXT="register()  [L160]&#10;在内存登记新的设备公开信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2795" TEXT="list_devices()  [L170]&#10;列出某用户可用的设备" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2796" TEXT="get_device()  [L173]&#10;查找内存中的指定设备记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2797" TEXT="revoke()  [L176]&#10;撤销一个已登记设备" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2798" TEXT="is_revoked()  [L185]&#10;判断内存中这个设备是否已终止使用" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2799" TEXT="enqueue()  [L188]&#10;把待收信封加入指定设备的内存队列" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2800" TEXT="pop_all()  [L192]&#10;取出并清空指定设备的内存收件箱" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2801" TEXT="count()  [L195]&#10;返回设备在内存中未领取的信封数量" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2802" TEXT="class SQLiteStore  [L199]&#10;以 SQLite 持久化试验设备和消息" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_2803" TEXT="__init__()  [L202]&#10;打开持久化数据库并准备设备与信封表" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2804" TEXT="register()  [L229]&#10;将设备的公开密钥包和标识写入 SQLite" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2805" TEXT="list_devices()  [L245]&#10;从数据库读取某账号的可用设备列表" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2806" TEXT="get_device()  [L252]&#10;从 SQLite 读取目标设备详情" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2807" TEXT="revoke()  [L259]&#10;保存设备被撤销的标记" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2808" TEXT="is_revoked()  [L276]&#10;查询数据库中的设备撤销记录" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2809" TEXT="enqueue()  [L283]&#10;将待投递信封持久化到 SQLite" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2810" TEXT="pop_all()  [L294]&#10;提取特定收件箱的信封并删除对应存储项" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2811" TEXT="count()  [L306]&#10;统计数据库中该设备积压的信封" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2812" TEXT="class Relay  [L317]&#10;处理网页实验的设备目录、信箱和密钥接口" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_2813" TEXT="__init__()  [L320]&#10;将本地中继业务逻辑连接到所选存储实现" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2814" TEXT="register_device()  [L328]&#10;核验并登记提交到本地 HTTP 中继的新设备" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2815" TEXT="list_devices()  [L367]&#10;查询指定账号的登记设备并整理应答" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2816" TEXT="fetch_bundle()  [L378]&#10;读取允许访问的设备公钥包供初始化会话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2817" TEXT="revoke_device()  [L506]&#10;核对并执行目标设备的撤销请求" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2818" TEXT="_require_recipient()  [L522]&#10;核对目标设备是否可继续接收信封" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2819" TEXT="send_envelope()  [L531]&#10;检查信封字段和收件地址后将其加入队列" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2820" TEXT="fetch_inbox()  [L591]&#10;核对收件设备后批量返回待收信封" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2821" TEXT="inbox_count()  [L625]&#10;向调用者提供尚未取走的信封数" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2822" TEXT="class Handler  [L637]&#10;将 HTTP 请求转换为中继操作并发送应答" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_2823" TEXT="log_message()  [L641]&#10;控制测试 HTTP 中继的访问日志输出" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2824" TEXT="_send_json()  [L645]&#10;把结果编码为 JSON 并设置 HTTP 状态和响应头" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2825" TEXT="do_OPTIONS()  [L663]&#10;应答浏览器发起的跨域预检请求" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2826" TEXT="_drain_body()  [L677]&#10;处理请求中尚未读取的正文以便继续服务" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2827" TEXT="_read_json()  [L689]&#10;按请求长度和格式约束读取 JSON 正文" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2828" TEXT="_path_parts()  [L702]&#10;将请求路径拆为业务路由使用的片段" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2829" TEXT="_query()  [L705]&#10;解析客户端请求中的查询参数" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2830" TEXT="_recipient_from_query()  [L708]&#10;从查询参数恢复目标用户名和设备" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2831" TEXT="do_GET()  [L725]&#10;将读取类请求交给统一中继路由" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2832" TEXT="do_POST()  [L738]&#10;将注册和发送等写入请求交给统一路由" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2833" TEXT="do_DELETE()  [L751]&#10;将撤销等删除请求交给统一路由" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2834" TEXT="_route()  [L764]&#10;根据方法与路径选择设备或收件箱业务，统一处理异常" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2835" TEXT="main()  [L865]&#10;读取监听端口和存储配置并启动旧版 HTTP 中继" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2836" TEXT="relay_client.py&#10;以脚本方式请求并检查网页试验中继  (2 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2837" TEXT="call()  [L36]&#10;调用旧中继 HTTP 接口并解析 JSON 结果" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2838" TEXT="main()  [L54]&#10;解析命令行选择的设备或信封操作并展示返回值" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
      </node>
      <node ID="ID_29" TEXT="relay-prod/&#10;网页中继服务与数据库配置  (4 个文件 | 46 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_2732" TEXT="README.md&#10;说明 Worker 中继实验的部署方法  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2733" TEXT="schema.sql&#10;定义 Worker 存储使用的数据库表  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2734" TEXT="worker.mjs&#10;在 Worker 环境处理设备目录、信箱和请求限流  (46 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2735" TEXT="class ApiError  [L54]&#10;为网页中继请求返回可识别的接口错误" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_2736" TEXT="constructor()  [L55]&#10;记录 API 错误的状态码和可返回给客户端的说明" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2737" TEXT="parseAddress()  [L57]&#10;解析账号与设备组成的收件地址" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2738" TEXT="checkForbidden()  [L63]&#10;拒绝协议不允许提交到中继的敏感字段" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2739" TEXT="isB64()  [L73]&#10;检查待处理字段是否符合 Base64 编码形式" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2740" TEXT="class InMemoryStore  [L83]&#10;用内存模拟网页中继存储" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_2741" TEXT="constructor()  [L84]&#10;准备内存设备目录、撤销记录与消息队列" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2742" TEXT="key()  [L85]&#10;组合用户名和设备名生成存储键" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2743" TEXT="register()  [L86]&#10;在内存目录登记设备和公开密钥包" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2744" TEXT="list()  [L95]&#10;列出该用户仍然可用的设备" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2745" TEXT="λ@95:61  [L95:61]&#10;按用户名筛选内存中的设备记录" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2746" TEXT="get()  [L96]&#10;按账号和设备名取得一条登记信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2747" TEXT="revoke()  [L97]&#10;把指定设备标记为撤销" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2748" TEXT="isRevoked()  [L103]&#10;检查内存目录中的设备撤销状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2749" TEXT="enqueue()  [L104]&#10;把密文信封放入指定设备的待取队列" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2750" TEXT="popAll()  [L109]&#10;取出并移除该设备全部待收信封" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2751" TEXT="count()  [L110]&#10;统计当前收件箱中的待处理信封数" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2752" TEXT="fetchBundle()  [L113]&#10;读取内存中的设备公钥包并处理一次性材料" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2753" TEXT="createD1Store()  [L142]&#10;将 D1 数据库适配成中继使用的设备与队列接口" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2754" TEXT="q()  [L143]&#10;准备绑定参数的 D1 查询" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2755" TEXT="register()  [L145]&#10;在数据库登记设备及其公开信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2756" TEXT="list()  [L153]&#10;查询账号名下未撤销的设备" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2757" TEXT="λ@155:36  [L155:36]&#10;将查询结果的 JSON 列还原为设备对象" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2758" TEXT="get()  [L157]&#10;查询数据库中指定设备的登记内容" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2759" TEXT="revoke()  [L161]&#10;更新 D1 里目标设备的撤销状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2760" TEXT="isRevoked()  [L168]&#10;从 D1 查询设备是否已撤销" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2761" TEXT="enqueue()  [L171]&#10;在数据库收件箱中追加一条加密信封" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2762" TEXT="popAll()  [L174]&#10;从 D1 取出当前设备的队列并清理已取项" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2763" TEXT="λ@177:36  [L177:36]&#10;将已取出的信箱记录解析为消息对象" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2764" TEXT="count()  [L179]&#10;查询数据库中待取的信封数量" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2765" TEXT="fetchBundle()  [L183]&#10;从 D1 提供建链所需的设备密钥包" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2766" TEXT="class RateLimiter  [L202]&#10;按时限控制中继请求频率" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_2767" TEXT="constructor()  [L203]&#10;建立时间窗口、请求次数与限流存储等参数" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2768" TEXT="λ@206:33  [L206:33]&#10;为限流器提供默认的毫秒时间戳" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2769" TEXT="check()  [L208]&#10;按访问标识检查时间窗口内的请求次数" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2770" TEXT="createD1RateStore()  [L223]&#10;把 D1 存储适配成限流计数器使用的接口" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2771" TEXT="get()  [L226]&#10;读取该标识在数据库中的限流状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2772" TEXT="set()  [L227]&#10;保存当前窗口的限流计数与期限" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2773" TEXT="mapRateStore()  [L233]&#10;为普通 Map 实现相同的限流访问接口" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2774" TEXT="get()  [L235]&#10;从内存计数表读取限制状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2775" TEXT="set()  [L235]&#10;向内存计数表写入新的窗口状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2776" TEXT="createHandler()  [L239]&#10;将业务存储、限流和请求分发组装成 Worker 处理器" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2777" TEXT="requireRecipient()  [L245]&#10;检查收件设备存在且没有被撤销" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2778" TEXT="ok()  [L249]&#10;构建成功操作使用的响应对象" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2779" TEXT="err()  [L250]&#10;把错误状态和说明转换成客户端可读的响应" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2780" TEXT="handle()  [L255]&#10;核验请求方法、路径和参数并调用相应存储操作" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2781" TEXT="λ@265:54  [L265:54]&#10;请求正文无法解析为 JSON 时返回空对象" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
          </node>
          <node ID="ID_2782" TEXT="fetch()  [L348]&#10;作为云端 Worker 入口接收 HTTP 请求并返回处理结果" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2783" TEXT="json()  [L353]&#10;为处理结果设置状态码和 JSON 响应头" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_2784" TEXT="wrangler.toml&#10;声明 Worker 的部署参数与存储绑定  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_30" TEXT="voice/&#10;网页通话信令  (2 个文件 | 18 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_2839" TEXT="README.md&#10;说明网页端呼叫信令的试验范围  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2840" TEXT="signalling.js&#10;维护网页通话的邀请、响应、结束与超时状态  (18 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2841" TEXT="λ@35:2  [L35:2]&#10;初始化网页通话状态机、邀请超时和信令接口" COLOR="#684277" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2842" TEXT="randomCallId()  [L39]&#10;为每次浏览器通话生成随机会话标识" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2843" TEXT="λ@46:29  [L46:29]&#10;把每个随机字节追加到通话编号" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2844" TEXT="CallSession()  [L50]&#10;初始化一次 WebRTC 信令会话及其状态、超时和回调" COLOR="#184a47" FOLDED="true">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              <node ID="ID_2845" TEXT="λ@56:32  [L56:32]&#10;提供通话计时使用的默认时钟" COLOR="#684277">
                <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
              </node>
            </node>
            <node ID="ID_2846" TEXT="CallSession.prototype.isLive()  [L63]&#10;判断当前信令会话是否尚未结束" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2847" TEXT="CallSession.prototype.isExpired()  [L66]&#10;核对信令或会话是否已过期" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2848" TEXT="CallSession.prototype.invite()  [L73]&#10;发送本端呼叫邀请并进入等待状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2849" TEXT="CallSession.prototype.receiveInvite()  [L89]&#10;核对收到的邀请并建立来电状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2850" TEXT="CallSession.prototype.accept()  [L101]&#10;同意来电并构造接受事件" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2851" TEXT="CallSession.prototype.reject()  [L114]&#10;拒接来电并结束邀请流程" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2852" TEXT="CallSession.prototype.hangup()  [L119]&#10;结束当前通话并通知对端" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2853" TEXT="CallSession.prototype.receiveAccept()  [L127]&#10;处理对端接听的确认信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2854" TEXT="CallSession.prototype.receiveReject()  [L140]&#10;接收对端拒接消息并更新状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2855" TEXT="CallSession.prototype.receiveHangup()  [L146]&#10;接收对端的结束消息，清理通话状态" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2856" TEXT="CallSession.prototype.receiveIce()  [L152]&#10;接收并分发对端的 WebRTC ICE 候选信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2857" TEXT="CallSession.prototype.connectMedia()  [L160]&#10;调用媒体连接接口，处理当前环境的可用性" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2858" TEXT="CallSession.prototype.checkExpiry()  [L169]&#10;按当前时间判断是否结束已过期的会话" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
      </node>
      <node ID="ID_2199" TEXT="PLAN.md&#10;记录旧版网页及配套实验的规划  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_2200" TEXT="STATUS.md&#10;记录各项实验的实现状态  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
    </node>
    <node ID="ID_31" TEXT="prospectus/&#10;项目介绍材料与视觉资源  (18 个文件 | 18 处函数)" COLOR="#135d71" POSITION="right" STYLE="bubble" FOLDED="true">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="true" />
      <node ID="ID_32" TEXT="logo-options/&#10;标识设计备选图  (5 个文件 | 0 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_111" TEXT="logo-opt-a.png&#10;标志设计方案 A  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_112" TEXT="logo-opt-b.png&#10;标志设计方案 B  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_113" TEXT="logo-opt-c.png&#10;标志设计方案 C  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_114" TEXT="logo-opt-d.png&#10;标志设计方案 D  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_115" TEXT="logo-options-sheet.png&#10;标志方案对照页  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_33" TEXT="source/&#10;项目介绍的可编辑源材料  (8 个文件 | 18 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_116" TEXT="build_deck.py&#10;生成项目介绍演示文稿  (8 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_117" TEXT="slide()  [L28]&#10;创建一页演示文稿并按当前位置使用相应布局" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_118" TEXT="_set_font()  [L31]&#10;为文字片段设置字体、字号和样式" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_119" TEXT="tx()  [L42]&#10;在给定位置加入可编辑文字框" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_120" TEXT="rect()  [L68]&#10;按坐标和颜色绘制版式中的矩形" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_121" TEXT="shape_text()  [L81]&#10;将排好格式的文字写入已有形状" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_122" TEXT="content_slide()  [L97]&#10;按统一的内容页规则建立页面和标题" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_123" TEXT="bullets()  [L113]&#10;将一组内容排为项目列表" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_124" TEXT="styled_table()  [L123]&#10;生成有统一表头、字号与配色的数据表格" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_125" TEXT="build_prospectus.py&#10;按章节排版并生成模拟招股说明书  (6 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_126" TEXT="class Doc  [L54]&#10;对模拟说明书的 PDF 文档、章节标题和目录进行排版" COLOR="#963646" STYLE="bubble" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="true" />
            <node ID="ID_127" TEXT="afterFlowable()  [L55]&#10;在文档流元素完成排版后登记目录标题和定位信息" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_128" TEXT="footer()  [L59]&#10;为正文页绘制页脚与页码" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_129" TEXT="cover_footer()  [L69]&#10;为封面绘制单独的页脚" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_130" TEXT="render_blocks()  [L72]&#10;按类型将内容块转成段落、表格等可排版对象" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_131" TEXT="make_story()  [L138]&#10;组织封面、目录及各章的排版顺序" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_132" TEXT="build()  [L200]&#10;执行文档构建并输出项目介绍 PDF" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_133" TEXT="content_a.py&#10;保存封面、摘要和发行内容  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_134" TEXT="content_b.py&#10;保存业务与行业章节内容  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_135" TEXT="content_c.py&#10;保存管理、股本和承销等章节内容  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_136" TEXT="content_d.py&#10;保存补充材料及结尾条款  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_137" TEXT="make_logo.py&#10;绘制并导出项目标志  (3 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_138" TEXT="keyhole()  [L12]&#10;构造标志中央的锁孔图形" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_139" TEXT="draw_mark()  [L17]&#10;根据比例和指定配色绘制应用标志" COLOR="#184a47" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_140" TEXT="k()  [L21]&#10;按当前输出比例换算图形尺寸" COLOR="#184a47">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_141" TEXT="patch_numbers.py&#10;将演练版数字写入材料源文件  (1 处函数)" COLOR="#304864" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_142" TEXT="patch()  [L7]&#10;依照脚本中的替换关系修正介绍材料里引用的数值" COLOR="#184a47">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
      </node>
      <node ID="ID_106" TEXT="ECNUchat-Form-S-1-Prospectus.pdf&#10;模拟招股说明书成品  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_107" TEXT="ECNUchat-Nasdaq-Introduction.pptx&#10;项目介绍演示文稿  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_109" TEXT="logo-full.png&#10;带完整字标的标志  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_110" TEXT="logo-mark.png&#10;独立图标标志  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_108" TEXT="README.md&#10;说明模拟材料的用途及生成方式  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
    </node>
    <node ID="ID_34" TEXT="中期汇报/&#10;中期答辩资料与配套演示  (27 个文件 | 138 处函数)" COLOR="#135d71" POSITION="right" STYLE="bubble" FOLDED="true">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="true" />
      <node ID="ID_35" TEXT="配图/&#10;中期演示使用的图片  (8 个文件 | 0 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_3016" TEXT="fig_arch.png&#10;系统架构示意图  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3017" TEXT="fig_fingerprint.png&#10;身份指纹核对示意图  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3018" TEXT="fig_group.png&#10;群聊状态与成员示意图  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3019" TEXT="fig_handshake.png&#10;会话握手流程图  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3020" TEXT="fig_keys.png&#10;密钥种类示意图  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3021" TEXT="fig_ratchet.png&#10;棘轮更新流程图  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3022" TEXT="paper-fig-dr.png&#10;双棘轮论文配图  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3023" TEXT="paper-fig-pqxdh.png&#10;PQXDH 论文配图  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_2957" TEXT="condense.py&#10;精简中期汇报演示内容  (5 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2958" TEXT="style_of()  [L11]&#10;取得原形状的文字格式作为改写依据" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2959" TEXT="set_text()  [L20]&#10;以原有样式替换文本框内容" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2960" TEXT="bump()  [L47]&#10;在指定上限内增大文字字号" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2961" TEXT="S()  [L61]&#10;按页码选择中期演示文稿页面" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2962" TEXT="shp()  [L64]&#10;按页面和形状序号取得编辑对象" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_2963" TEXT="condense2.py&#10;进一步整理和压缩中期讲解内容  (6 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2964" TEXT="style_of()  [L9]&#10;读取要继续沿用的文字样式" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2965" TEXT="set_text()  [L18]&#10;替换页面形状中的原有文字" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2966" TEXT="bump()  [L43]&#10;在给定字号上限内放大正文" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2967" TEXT="set_cell()  [L57]&#10;改写指定表格单元格的显示文字" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2968" TEXT="S()  [L66]&#10;按页码取出当前处理的幻灯片" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2969" TEXT="shp()  [L69]&#10;定位一页中特定编号的形状" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_2859" TEXT="ECNUchat-中期汇报-讲稿.md&#10;中期汇报对应的讲稿  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_2860" TEXT="ECNUchat-中期汇报-速记卡.md&#10;汇报时快速查阅的提纲  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_2861" TEXT="ECNUchat-中期汇报-预览.pdf&#10;中期演示文稿预览  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_2862" TEXT="ECNUchat-中期汇报.pptx&#10;中期汇报演示文稿  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_2863" TEXT="ECNUchat-答辩-论文三问一页纸.md&#10;论文相关问题的单页备忘  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_2864" TEXT="ECNUchat-答辩问答-动态网状图.html&#10;动态布局答辩题、术语和关联，提供搜索与拖拽  (71 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2865" TEXT="addNode()  [L206]&#10;向答辩关系图增加一个带位置和分类的节点" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2866" TEXT="addEdge()  [L207]&#10;登记问题、模块或知识点之间的连线" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2867" TEXT="buildGraph()  [L208]&#10;根据问答材料构造要显示的关系网络" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2868" TEXT="λ@211:23  [L211:23]&#10;按预设角度创建主题分组节点" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2869" TEXT="λ@216:32  [L216:32]&#10;为每道答辩题创建节点并连接所在主题" COLOR="#684277" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2870" TEXT="λ@218:46  [L218:46]&#10;挑出同组题目以计算相对位置" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2871" TEXT="λ@225:23  [L225:23]&#10;为互相关联的问题添加边" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2872" TEXT="λ@226:22  [L226:22]&#10;定位术语节点并连接相关问题" COLOR="#684277" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2873" TEXT="λ@228:21  [L228:21]&#10;累加术语关联问题的横纵坐标" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2874" TEXT="λ@233:21  [L233:21]&#10;在术语与对应问题间添加一条边" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_2875" TEXT="render()  [L238]&#10;创建或刷新关系图的可视元素" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2876" TEXT="λ@240:17  [L240:17]&#10;为每条关系生成 SVG 线条" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2877" TEXT="λ@249:17  [L249:17]&#10;为每个图节点生成图形、文字并注册交互" COLOR="#684277" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2878" TEXT="λ@277:39  [L277:39]&#10;在按下指针时开始拖动指定节点" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2879" TEXT="λ@278:38  [L278:38]&#10;悬停时临时突出节点及相邻关系" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
            <node ID="ID_2880" TEXT="λ@279:38  [L279:38]&#10;移开指针时恢复原有选择的高亮" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_2881" TEXT="step()  [L286]&#10;推进布局模拟的一次计算" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2882" TEXT="λ@301:17  [L301:17]&#10;计算连线对节点位置的作用" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2883" TEXT="λ@310:17  [L310:17]&#10;更新非中心、非拖动节点的运动状态" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2884" TEXT="draw()  [L320]&#10;根据当前节点位置绘制连线与标签" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2885" TEXT="λ@321:17  [L321:17]&#10;按两端节点位置重新设置连线坐标" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2886" TEXT="λ@322:17  [L322:17]&#10;把图形平移到节点的最新位置" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2887" TEXT="loop()  [L324]&#10;管理关系图的连续绘制帧" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2888" TEXT="applyView()  [L327]&#10;把当前平移和缩放状态作用到视图" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2889" TEXT="fitView()  [L328]&#10;按全部节点的范围调整缩放和居中位置" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2890" TEXT="λ@331:17  [L331:17]&#10;统计全部节点的边界以便适配视口" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2891" TEXT="toWorld()  [L338]&#10;将屏幕指针坐标换算为图中的坐标" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2892" TEXT="λ@339:31  [L339:31]&#10;围绕滚轮所在位置缩放图形" COLOR="#684277">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2893" TEXT="startDrag()  [L347]&#10;记录本次拖动起点及目标节点" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2894" TEXT="λ@352:37  [L352:37]&#10;在空白区域按下时记录平移起点" COLOR="#684277">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2895" TEXT="λ@353:37  [L353:37]&#10;随指针移动被拖节点或整个视图" COLOR="#684277">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2896" TEXT="λ@363:35  [L363:35]&#10;松开后区分选择、拖动和取消选择" COLOR="#684277">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2897" TEXT="esc()  [L371]&#10;转义显示内容中的 HTML 特殊字符" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2898" TEXT="neighbors()  [L372]&#10;查找与目标节点通过边直接相连的节点" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2899" TEXT="λ@372:65  [L372:65]&#10;从每条边两端收集当前节点的邻居" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2900" TEXT="focus()  [L373]&#10;突出显示所选节点及其关联区域" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2901" TEXT="λ@374:71  [L374:71]&#10;清除节点和连线的弱化样式" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2902" TEXT="λ@374:122  [L374:122]&#10;清除上一轮高亮的连线" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2903" TEXT="λ@376:17  [L376:17]&#10;淡化与焦点无关的节点" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2904" TEXT="λ@377:19  [L377:19]&#10;判断连线是否与当前节点相连并更新显示" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2905" TEXT="chipsQ()  [L379]&#10;生成关联问题的可选标签" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2906" TEXT="λ@379:41  [L379:41]&#10;把题号和标题组装成可点击标签" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2907" TEXT="select()  [L380]&#10;选中节点并刷新答辩详情区" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2908" TEXT="λ@382:50  [L382:50]&#10;移除原选中节点的样式" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2909" TEXT="λ@388:48  [L388:48]&#10;筛选当前问题关联的边" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2910" TEXT="λ@388:88  [L388:88]&#10;取得每条关联边另一端的题号" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2911" TEXT="λ@388:126  [L388:126]&#10;把去重后的关联题号升序排列" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2912" TEXT="λ@389:31  [L389:31]&#10;找出包含当前问题的术语下标" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2913" TEXT="λ@389:82  [L389:82]&#10;排除未关联术语的占位下标" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2914" TEXT="λ@395:74  [L395:74]&#10;生成跳转到术语的标签" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2915" TEXT="λ@401:73  [L401:73]&#10;按题号排列与术语对应的问题" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2916" TEXT="λ@403:46  [L403:46]&#10;找到当前主题中的题目" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2917" TEXT="λ@403:91  [L403:91]&#10;按数字顺序排列主题下的题目" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2918" TEXT="λ@413:56  [L413:56]&#10;从详情栏平滑滚动到对应问答正文" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2919" TEXT="λ@415:48  [L415:48]&#10;为详情栏的节点标签批量注册点击事件" COLOR="#684277" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2920" TEXT="λ@415:81  [L415:81]&#10;点击标签选中目标并将视图移到该节点" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
        </node>
        <node ID="ID_2921" TEXT="panTo()  [L420]&#10;平滑移动视图使目标节点靠近中心" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2922" TEXT="λ@422:64  [L422:64]&#10;切换术语节点和配套连线是否显示" COLOR="#684277" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2923" TEXT="λ@424:17  [L424:17]&#10;逐一更新术语节点的可见性" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2924" TEXT="λ@425:19  [L425:19]&#10;逐一更新术语与问题连线的可见性" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2925" TEXT="λ@427:61  [L427:61]&#10;响应问题间连线的显示开关" COLOR="#684277" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2926" TEXT="λ@428:19  [L428:19]&#10;切换当前问题关联线条的显示状态" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2927" TEXT="λ@430:63  [L430:63]&#10;根据勾选状态启停图形动画" COLOR="#684277">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2928" TEXT="λ@432:63  [L432:63]&#10;重新生成布局、绑定面板并适配视图" COLOR="#684277">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2929" TEXT="λ@433:62  [L433:62]&#10;请求全屏后延时调整图形范围" COLOR="#684277">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2930" TEXT="λ@434:61  [L434:61]&#10;搜索问题与术语，空查询时恢复选中关系" COLOR="#684277" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2931" TEXT="λ@438:32  [L438:32]&#10;在问题标题和摘要等字段中查找关键词" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2932" TEXT="λ@439:22  [L439:22]&#10;在术语名称和解释中查找关键词" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2933" TEXT="λ@440:17  [L440:17]&#10;在搜索时降低未命中节点的亮度" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2934" TEXT="λ@441:19  [L441:19]&#10;根据端点匹配情况突出相关连线" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2935" TEXT="rebindPanel()  [L443]&#10;为新生成的详情面板重新绑定交互事件" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_2936" TEXT="ECNUchat-答辩问答-网状导图.html&#10;按主题和关联题组织答辩问答的交互导图  (17 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2937" TEXT="λ@226:20  [L226:20]&#10;将问题间连线转换为双向邻接表" COLOR="#684277">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2938" TEXT="esc()  [L227]&#10;转义答辩内容中的 HTML 特殊字符" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2939" TEXT="showQ()  [L228]&#10;展示选中问题及关联的回答与知识点" COLOR="#184a47" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2940" TEXT="λ@231:47  [L231:47]&#10;按题号突出当前选中的问题节点" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2941" TEXT="λ@232:43  [L232:43]&#10;对相邻问题的编号升序排序" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2942" TEXT="λ@238:107  [L238:107]&#10;用题号和摘要组装关联问题标签" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
          <node ID="ID_2943" TEXT="λ@240:46  [L240:46]&#10;给每个关联标签添加点击行为" COLOR="#684277" FOLDED="true">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            <node ID="ID_2944" TEXT="λ@240:79  [L240:79]&#10;在侧栏显示被点击标签对应的问题" COLOR="#684277">
              <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
            </node>
          </node>
          <node ID="ID_2945" TEXT="λ@242:38  [L242:38]&#10;从详情区跳到页面上的问答原文" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2946" TEXT="λ@244:45  [L244:45]&#10;给图内各问题节点绑定点击事件" COLOR="#684277" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2947" TEXT="λ@244:80  [L244:80]&#10;显示点击的问题节点对应的详情" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2948" TEXT="λ@245:45  [L245:45]&#10;为每个主题分组绑定跳转事件" COLOR="#684277" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2949" TEXT="λ@245:80  [L245:80]&#10;根据组号滚动到对应主题正文" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2950" TEXT="λ@246:67  [L246:67]&#10;响应跨组连线的显示开关" COLOR="#684277" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2951" TEXT="λ@247:47  [L247:47]&#10;按勾选状态逐条显示或隐藏跨组连线" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
        <node ID="ID_2952" TEXT="λ@249:61  [L249:61]&#10;读取搜索输入并遍历所有问题节点" COLOR="#684277" FOLDED="true">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
          <node ID="ID_2953" TEXT="λ@251:47  [L251:47]&#10;按题目是否匹配调整节点亮度，清空后复原" COLOR="#684277">
            <font NAME="Microsoft YaHei" SIZE="11" BOLD="false" />
          </node>
        </node>
      </node>
      <node ID="ID_2954" TEXT="ECNUchat-答辩问答准备.md&#10;整理答辩问题与参考回答  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_2955" TEXT="ECNUchat-队友速通手册.md&#10;帮助组员快速了解项目的说明  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_2970" TEXT="final.py&#10;处理汇报演示稿的终稿排版  (5 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2971" TEXT="S()  [L18]&#10;根据页码定位待定稿页面" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2972" TEXT="replace_in_slide()  [L21]&#10;逐个查找并替换一页中出现的指定文本" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2973" TEXT="_font()  [L38]&#10;设置字形、字号和强调属性" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2974" TEXT="add_text()  [L49]&#10;在最终页面指定位置插入文本框" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2975" TEXT="add_panel()  [L121]&#10;按布局添加承载说明文字的面板" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_2976" TEXT="final17.py&#10;处理 17 页版本的汇报内容  (3 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2977" TEXT="S()  [L12]&#10;定位十七页版中的指定幻灯片" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2978" TEXT="para_rewrite()  [L15]&#10;以段落为单位重写需要修订的文案" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2979" TEXT="run_replace()  [L27]&#10;在保留字符级格式的情况下替换指定文字片段" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_2980" TEXT="merge.py&#10;合并汇报演示文稿  (1 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2981" TEXT="delete_slide()  [L70]&#10;从合并后的幻灯片集合中移除指定页面" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_2982" TEXT="paperslide.py&#10;生成与参考论文对应的演示页  (7 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2983" TEXT="remove()  [L18]&#10;删除待替换的旧版页面元素" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2984" TEXT="near()  [L21]&#10;根据坐标容差判断某元素是否位于目标位置" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2985" TEXT="style_of()  [L37]&#10;读取已有形状的文字外观" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2986" TEXT="set_text()  [L46]&#10;在指定形状中更新论文相关说明" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2987" TEXT="_font()  [L71]&#10;设置论文章节使用的字符格式" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2988" TEXT="add_text()  [L82]&#10;创建可编辑的论文说明文本框" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2989" TEXT="add_panel()  [L97]&#10;加入论文与工程实现对应关系的展示区域" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_2956" TEXT="README.md&#10;说明中期汇报资料与生成方式  (无函数定义)" COLOR="#304864">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
      </node>
      <node ID="ID_2990" TEXT="rebuild_native.py&#10;重建演示文稿的可编辑原生对象  (11 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_2991" TEXT="_font()  [L30]&#10;设置中期版页面文字样式" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2992" TEXT="fill_text()  [L40]&#10;向已有框中按行填入文字" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2993" TEXT="tx()  [L52]&#10;创建按布局定位的文本框" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2994" TEXT="bx()  [L57]&#10;生成用来表示模块或步骤的矩形元素" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2995" TEXT="arrow_r()  [L70]&#10;生成向右的流程箭头" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2996" TEXT="arrow_d()  [L76]&#10;生成向下的流程箭头" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2997" TEXT="remove_pictures()  [L82]&#10;移除需要用可编辑控件替换的旧图片" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2998" TEXT="furniture()  [L90]&#10;放入各页面共用的标题、页脚和标记" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_2999" TEXT="takeaway()  [L94]&#10;在页面加入要点或结论文字" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3000" TEXT="slide()  [L97]&#10;定位或建立一页待重排的演示页面" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3001" TEXT="arch_col()  [L197]&#10;排布架构示意图中的一列模块" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_3002" TEXT="restyle.py&#10;统一演示文稿的排版与样式  (2 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_3003" TEXT="add_rect()  [L18]&#10;添加用于重新分区或强调的矩形" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3004" TEXT="S()  [L33]&#10;按页码查找要重新设置风格的幻灯片" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
      <node ID="ID_3005" TEXT="visualize.py&#10;生成讲解架构与密码流程的图形  (10 处函数)" COLOR="#304864" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="false" />
        <node ID="ID_3006" TEXT="style_of()  [L24]&#10;提取原有字体等样式参数" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3007" TEXT="set_text()  [L33]&#10;为版面元素写入调整后的文本" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3008" TEXT="remove()  [L58]&#10;从页面移除被替换的原有形状" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3009" TEXT="_font()  [L61]&#10;设置新加入文字的字号与色彩" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3010" TEXT="add_box()  [L74]&#10;按位置添加图示使用的容器" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3011" TEXT="box_text()  [L95]&#10;将说明内容填入指定图形" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3012" TEXT="add_arrow()  [L106]&#10;在相邻流程元素之间加入箭头" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3013" TEXT="S()  [L116]&#10;按页码取得目标页面" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3014" TEXT="shp()  [L119]&#10;按页码及对象下标选定特定控件" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
        <node ID="ID_3015" TEXT="chip_grid()  [L149]&#10;将多项短标签按规则排列为网格" COLOR="#184a47">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
    </node>
    <node ID="ID_36" TEXT=".github/&#10;GitHub 仓库配置  (1 个文件 | 0 处函数)" COLOR="#135d71" POSITION="right" STYLE="bubble" FOLDED="true">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="true" />
      <node ID="ID_37" TEXT="workflows/&#10;自动化构建与发布流程  (1 个文件 | 0 处函数)" COLOR="#135d71" STYLE="bubble" FOLDED="true">
        <font NAME="Microsoft YaHei" SIZE="14" BOLD="true" />
        <node ID="ID_39" TEXT="native-desktop.yml&#10;在持续集成环境构建原生桌面安装包  (无函数定义)" COLOR="#304864">
          <font NAME="Microsoft YaHei" SIZE="12" BOLD="false" />
        </node>
      </node>
    </node>
    <node ID="ID_38" TEXT=".gitattributes&#10;规定仓库中文件类型与换行处理规则  (无函数定义)" COLOR="#304864" POSITION="right">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="false" />
    </node>
    <node ID="ID_40" TEXT=".gitignore&#10;列出无需纳入版本控制的文件与目录  (无函数定义)" COLOR="#304864" POSITION="right">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="false" />
    </node>
    <node ID="ID_41" TEXT=".nojekyll&#10;关闭静态站点默认的 Jekyll 处理  (无函数定义)" COLOR="#304864" POSITION="right">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="false" />
    </node>
    <node ID="ID_42" TEXT="LICENSE&#10;项目源代码的许可条款  (无函数定义)" COLOR="#304864" POSITION="right">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="false" />
    </node>
    <node ID="ID_43" TEXT="README-classic.md&#10;早期终端版的使用和实现说明  (无函数定义)" COLOR="#304864" POSITION="right">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="false" />
    </node>
    <node ID="ID_44" TEXT="README.md&#10;项目总入口，介绍原生版的安装、运行与文档  (无函数定义)" COLOR="#304864" POSITION="right">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="false" />
    </node>
    <node ID="ID_45" TEXT="REPORT.md&#10;记录项目设计、实现和验证情况  (无函数定义)" COLOR="#304864" POSITION="right">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="false" />
    </node>
    <node ID="ID_143" TEXT="requirements.txt&#10;项目开发和运行的 Python 依赖  (无函数定义)" COLOR="#304864" POSITION="right">
      <font NAME="Microsoft YaHei" SIZE="16" BOLD="false" />
    </node>
  </node>
</map>
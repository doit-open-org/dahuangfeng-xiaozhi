# 工作知识笔记

按问题和概念持续更新，避免重复记录。

## Index

| 编号 | 主题 | 状态 |
|---|---|---|
| [KN-001](#kn-001esp-idf-自定义分区表的路径基准与配置生效) | ESP-IDF 自定义分区表的路径基准与配置生效 | 路径和资源已恢复，完整构建通过，未实机验证 |
| [KN-002](#kn-002条件编译中的-c-虚函数声明必须保持一致) | 条件编译中的 C++ 虚函数声明必须保持一致 | 当前 PCM 配置完整构建通过，未验证硬件 Opus 配置 |
| [KN-003](#kn-003vb-上行音频的-opus-透传与-pcm-编码职责) | VB 上行音频的 Opus 透传与 PCM 编码职责 | 已核对当前源码与配置，未抓取 VB 实际音频帧 |

## KN-001：ESP-IDF 自定义分区表的路径基准与配置生效

状态：路径和资源已恢复，完整构建通过，未实机验证

<!-- work-note {"id": "KN-001", "kind": "knowledge", "sources": ["firmware/doit/MZ33-JJYX-S3-7014/sdkconfig.defaults.board", "firmware/doit/MZ33-JJYX-S3-7014/16m_mz33.csv", "main/CMakeLists.txt", "firmware/doit/MZ33-JJYX-S3-7014/tools/build_mmap_assets.py", ".gitignore", "firmware/doit/MZ33-JJYX-S3-7014/assets", "ui/page/home/vw_home.c", "ui/page/startup/vw_startup.c", "firmware/doit/MZ33-JJYX-S3-7014/zw_sdcard.c"]} -->

### 前置概念与核心原理

ESP-IDF 使用 CSV 描述 Flash 中各个分区的位置、类型和容量，并生成 partition-table.bin。Ninja 根据 CMake 生成的依赖路径查找 CSV；提示 missing and no known rule to make it 表示该依赖文件不存在且没有生成规则，并不等于整个项目内没有同名文件。

本机 ESP-IDF 5.5.2 的 components/partition_table/project_include.cmake 明确将自定义分区表相对路径按 PROJECT_DIR（项目根目录）解析。路径基准由使用该配置的代码决定，不能根据配置文件所在目录或 Ninja 的 build 工作目录推断。

sdkconfig.defaults 及板级 defaults 提供默认值；已存在的 sdkconfig 保存当前配置。修正 defaults 后，还需要修正已有 sdkconfig 并重新执行 idf.py reconfigure，让 build 中的 CMake/Ninja 派生文件更新，不能只手改 build.ninja。

### 实际案例与最小应用示例

MZ33 板的分区 CSV 实际位于项目内 firmware/doit/MZ33-JJYX-S3-7014/16m_mz33.csv。旧配置带有 ../，解析后指向项目外的同级 firmware 目录，恰好对应用户日志中的缺失路径。本次由 AI 辅助修正板级默认配置以及本地 sdkconfig 的 CUSTOM_FILENAME/FILENAME；用户原有 mz33_s3_701.cc 修改未动。

下面为脱离本项目的示意：若项目根目录为 /work/device，CSV 为 /work/device/partitions/custom.csv，则配置如下；写成 ../partitions/custom.csv 会指向 /work/partitions/custom.csv。

```ini
CONFIG_PARTITION_TABLE_CUSTOM_FILENAME="partitions/custom.csv"
```

### 排查方法与验证边界

先比较报错绝对路径与真实文件位置，再查 defaults、sdkconfig 和 build/config 中的路径是否一致；最后用同版 ESP-IDF 重新配置和生成分区表。保留工程内相对路径可以避免绑定开发机绝对路径。

本次使用本机 gen_esp32part.py，以当前 16MB Flash、0x8000 分区表偏移生成 /tmp/mz33-partition-table.bin 并反解析，两个步骤均成功。验证了 CSV 格式与布局，包括 doit_assets 起始 0x510000、容量 10M；未证明应用编译或实机运行通过。

首次 idf.py reconfigure 因组件仓库连接失败而中止。随后用户提供的新日志已能完成依赖解析，并定位到 MZ33 素材目录缺失。补回下述资源后，本轮 idf.py reconfigure 已成功，分区表路径已在构建中生效；完整构建已通过。

### 解释性自测

- 为什么仅修改 defaults 可能仍报旧路径？已有 sdkconfig 保存当前取值，build 中还保存派生依赖；应同步当前配置并重新配置。
- 为什么 CSV 独立生成成功后仍不能宣布完整构建通过？独立工具只验证分区描述，组件解析、资源打包、应用编译与链接都有各自输入和失败条件。
- 路径写成绝对路径可以解决吗？本机可指向正确文件，但会绑定本地目录；对于随项目保存的 CSV，按项目根目录写相对路径更便于迁移。

### 后续验证：恢复 MZ33 素材输入

当前项目的 firmware/doit/MZ33-JJYX-S3-7014 下原先没有 assets 或 asserts 目录；CMake 要求的拼写为 assets。该目录被 .gitignore 明确忽略，因此 Git 拉取本身不能保证恢复素材。仅创建空目录也不足：打包脚本会拒绝没有 GIF/VPG/JPG/JPEG 的输入。普通 assets 分区不存在的提示不是此次错误，本板使用的是 doit_assets 分区。

扩大本机搜索后，在 /home/cjs/esp/ESP-AI/esp32-s3/shenxuan/xiaozhi-esp32-saibo/xiaozhi-esp32/firmware/doit/MZ33-JJYX-S3-7014/assets 找到同型号资源。来源工程的打包脚本和 mmap 读取实现与当前项目逐字节相同；仅复制素材目录，未复制其不同的分区表或改动 CMake 检查。27 个文件共 7,347,267 字节，恢复后逐文件 SHA-256 一致，且首页引用的 23 个唯一 GIF/VPG 文件均存在。实际资源打包已生成 build/doit_assets.bin，包含 27 个条目，填充至 10,485,760 字节，符合当前 10M 分区。

资源仍缺 SYS/poweron.vpg；源码显示启动页将显示 system err: 0001 并在约 3 秒后跳转首页。该问题不阻塞资源打包，但尚未实机验证。未用旧模拟器动画或其他文件冒充开机动画。素材继续受原 .gitignore 规则忽略，新环境需单独同步。


### 最终构建结果

2026-11-10，在当前 ESP-IDF 5.5.2 / ESP32-S3 / 16MB Flash / PCM 音频配置下，idf.py reconfigure 和最终 idf.py build 均返回 0。后续编译中还修正了 Opus 条件声明（见 KN-002）及 zw_sdcard.c 引用的 TinyUSB 旧头文件；安装的 esp_tinyusb 3.0.0 在 CHANGELOG 中声明已删除 tusb_msc_storage.h，而代码使用的 MSC 类型和创建函数仍由 tinyusb_msc.h 提供，因此只更新 include，未迁移 USB 行为。最终生成 build/xiaozhi.bin 和 build/doit_assets.bin，应用大小 0x4432f0，0x4f0000 应用分区剩余约 14%。烧录参数已包含 0x510000 的 doit_assets.bin；未执行烧录或实机验证。编译仍有已有警告，不把构建成功表述为实机功能全部正常。

## KN-002：条件编译中的 C++ 虚函数声明必须保持一致

状态：当前 PCM 配置完整构建通过，未验证硬件 Opus 配置

<!-- work-note {"id": "KN-002", "kind": "knowledge", "sources": ["main/audio/codecs/vb_audio_codec.h", "main/audio/codecs/vb_audio_codec.cc", "main/audio/audio_codec.h", "firmware/doit/MZ33-JJYX-S3-7014/sdkconfig.defaults.board"]} -->

### 前置概念与问题机制

C++ 的 override 要求派生类方法准确覆盖基类中的虚函数，包含参数类型、const 等签名。预处理器先按配置宏删去代码，编译器只检查预处理后的类定义。即使两个方法名称相同，vector<int16_t> 与 vector<uint8_t> 也是不同签名，PCM 输入接口不能满足 Opus 输入接口的 override。

本项目音频编解码器提供 PCM（采样数据）通道，还可选择硬件 Opus（压缩语音）编码通道。当前板级配置关闭 CONFIG_USE_AUDIO_CODEC_ENCODE_OPUS，基类的字节 Read 和 Opus InputData 声明被宏移除，派生类 .cc 中的对应实现也被移除，但派生类头文件原先仍声明 override，导致编译报 does not override。

### 修复与最小示例

实际修改仅在 vb_audio_codec.h 中用 CONFIG_USE_AUDIO_CODEC_ENCODE_OPUS 包住两个 Opus 专用声明，与基类和 .cc 已有条件一致，保留 PCM Read/Write。没有为了编译通过改变板级音频模式。

以下是脱离项目的示意，适用于所有可选驱动接口：

```cpp
class Base {
public:
#ifdef ENABLE_PACKETS
    virtual bool ReceivePacket() = 0;
#endif
};
class Device : public Base {
public:
#ifdef ENABLE_PACKETS
    bool ReceivePacket() override;
#endif
};
#ifdef ENABLE_PACKETS
bool Device::ReceivePacket() { return true; }
#endif
```

### 方案与验证边界

只删除 override 会掩盖接口不一致，无法保证通过基类指针进行正确的动态分派；只给 .cc 加宏也不影响头文件中的类声明，编译错误仍会出现。应同时检查基类声明、派生类声明和实现的生效条件。

本轮由 AI 根据实际构建日志定位和修改；用户报告了相同错误。源码核对确认三处条件一致，当前关闭硬件 Opus 编码的完整构建已通过，idf.py build 返回 0，并成功生成 xiaozhi.bin。未验证开启硬件 Opus 的配置，也未验证实机音频。

### 解释性自测

- 为什么“源码里有基类函数”仍报不覆盖？预处理器可能已按配置移除它，需要检查实际宏，而非仅搜索函数名。
- 为什么不直接打开硬件 Opus 配置？这会改变设备音频处理模式，无法保证匹配硬件协议；修正接口声明条件才能保持当前 PCM 行为。
- 如何验证修复？编译原来失败的配置，确认该目标通过；若要声称两种模式都支持，还必须分别编译和验证两种配置。

## KN-003：VB 上行音频的 Opus 透传与 PCM 编码职责

状态：已核对当前源码与配置，未抓取 VB 实际音频帧

<!-- work-note {"id": "KN-003", "kind": "knowledge", "sources": ["main/audio/audio_service.cc", "main/audio/audio_service.h", "main/audio/codecs/vb_audio_codec.cc", "main/audio/audio_codec.h", "components/vb_adapter/vb_audio.c", "firmware/doit/MZ33-JJYX-S3-7014/sdkconfig.defaults.board", "main/audio/processors/no_audio_processor.cc", "components/78__esp-opus-encoder/opus_encoder.cc", "main/audio/audio_codec.cc", "main/application.cc", "components/vb_adapter/Kconfig"]} -->

### 前置概念与结论

PCM 是音频采样值，Opus 是压缩音频格式。设备把麦克风录音发给服务器称为上行，播放服务器回复称为下行。CONFIG_USE_AUDIO_CODEC_ENCODE_OPUS 决定 ESP32 上行输入路径是否假定外部音频模块已经完成 Opus 编码。

设为 y 时，当前 vbAudioCodec 用字节形式读取 VB 音频，音频服务不创建软件 Opus 编码器，将读取结果直接放入网络发送队列；外部 VB 必须实际输出符合服务器参数的 Opus 帧。关闭时，驱动将 VB 字节解释为 int16_t PCM，音频服务经过 PCM 处理链，再由 ESP32 的软件 Opus 编码器生成上传数据。关闭该配置仍然会向服务器发送 Opus。

### 职责与路径

```mermaid
flowchart LR
    V[VB 输出音频] --> C{ENCODE_OPUS 配置}
    C -->|y：要求 VB 已输出 Opus| B[ESP32 按字节读取]
    B --> Q[上行发送队列]
    C -->|关闭：要求 VB 输出 PCM| P[ESP32 按 int16_t 读取]
    P --> A[PCM 处理链]
    A --> E[ESP32 软件 Opus 编码]
    E --> Q
    Q --> S[服务器]
```

该图表示当前 ESP32 代码期望的数据流，不能证明 VB 芯片的固件实际输出了哪种格式。vb_audio_read 只是从环形缓冲区复制一条接收数据；vb_audio_enable_input 只改本地接收开关。已检查的构造、初始化和宏分支中没有随该配置下发 Opus/PCM 格式切换命令，因此修改配置不会自动改变 VB 固件行为。

### 适用场景与脱离项目的示例

例如外部语音模块固定输出 PCM，主控应读取 PCM 并自行编码；如果模块固定输出完整 Opus 包，主控可以直接转发。决定配置的依据是模块固件协议、采样率、帧时长和包边界，而不是能否消除编译错误。编码透传减少主控软件编码职责，但需要数据格式和帧参数完全一致。

播放端由独立的 CONFIG_USE_AUDIO_CODEC_DECODE_OPUS 控制；上行开关不决定扬声器播放格式，也不是整个 VB 模块的总开关。当前源码明确禁止 ENCODE_OPUS 与 ESP32 的 CONFIG_USE_WAKE_WORD_DETECT 或 CONFIG_USE_AUDIO_PROCESSOR 同时启用；这一限制不代表 VB 自身不能提供唤醒能力。

### 当前实现边界与排查

本次读取时 sdkconfig 和 build/config/sdkconfig.h 均已启用 ENCODE_OPUS，而板级 defaults 仍为 n；这是当前配置快照，不将其等同于上一轮构建或实机验证。未修改配置、未重新构建、未抓取 VB 数据。

vbAudioCodec 的 Opus InputData 当前固定 resize(40)，成功读取后不按实际返回长度缩小 vector。底层接收包大于 40 字节时会报告 size is too small 并丢弃该包，小于 40 字节时上传 payload 仍保留 40 字节长度。因此不能把任意 Opus 包都视为兼容：实际包长必须核对，变长包需要改进长度处理。音频服务还将上传包标记为 16kHz、60ms；40 字节是当前缓冲实现，不代表 40ms，也不是所有 Opus 帧的固定长度。VB 实际帧时长和编码参数仍待核实。

### 解释性自测

- 关闭开关后云端收到 PCM 吗？仍收到 Opus，区别在于 Opus 编码由 ESP32 软件完成。
- 打开后 VB 会自动改成 Opus 吗？检查到的路径没有对应格式切换命令；该配置表达主控预期，必须与 VB 固件协议匹配。
- 为什么编译成功仍可能无法识别语音？编译不会检查真实串口 payload 的编码、长度、采样率或帧时长；应核对 VB 协议并抓取接收包验证。


### PCM 接收的具体处理与当前缺口

在关闭 ENCODE_OPUS 且保持 USE_AUDIO_PROCESSOR 关闭的条件下，当前 VB 驱动声明 16kHz、单声道输入，每个 PCM 采样为 int16_t。音频输入任务按 NoAudioProcessor::GetFeedSize 请求 60ms，即 960 个采样、1920 字节。VB 字节从接收环形缓冲区复制到 PCM vector；NoAudioProcessor 单声道路径直接回调，不做降噪、AEC 或拼帧；回调将数据送入 audio_encode_queue_。OpusCodecTask 使用 Encode(pcm, packet.payload) 同步重载把一帧编码为 Opus，再交由 application 的协议发送逻辑上传。

正常输入假设是这些采样确实对应 16kHz、16 位、单声道音频，并且交付给编码器的每帧有 960 个有效采样。驱动硬编码的采样率声明不能证明 VB 的真实采样率。当前实际 sdkconfig 仍开启 ENCODE_OPUS；这里只解释关闭后的源码分支，没有修改配置或运行 PCM 实机测试。

代码检查还发现 PCM 分包场景的缺口：vb_audio_read 每次只读取一个环形缓冲项，vbAudioCodec::Read 将字节数除以 2 返回，AudioCodec::InputData 却只判断是否大于 0，不根据实际数量缩小 vector，也不继续凑齐一帧。新创建的 vector 剩余部分为零，因此如果 VB 每包只有 20ms 的 PCM，当前链路会把短包加尾部零当作 60ms，不能声称会自动合并三个包。调用的同步 Encode 重载只检查 vector 长度是否等于帧长，无法识别尾部无效采样；另一个可缓存拼帧的回调重载并未被该链路调用。

当前 VB_AUDIO_INPUT_FRAME_LEN=40，接收环形缓冲区仅按 40×30=1200 字节申请且为 NOSPLIT，无法容纳单个 1920 字节 PCM 包。可靠使用 PCM 时需要按实际 VB 协议调整接收缓冲，并在送编码器前按实际有效采样数累计、切分完整帧；这些属于后续拟定修复，本次仅分析，未修改产品代码。

### 格式不匹配：关闭宏却收到 Opus

当前读取路径没有探测输入编码的步骤。关闭 ENCODE_OPUS 后若 VB 实际发送 Opus，字节仍被复制进 int16_t PCM vector，每两个字节按一个采样解释，然后交给软件 Opus 编码器。代码不会先解码原始 Opus，也不会自动改走透传分支。最终可能生成格式有效的新 Opus 包，但其中的音频采样来自对压缩字节的错误解释，因此推断会导致语音内容错误、噪声或静音，不能根据服务端成功解码断言音频正确。

例如收到 40 字节 Opus 时，PCM 读取函数将其返回为 20 个采样；当前上层未收缩预先申请的 960 个采样向量，剩余零值也会被编码。该例解释源码行为，未实机复现。应让 VB 固件输出格式与 ESP32 配置匹配：VB 输出完整 Opus 包时使用上行透传分支，并核对长度和帧参数；若要保持 PCM 分支，则需 VB 输出真实 PCM，或另行实现 Opus 解码、PCM 处理、重新编码的完整路径。


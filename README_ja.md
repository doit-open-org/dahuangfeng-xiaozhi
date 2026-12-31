# バンブルビー ESP32-S3 スマートスピーカー

[中文](README.md) | [English](README_en.md) | **日本語**

バンブルビーは、[Xiaozhi ESP32](https://github.com/78/xiaozhi-esp32) をベースに、[MZ33-JJYX-S3-7014](firmware/doit/MZ33-JJYX-S3-7014) 基板を搭載したタッチパネル付き AI スピーカーです。7014 が音声入力とウェイクワードの検出を、ESP32-S3 が Wi-Fi 接続と画面操作を担当します。Wi-Fi に接続して呼びかけると、AI と会話できます。音声の聞き取り中や応答を考えている間は、画面の表情が変わります。

## ブランチと音声プロトコルの選び方

接続先に合わせてブランチを選び、ネットワーク環境に応じて通信方式を決めます。Xiaozhi のサービスや MCP による音楽操作を使う場合は、この `main` ブランチを使用します。API キーで OpenAI Live に直接接続する場合は [`openai` ブランチ](https://github.com/doit-open-org/dahuangfeng-xiaozhi/blob/openai/README_ja.md) に切り替えてください。

| サービスとブランチ | 音声プロトコル | 通信方式 | ビルド設定 |
| --- | --- | --- | --- |
| Xiaozhi · `main` | [MQTT + UDP](docs/mqtt-udp.md) | 制御メッセージは MQTT、双方向の音声は UDP で送受信します | [`build.cfg`](firmware/doit/MZ33-JJYX-S3-7014/build.cfg) |
| Xiaozhi · `main` | [WebSocket](docs/websocket.md) | JSON の制御メッセージとバイナリ音声を同じ接続で送受信します | `build.cfg` |
| OpenAI Live · `openai` | WebRTC（初期値） | HTTPS でセッションを確立します。WebRTC の音声通信には UDP が必要です | [`live.cfg` 設定ガイド](https://github.com/doit-open-org/dahuangfeng-xiaozhi/blob/openai/README_ja.md) |
| OpenAI Live · `openai` | WebSocket (WSS) | イベントと音声を 1 本の TLS 接続で送受信します。UDP が制限された環境に適しています | `live.cfg` |

両サービスでは WebSocket のメッセージ形式が異なります。OpenAI に直接接続するにはブランチを切り替え、Live 版を書き込んでください。Xiaozhi の WebSocket URL を変更するだけでは接続できません。[MCP](docs/mcp-usage.md) はデバイスのツールを呼び出すために使い、音声は選択したプロトコルで送受信します。

[ファームウェアのビルド](#ファームウェアのビルド) · [ボタン操作](#ボタン操作) · [ハードウェアとファームウェア](#ハードウェアとファームウェア) · [お問い合わせ](#お問い合わせ)

![音声処理を7014、通信とタッチ操作をESP32-S3が担当するバンブルビーの本体と構成図](docs/intro.png)

スマートフォンの音楽を Bluetooth で再生したり、microSD（TF）カードの曲を直接再生したりできます。音源の切り替え、曲の検索、曲送りに対応した MCP ツールも利用できます。対応する AI サービスに接続したら、「TF カードに切り替えて」「次の曲をかけて」と話しかけてみてください。

## ボタン操作

| 操作 | ホーム画面 | 音楽画面 |
| --- | --- | --- |
| 電源ボタンを押す | 会話を開始・終了する。音量バーの表示中は、最初の操作でバーを閉じる | 再生・一時停止 |
| モードボタンを押す | 音楽画面を開く | 再生を一時停止してホーム画面に戻る |
| モードボタンを 2 回押す | — | Bluetooth と TF カードを切り替える |
| ＋ / − を押す | 音量を上げる / 下げる | 音量を上げる / 下げる |
| ＋ / − を長押しする | — | 前の曲 / 次の曲 |

## ハードウェアとファームウェア

| 項目 | 仕様 |
| --- | --- |
| マイコンとメモリ | ESP32-S3、16 MB フラッシュメモリ、PSRAM 有効 |
| 画面とタッチ操作 | 360 × 360 LCD、JD9855 ディスプレイドライバー、CST816D タッチコントローラー |
| 音声 | 7014 と ESP32-S3 は UART で通信します。[VB ドライバー](main/audio/codecs/vb_audio_codec.cc) の入出力はともに 16 kHz です |
| リソース領域 | [パーティションテーブル](firmware/doit/MZ33-JJYX-S3-7014/16m_mz33.csv) で `doit_assets` に 10 MiB を割り当て |

開発時は、[ピン配置](firmware/doit/MZ33-JJYX-S3-7014/config.h)、[基板の初期設定](firmware/doit/MZ33-JJYX-S3-7014/sdkconfig.defaults.board)、[基板の初期化とボタン処理](firmware/doit/MZ33-JJYX-S3-7014/mz33_s3_701.cc) を参照してください。ビルド時に[同梱のリソース](firmware/doit/MZ33-JJYX-S3-7014/assets/SYS) から `doit_assets.bin` が生成されます。

## ファームウェアのビルド

ESP-IDF 5.5.4 の環境を有効にしてから、プロジェクトのルートディレクトリで次のコマンドを実行します。

```bash
idf.py @firmware/doit/MZ33-JJYX-S3-7014/build.cfg build
```

### Xiaozhi のプロトコル選択

初期設定では、[ファームウェア](main/application.cc) が OTA サービスから受け取った設定に従って接続方式を選びます。両方の設定がある場合は MQTT + UDP を優先し、WebSocket の設定だけがある場合は WebSocket を使います。どちらもない場合は MQTT を試みますが、接続には有効なサービス設定が必要です。

Xiaozhi 互換の WebSocket サーバーに接続先を固定する場合は、次のコマンドを実行します。

```bash
idf.py @firmware/doit/MZ33-JJYX-S3-7014/build.cfg menuconfig
```

**Xiaozhi Assistant** で **Force Fixed Websocket** を有効にし、**Websocket URL** と **Websocket Access Token** を設定します。保存後、データ通信対応の USB ケーブルで接続し、次のコマンドでビルド、書き込み、シリアルモニターの起動を行います。

```bash
idf.py @firmware/doit/MZ33-JJYX-S3-7014/build.cfg build flash monitor
```

### 設定ファイルとビルド成果物

ルートディレクトリに `sdkconfig` がない場合、ESP-IDF はプロジェクト、ESP32-S3、MZ33 の順にデフォルト設定を読み込み、`sdkconfig` を自動生成してファームウェアをビルドします。既存の `sdkconfig` がある場合は、その設定が優先されます。基板のデフォルト設定に戻すには、既存の `sdkconfig` を別名に変更してバックアップを残し、上記のコマンドを実行してください。

`sdkconfig` と `build/` ディレクトリがない状態からビルドし、生成された `sdkconfig` がリポジトリ内のファイルとバイト単位で一致することを確認しました。ビルドで生成された `build/xiaozhi.bin` と `build/doit_assets.bin` の実機での動作は未確認です。

## お問い合わせ

技術的なご質問やハードウェアのカスタマイズ、業務提携については、お気軽にお問い合わせください。

- メール [lihonggang@doit.am](mailto:lihonggang@doit.am)
- 製品のご購入
  1. [DOIT](https://www.doiting.com/product/ai-speaker)
  2. [淘宝（Taobao）](https://item.taobao.com/item.htm?abbucket=0&id=1106259343032)

WeChat でのお問い合わせは、以下の QR コードを読み取ってください。

![WeChat 連絡先の QR コード](docs/wechat_qrcode.jpg)

ESP32、AI ハードウェア、組み込みシステム開発に関する情報交換も歓迎します。

## Xiaozhi ESP32 の参考資料

以下は開発元のプロジェクトや他の基板に関する資料です。バンブルビーの仕様と設定は上の表を参照してください。

<details>
<summary>開発元のプロジェクト概要、対応基板、開発ガイドを表示</summary>

## 動画

👉 [人間：AIにカメラを装着 vs AI：その場で飼い主が3日間髪を洗っていないことを発見【bilibili】](https://www.bilibili.com/video/BV1bpjgzKEhd/)

👉 [手作りでAIガールフレンドを作る、初心者入門チュートリアル【bilibili】](https://www.bilibili.com/video/BV1XnmFYLEJN/)

## イントロダクション

これはエビ兄さんがオープンソースで公開しているESP32プロジェクトで、MITライセンスのもと、誰でも無料で、商用利用も可能です。

このプロジェクトを通じて、AIハードウェア開発を理解し、急速に進化する大規模言語モデルを実際のハードウェアデバイスに応用できるようになることを目指しています。

ご意見やご提案があれば、いつでもIssueを提出するか、QQグループ：1011329060 にご参加ください。

### MCPであらゆるものを制御

シャオジーAIチャットボットは音声インタラクションの入口として、Qwen / DeepSeekなどの大規模モデルのAI能力を活用し、MCPプロトコルを通じてマルチエンド制御を実現します。

![MCPであらゆるものを制御](docs/mcp-based-graph.jpg)

### 実装済み機能

- Wi-Fi / ML307 Cat.1 4G
- オフライン音声ウェイクアップ [ESP-SR](https://github.com/espressif/esp-sr)
- 2種類の通信プロトコルに対応（[Websocket](docs/websocket.md) または MQTT+UDP）
- OPUSオーディオコーデックを採用
- ストリーミングASR + LLM + TTSアーキテクチャに基づく音声インタラクション
- 話者認識、現在話している人を識別 [3D Speaker](https://github.com/modelscope/3D-Speaker)
- OLED / LCDディスプレイ、表情表示対応
- バッテリー表示と電源管理
- 多言語対応（中国語、英語、日本語）
- ESP32-C3、ESP32-S3、ESP32-P4チッププラットフォーム対応
- デバイス側MCPによるデバイス制御（音量・明るさ調整、アクション制御など）
- クラウド側MCPで大規模モデル能力を拡張（スマートホーム制御、PCデスクトップ操作、知識検索、メール送受信など）

## ハードウェア

### ブレッドボード手作り実践

Feishuドキュメントチュートリアルをご覧ください：

👉 [「シャオジーAIチャットボット百科事典」](https://ccnphfhqs21z.feishu.cn/wiki/F5krwD16viZoF0kKkvDcrZNYnhb?from=from_copylink)

ブレッドボードのデモ：

![ブレッドボードデモ](docs/v1/wiring2.jpg)

### 70種類以上のオープンソースハードウェアに対応（一部のみ表示）

- <a href="https://oshwhub.com/li-chuang-kai-fa-ban/li-chuang-shi-zhan-pai-esp32-s3-kai-fa-ban" target="_blank" title="立創・実戦派 ESP32-S3 開発ボード">立創・実戦派 ESP32-S3 開発ボード</a>
- <a href="https://github.com/espressif/esp-box" target="_blank" title="楽鑫 ESP32-S3-BOX3">楽鑫 ESP32-S3-BOX3</a>
- <a href="https://docs.m5stack.com/zh_CN/core/CoreS3" target="_blank" title="M5Stack CoreS3">M5Stack CoreS3</a>
- <a href="https://docs.m5stack.com/en/atom/Atomic%20Echo%20Base" target="_blank" title="AtomS3R + Echo Base">M5Stack AtomS3R + Echo Base</a>
- <a href="https://gf.bilibili.com/item/detail/1108782064" target="_blank" title="マジックボタン2.4">マジックボタン2.4</a>
- <a href="https://www.waveshare.net/shop/ESP32-S3-Touch-AMOLED-1.8.htm" target="_blank" title="微雪電子 ESP32-S3-Touch-AMOLED-1.8">微雪電子 ESP32-S3-Touch-AMOLED-1.8</a>
- <a href="https://github.com/Xinyuan-LilyGO/T-Circle-S3" target="_blank" title="LILYGO T-Circle-S3">LILYGO T-Circle-S3</a>
- <a href="https://oshwhub.com/tenclass01/xmini_c3" target="_blank" title="エビ兄さん Mini C3">エビ兄さん Mini C3</a>
- <a href="https://oshwhub.com/movecall/cuican-ai-pendant-lights-up-y" target="_blank" title="Movecall CuiCan ESP32S3">CuiCan AIペンダント</a>
- <a href="https://github.com/WMnologo/xingzhi-ai" target="_blank" title="無名科技Nologo-星智-1.54">無名科技Nologo-星智-1.54TFT</a>
- <a href="https://www.seeedstudio.com/SenseCAP-Watcher-W1-A-p-5979.html" target="_blank" title="SenseCAP Watcher">SenseCAP Watcher</a>
- <a href="https://www.bilibili.com/video/BV1BHJtz6E2S/" target="_blank" title="ESP-HI 超低コストロボット犬">ESP-HI 超低コストロボット犬</a>

<div style="display: flex; justify-content: space-between;">
  <a href="docs/v1/lichuang-s3.jpg" target="_blank" title="立創・実戦派 ESP32-S3 開発ボード">
    <img src="docs/v1/lichuang-s3.jpg" width="240" />
  </a>
  <a href="docs/v1/espbox3.jpg" target="_blank" title="楽鑫 ESP32-S3-BOX3">
    <img src="docs/v1/espbox3.jpg" width="240" />
  </a>
  <a href="docs/v1/m5cores3.jpg" target="_blank" title="M5Stack CoreS3">
    <img src="docs/v1/m5cores3.jpg" width="240" />
  </a>
  <a href="docs/v1/atoms3r.jpg" target="_blank" title="AtomS3R + Echo Base">
    <img src="docs/v1/atoms3r.jpg" width="240" />
  </a>
  <a href="docs/v1/magiclick.jpg" target="_blank" title="マジックボタン2.4">
    <img src="docs/v1/magiclick.jpg" width="240" />
  </a>
  <a href="docs/v1/waveshare.jpg" target="_blank" title="微雪電子 ESP32-S3-Touch-AMOLED-1.8">
    <img src="docs/v1/waveshare.jpg" width="240" />
  </a>
  <a href="docs/v1/lilygo-t-circle-s3.jpg" target="_blank" title="LILYGO T-Circle-S3">
    <img src="docs/v1/lilygo-t-circle-s3.jpg" width="240" />
  </a>
  <a href="docs/v1/xmini-c3.jpg" target="_blank" title="エビ兄さん Mini C3">
    <img src="docs/v1/xmini-c3.jpg" width="240" />
  </a>
  <a href="docs/v1/movecall-cuican-esp32s3.jpg" target="_blank" title="CuiCan">
    <img src="docs/v1/movecall-cuican-esp32s3.jpg" width="240" />
  </a>
  <a href="docs/v1/wmnologo_xingzhi_1.54.jpg" target="_blank" title="無名科技Nologo-星智-1.54">
    <img src="docs/v1/wmnologo_xingzhi_1.54.jpg" width="240" />
  </a>
  <a href="docs/v1/sensecap_watcher.jpg" target="_blank" title="SenseCAP Watcher">
    <img src="docs/v1/sensecap_watcher.jpg" width="240" />
  </a>
  <a href="docs/v1/esp-hi.jpg" target="_blank" title="ESP-HI 超低コストロボット犬">
    <img src="docs/v1/esp-hi.jpg" width="240" />
  </a>
</div>

## ソフトウェア

### ファームウェア書き込み

初心者の方は、まず開発環境を構築せずに書き込み可能なファームウェアを使用することをおすすめします。

ファームウェアはデフォルトで公式 [xiaozhi.me](https://xiaozhi.me) サーバーに接続します。個人ユーザーはアカウント登録でQwenリアルタイムモデルを無料で利用できます。

👉 [初心者向けファームウェア書き込みガイド](https://ccnphfhqs21z.feishu.cn/wiki/Zpz4wXBtdimBrLk25WdcXzxcnNS)

### 開発環境

- Cursor または VSCode
- ESP-IDFプラグインをインストールし、SDKバージョン5.4以上を選択
- LinuxはWindowsよりも優れており、コンパイルが速く、ドライバの問題も少ない
- 本プロジェクトはGoogle C++コードスタイルを採用、コード提出時は準拠を確認してください

### 開発者ドキュメント

- [カスタム開発ボードガイド](main/boards/README.md) - シャオジーAI用のカスタム開発ボード作成方法
- [MCPプロトコルIoT制御使用法](docs/mcp-usage.md) - MCPプロトコルでIoTデバイスを制御する方法
- [MCPプロトコルインタラクションフロー](docs/mcp-protocol.md) - デバイス側MCPプロトコルの実装方法
- [詳細なWebSocket通信プロトコルドキュメント](docs/websocket.md)

## 大規模モデル設定

すでにシャオジーAIチャットボットデバイスをお持ちで、公式サーバーに接続済みの場合は、[xiaozhi.me](https://xiaozhi.me) コンソールで設定できます。

👉 [バックエンド操作ビデオチュートリアル（旧インターフェース）](https://www.bilibili.com/video/BV1jUCUY2EKM/)

## 関連オープンソースプロジェクト

個人PCでサーバーをデプロイする場合は、以下のオープンソースプロジェクトを参照してください：

- [xinnan-tech/xiaozhi-esp32-server](https://github.com/xinnan-tech/xiaozhi-esp32-server) Pythonサーバー
- [joey-zhou/xiaozhi-esp32-server-java](https://github.com/joey-zhou/xiaozhi-esp32-server-java) Javaサーバー
- [AnimeAIChat/xiaozhi-server-go](https://github.com/AnimeAIChat/xiaozhi-server-go) Golangサーバー

シャオジー通信プロトコルを利用した他のクライアントプロジェクト：

- [huangjunsen0406/py-xiaozhi](https://github.com/huangjunsen0406/py-xiaozhi) Pythonクライアント
- [TOM88812/xiaozhi-android-client](https://github.com/TOM88812/xiaozhi-android-client) Androidクライアント

## スター履歴

<a href="https://star-history.com/#78/xiaozhi-esp32&Date">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=78/xiaozhi-esp32&type=Date&theme=dark" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=78/xiaozhi-esp32&type=Date" />
   <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=78/xiaozhi-esp32&type=Date" />
 </picture>
</a>

</details>

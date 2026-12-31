# バンブルビー ESP32-S3 · OpenAI Live 音声対話スピーカー

[中文](README.md) | [English](README_en.md) | **日本語**

`openai` ブランチは [MZ33-JJYX-S3-7014](firmware/doit/MZ33-JJYX-S3-7014) 向けです。Wi-Fi 経由で OpenAI Live に直接接続し、WebRTC または WebSocket で音声対話ができます。ホーム画面には自分の発言とアシスタントの回答がリアルタイムで表示されます。中継サーバーの構築は不要です。

![音声処理を7014、通信とタッチ操作をESP32-S3が担当するバンブルビーの本体と構成図](docs/intro.png)

## 初回のビルドと書き込み

**`idf.py` を実行するときは毎回 [`live.cfg`](firmware/doit/MZ33-JJYX-S3-7014/live.cfg) を指定してください。** `build.cfg` は Xiaozhi 版用です。Live 版では Xiaozhi のアクティベーション、起動時の OTA 更新確認、MCP ツールの登録を省略します。Bluetooth と TF カードの音楽再生は本体のボタンで操作できます。

### 1. 依存関係の準備

Git をインストールし、ESP-IDF 5.5.4 の環境を有効にします。下表のモデルを利用できるプロジェクトの API キーを用意し、リポジトリのルートで次のコマンドを実行します。どちらの接続方式でも準備スクリプトが必要です。指定バージョンの SDK と依存ファイルが `.live/` にダウンロードされます。

```bash
python scripts/prepare_live.py
idf.py @firmware/doit/MZ33-JJYX-S3-7014/live.cfg menuconfig
```

### 2. 接続設定

**Xiaozhi Assistant** メニューで次の 3 項目を設定し、保存して終了します。

| 項目 | 設定内容 |
| --- | --- |
| OpenAI Live Transport | 初期値は WebRTC。UDP が制限されている場合は WebSocket (WSS) を試してください |
| OpenAI Base URL | 初期値は `https://api.openai.com/v1`。独自のゲートウェイでもバージョンを含む HTTPS URL を指定します |
| OpenAI API Key | `Bearer ` や空白を付けずにキーだけを入力します |

**個人の開発・検証用です。** 端末は設定した接続先にキーを送信します。信頼できるサービスの URL と、そのサービスが発行したキーを使用してください。キーは `sdkconfig.live` に平文で保存され、`sdkconfig.live.old` にも残る場合があります。ファームウェアにも埋め込まれるため、これらの設定ファイル、`build-live/`、ファームウェア、フラッシュのバックアップを共有しないでください。

### 表示言語

**Xiaozhi Assistant → Default Language** で **English**（`CONFIG_LANGUAGE_EN_US=y`）または **Chinese**（`CONFIG_LANGUAGE_ZH_CN=y`）を選び、保存して再ビルドし、書き込んでください。端末の画面表示とローカルの案内に反映されます。会話の字幕にはサービスから届いた原文を表示します。

各言語の文言は `main/assets/locales/<言語コード>/language.json` の `strings` にまとめています。メニューにある言語の翻訳を追加するには、[英語](main/assets/locales/en-US/language.json)と[中国語](main/assets/locales/zh-CN/language.json)を参考に同じキーを使い、`%d` や `%u` などの書式指定子と順序を維持してください。未翻訳の項目は英語で表示されます。ビルド時に C の画面と C++ のアプリで共通のヘッダーを生成するため、画面のコードを変更する必要はありません。新しい文字を使う場合はフォントの対応範囲も確認してください。

### 3. ビルド、書き込み、シリアルモニター

データ通信対応の USB ケーブルでスピーカーを接続し、リポジトリのルートで次のコマンドを実行します。シリアルモニターは `Ctrl+]` で終了できます。

```bash
idf.py @firmware/doit/MZ33-JJYX-S3-7014/live.cfg build flash monitor
```

ビルドだけを行う場合は次のコマンドを実行します。

```bash
idf.py @firmware/doit/MZ33-JJYX-S3-7014/live.cfg build
```

### 4. 会話の開始

1. 初回の Wi-Fi 設定では、画面に表示されたアクセスポイントにスマートフォンで接続します。案内に従って設定ページを開き、自宅の Wi-Fi を選んでパスワードを入力します。
2. ホーム画面で電源ボタンを押すか、ウェイクワードを発声します。**Live** と表示されてから話しかけてください。
3. 画面下部には直近の発話者の字幕が表示され、長い文はスクロールします。発話が重なった場合は、最後に文字起こしが届いた方の字幕に切り替わります。
4. 電源ボタンをもう一度押すと終了します。**セッション中はマイクの音声が継続的に送信され、API 利用料が発生する場合があります。**

## 接続方式と音声設定

どちらの方式でも同じ Base URL を使います。例えば `https://voice.example.com/v1` と入力すると、ファームウェアが自動で `/live/sessions` を追加します。

| 接続方式 | 接続先 | 通信要件 |
| --- | --- | --- |
| [WebRTC](https://github.com/openai/openai-live-esp32) | `POST https://voice.example.com/v1/live/sessions` | HTTPS でセッションを確立します。WebRTC の音声通信には UDP が必要です |
| [WebSocket](https://developers.openai.com/api/docs/guides/voice-websockets?api=live) | `wss://voice.example.com/v1/live/sessions` | イベントと双方向の音声を 1 本の TLS 接続で送受信します。Live 対応のゲートウェイが必要です |

| 設定項目 | 現在の値 |
| --- | --- |
| 音声モデル | `gpt-live-1.2` |
| 質問の委譲先となる Responses モデル | `gpt-6-luna` |
| 音声 | `marin` |
| アシスタントへの指示 | ユーザーの言語で簡潔に答え、必要に応じて質問を委譲する |

接続方式、URL、キーを `menuconfig` で変更したら、保存して再ビルドし、書き込んでください。モデル、音声、指示はコード内で定義しています。WebRTC は [SDK](https://github.com/openai/openai-live-esp32) の音声モデルと音声を使用し、[セッション初期化処理](main/protocols/openai_live.cc) で指示と委譲先のモデルを指定します。WebSocket では [`kLiveStart`](main/protocols/live_ws_events.h) に 4 項目をまとめて定義しています。

## 設定ファイルとトラブルシューティング

[`live.cfg`](firmware/doit/MZ33-JJYX-S3-7014/live.cfg) を使うと、設定はルートの `sdkconfig.live` に保存され、`build-live/xiaozhi.bin` と `build-live/doit_assets.bin` が生成されます。設定ファイルがない場合、ESP-IDF はプロジェクト、チップ、基板、[Live の初期設定](firmware/doit/MZ33-JJYX-S3-7014/sdkconfig.defaults.live) を読み込んで再生成します。既存の設定が優先されます。初期値に戻す場合は `sdkconfig.live` をバックアップして別の場所に移し、再度 `menuconfig` でキーを入力してください。

| 症状 | 確認事項 |
| --- | --- |
| `sdkconfig` や Live メニューが見つからない | コマンドに `@firmware/doit/MZ33-JJYX-S3-7014/live.cfg` を指定し、`sdkconfig.live` を確認します |
| Live コンポーネントが見つからない | ESP-IDF 環境を有効にし、`python scripts/prepare_live.py` を再実行します |
| 接続中のまま進まない | Wi-Fi、キー、モデルの利用権限、Base URL を確認します。WebRTC のシグナリング成功後に通話できない場合は、UDP の制限を確認するか WSS を試します |
| WebSocket のアップグレードに失敗する | Live の WebSocket 接続に対応しているか確認します。Realtime API 専用のゲートウェイでは接続できません |
| 音声は聞こえるが字幕が出ない | ホーム画面に戻り、サービスが `session.input_transcript.delta` と `session.output_transcript.delta` を送信しているか確認します。[音声と字幕の処理](main/audio/README.md)も参照してください |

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
| 音声 | 7014 と ESP32-S3 は UART で通信。VB ドライバーは 16 kHz、Live SDK は 24 kHz のモノラル PCM を使用 |
| リソース領域 | [パーティションテーブル](firmware/doit/MZ33-JJYX-S3-7014/16m_mz33.csv) で `doit_assets` に 10 MiB を割り当て |

開発時は、[ピン配置](firmware/doit/MZ33-JJYX-S3-7014/config.h)、[基板の初期設定](firmware/doit/MZ33-JJYX-S3-7014/sdkconfig.defaults.board)、[基板の初期化とボタン処理](firmware/doit/MZ33-JJYX-S3-7014/mz33_s3_701.cc) を参照してください。ビルド時に[同梱のリソース](firmware/doit/MZ33-JJYX-S3-7014/assets/SYS) から `doit_assets.bin` が生成されます。

## クレジット

本ファームウェアは [Xiaozhi ESP32](https://github.com/78/xiaozhi-esp32) と [OpenAI Live ESP32 SDK](https://github.com/openai/openai-live-esp32) をベースにしています。本プロジェクトは [MIT ライセンス](LICENSE) で公開しています。

## お問い合わせ

技術的なご質問やハードウェアのカスタマイズ、業務提携については、お気軽にお問い合わせください。

- メール [lihonggang@doit.am](mailto:lihonggang@doit.am)
- 製品のご購入
  1. [DOIT](https://www.doiting.com/product/ai-speaker)
  2. [淘宝（Taobao）](https://item.taobao.com/item.htm?abbucket=0&id=1106259343032)

WeChat でのお問い合わせは、以下の QR コードを読み取ってください。

![WeChat 連絡先の QR コード](docs/wechat_qrcode.jpg)

ESP32、AI ハードウェア、組み込みシステム開発に関する情報交換も歓迎します。

<!--
---
id: day140
slug: zodiac-cipher-solvers-desk
title: "Zodiac Cipher Solver's Desk"
subtitle_ja: "古典暗号の解き方を4つの練習で身につけ、実在のゾディアック暗号を読み解くゲーム"
subtitle_en: "Learn classical cipher-breaking in four practice letters, then read the real Zodiac ciphers"
description_ja: "夜の机に届いた手紙を開き、4通の練習で紙の上の変化を追います。事件編ではゾディアック事件の4つの暗号文と当時の資料を見比べ、最後に自分の調査記録を画像で残せます。"
description_en: "Open four practice letters or start with the case files. Watch the paper change as you play, explore the four historical messages and save your own illustrated record."
category_ja:
  - 古典暗号
  - 可視化
category_en:
  - Classical Cryptography
  - Visualization
difficulty: 2
tags:
  - zodiac-ciphers
  - history
  - classical-cryptography
  - interactive-story
  - visualization
repo_url: "https://github.com/ipusiron/zodiac-cipher-solvers-desk"
demo_url: "https://ipusiron.github.io/zodiac-cipher-solvers-desk/"
hub: true
---
-->

[English](README.en.md) · 日本語

# Zodiac Cipher Solver's Desk - ゾディアック暗号解読机

![GitHub Repo stars](https://img.shields.io/github/stars/ipusiron/zodiac-cipher-solvers-desk?style=social)
![GitHub forks](https://img.shields.io/github/forks/ipusiron/zodiac-cipher-solvers-desk?style=social)
![GitHub last commit](https://img.shields.io/github/last-commit/ipusiron/zodiac-cipher-solvers-desk)
![GitHub license](https://img.shields.io/github/license/ipusiron/zodiac-cipher-solvers-desk)
[![GitHub Pages](https://img.shields.io/badge/demo-GitHub%20Pages-blue?logo=github)](https://ipusiron.github.io/zodiac-cipher-solvers-desk/?lang=ja)

**Day140 - 生成AIで作るセキュリティツール200**

ランプの灯りの下で、最初の封筒「海からの便り」を開きます。差出人が書き添えたメモと、机の上の手紙を見比べてみてください。

「ゾディアック暗号解読机」は、1969年から1970年にかけて新聞社に届いた4通の暗号文をたどるゲームです。そのうちの1通、Z340が読めるまでに51年かかりました。最終章では、2020年に発表された解読結果を、手紙の上で1文字ずつ追います。

4つの練習で、転置・換字・同音換字と、その組み合わせを1段ずつ試してから、実在の暗号に向かいます。

## 🌐 デモページ

[日本語で遊ぶ](https://ipusiron.github.io/zodiac-cipher-solvers-desk/?lang=ja)　·　[Play in English](https://ipusiron.github.io/zodiac-cipher-solvers-desk/?lang=en)

登録は不要です。音を出せない場所では、表紙の［音なしで始める］を選べます。机の時計は物語の時刻を示します。制限時間はありません。

**実在の事件を扱います。** 手紙には死亡や暴力に関する記述があります。事件編の入口や［設定］で、1通目と最終章を要旨に切り替えられます。要旨でも短い英語の表現は一部残り、Z13とZ32の原紙の画像はそのまま表示されます。被害者の名前や写真は掲載していません。

## 📸 スクリーンショット

![夜の机。左には差出人のメモと使い魔のミジンコ、右には「SEA」の3文字を使った2つの図が並ぶ](assets/ja/desk.png)

練習1「海からの便り」。同じ3文字が、左右の図でどう変わったかを見比べるところから始まります。

[表紙](assets/ja/cover.png)　·　[スマートフォンでの開始画面](assets/ja/mobile.png)　·　[事件編の入口](assets/ja/case.png)

## ✨ 学べること

4つの練習で古典暗号の解き方を1段ずつ試し、事件編と最終章で実在の暗号に向かいます。答えの数値は先に明かしません。

| 章 | 学ぶこと |
|---|---|
| 練習1「海からの便り」 | 転置：隣どうしの組がくり返す数から、文字を並べ替えた間隔を見つける |
| 練習2「灯台からの返事」 | 換字：記号を数えて多い英字を予想し、語を当てはめて確かめる |
| 練習3「灯台の夜」 | 同音換字：1つの英字に何種類もの記号が使われる暗号を読む |
| 練習4「電信の記録」 | 同音換字と転置の組み合わせ：英字に戻してから、読む順番を見つける |
| 事件編（Z408・Z13・Z32） | 推測した語から読み解く方法と、解けた暗号と解けていない暗号の違い |
| 最終章（Z340） | 51年かかった解読を、くり返しの数のグラフ、区画、例外の直しでたどる |

## 📖 使い方

表紙で音の有無を選ぶと、［どこから始める？］が開きます。名前は空欄のままでも遊べます。

| 入口 | 最初にすること |
|---|---|
| 練習から始める | 「海からの便り」のメモを読んで［手紙を広げる］を押す。紙の上で文字を選ぶところから、操作を覚える |
| 事件編から読む | 実際の手紙に関する注意書きを読み、全文と要旨のどちらで進めるかを決めて［事件の手紙を読む］を押す |

練習に使う「海からの便り」「灯台からの返事」「灯台の夜」「電信の記録」は、このゲームのために書いた架空の手紙です。事件編に登場する4通とは別のものです。

- 章を移るときは、画面上部の題名入りの封筒を選ぶ。直前の画面には［戻る］で戻り、もう一度［進む］でたどる
- 操作に迷ったときは、［ヒント］がある場面で、金色のミジンコに聞く
- 再生画面で文字が出る前に止まったら、紙の下の説明を読んで［再生］を押す。1文字だけ進めるときは［1文字］を使う
- ［設定］の［再生の速さ］は、ゆっくり・ふつう・はやいの3段階。はやいを選んでも、説明を読むための停止は残る

## 🗂️ 4通の手紙と資料箱

「Z」の後ろの数字は、紙に書かれた記号の総数です。同じ記号が3回あれば、3個と数えます。資料箱では、原紙の画像を拡大して見たり、事件年表や当時の報道を参照したりできます。

| 投函日 | 暗号文 | 資料箱や事件編で見られるもの |
|---|---|---|
| 1969年7月31日 | Z408 | 3つの新聞社に分けて送られた3枚の紙 |
| 1969年11月8日 | Z340 | 最終章で読み返す手紙。2020年に解読結果が発表された |
| 1970年4月20日 | Z13 | 「私の名前は」に続く短い暗号文 |
| 1970年6月26日 | Z32 | 地図と一緒に届いた暗号文。ゲームでは自作の略図も表示 |

机の上で押す「調査済」の印は、その手紙を調べた記録です。Z13とZ32には広く認められた解読結果がなく、未解読のままでも印を押せます。

Z408とZ340を読み終えると、記号と文字の組み合わせをまとめた「対応表」を資料箱に入れられます。あとで見直すときは、［資料箱］の［解いた暗号の対応表］から選んでください。

## 🌅 夜明けに残せるもの

最終章の振り返りでは、机での調査を2種類のPNG画像にできます。

| 操作 | 残せるもの |
|---|---|
| 解読記録を画像で保存 | たどった場面や調査の内容を読み返せる、幅1,500ピクセルの記録 |
| 記念の一枚を作る | 手紙の封筒や実際に押した印が並ぶ、横1,200×縦1,500ピクセルのカード。署名や日付、机に向かった時間を見本で確認できる |

［今夜の資料をしまう］を押すと、机の上の紙を片付けるエンディングが始まります。

## 🎯 ユースケース

- 教室で図を見比べる。練習1の「SEA」の図を2人で見て、片方は文字の順番、もう片方は文字の形に注目する。それぞれが気づいた変化を話し合う
- 当時の新聞の見出しを考える。手紙を投函した日、新聞社が報じた日、解読結果が発表された日を区別して、見出しに使う日付を選ぶ
- 展示の説明札を書く。Z408の原紙は3枚ある。3枚で1通と数える理由を、宛先を見ながら短く説明する
- 事実と推測を区別する。Z13やZ32についた「調査済」の印を見て、確認できたことと、まだわからないことを分けて書く
- 授業の導入に使う。練習1と練習2を遊んでから、転置と換字の違いを説明する
- 歴史の調べ学習に使う。投函日、報道の日、解読が発表された年を年表で確かめ、解けた暗号と解けていない暗号を比べる
- 限界。暗号を自動で解く道具ではない。Z13とZ32には広く認められた解読結果がないため、このゲームでも答えは出ない

## 🔒 名前と記録の扱い

名前を残す場合は、［どこから始める？］か［設定］で20文字まで入力できます。本名や連絡先は不要です。名前はエンディングと記念カードに表示され、空欄なら「あなた」と表示されます。カードだけ署名を変えても、机に向かう人の名前は変わりません。

進み具合や名前、設定は、保存を許可したブラウザーのローカルストレージに記録します。資料箱で最後に見た位置はタブを閉じるまで残ります。ゲームが名前や調査記録を外部に送信することはありません。端末やブラウザー、開いたサイトのアドレスが変わると、同じ記録を使えないことがあります。

共有端末では、［設定］の［記録を消して最初から］で名前と進み具合を消せます。音や速さなどの設定と、端末に保存済みの画像は残ります。カードを人に見せる前に、署名と日付を確認してください。

## 🖼️ 画像の出典と権利表示

資料箱で見られる画像7点の出典です。左端のリンクは同梱画像、出典のリンクは各画像の説明ページです。

| 画像 | 宛先または作成者 | 出典 | 米国での権利表示 |
|---|---|---|---|
| [Z408 · 1](archive/z408a.jpg) | Vallejo Times-Herald | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Zodiac_Killer_cipher,_Vallejo_Times-Herald,_July_31st_1969.jpg) | PD-US-no-notice |
| [Z408 · 2](archive/z408b.jpg) | San Francisco Examiner | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Zodiac_Killer_cipher,_San_Francisco_Examiner,_July_31st_1969.jpg) | PD-US-no-notice |
| [Z408 · 3](archive/z408c.jpg) | San Francisco Chronicle | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Zodiac_Chronicle_Cipher_July_1969.jpg) | PD-US-no-notice |
| [Z340](z340.jpg) | San Francisco Chronicle | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:4abc_-_San_Francisco_Chronicle_Dripping_Pen_Card_November_8_1969_340_Cipher_COLOR.jpg) | PD-US-no-notice |
| [Z13](archive/z13.gif) | San Francisco Chronicle | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Zodiac-name.gif) | PD-US-no-notice |
| [Z32](archive/z32.jpg) | San Francisco Chronicle | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Zodiac-Colour-SFC.jpg) | PD-US-no-notice |
| [似顔絵](archive/sketch.jpg) | San Francisco Police Department | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Zodiac-Killer.jpg) | PD-CAGov |

Z340は[Zodiac Killer Factsの掲載画像](https://www.zodiackillerfacts.com/gallery/albums/userpics/10001/4abc_-_San_Francisco_Chronicle_Dripping_Pen_Card_November_8_1969_340_Cipher_COLOR.jpg)にもリンクしています。

Wikimedia Commonsでは、7点とも米国でパブリックドメインと表示されています。書簡の画像6点は著作権表示なしで発行されたもの、似顔絵はカリフォルニア州内の公的機関が作成した公文書です。日本での権利関係は未確認です。画像を再利用する場合は、出典の表示と利用する地域の条件をご確認ください。

## 🧪 テスト

Node.js 22以上で、リポジトリーのルートから `npm test` を実行できます。追加のnpmパッケージは不要です。GitHub Actionsでも、pushとプルリクエストの際に、公開ファイル、日英の案内、画像とリンクを検査します。

ゲームの検査にはPython 3.10以上を使います。最初の1本はPythonの標準ライブラリーだけで動きます。残りの6本にはPython版Playwrightと、対応するChromium・Firefox・WebKitが必要です。

```sh
python -B tests/check.py
python -B tests/preview_test.py
python -B tests/desk_test.py
python -B tests/desk_access_test.py
python -B tests/card_test.py
python -B tests/optional_test.py
python -B tests/small_test.py
```

## 📁 ディレクトリー構造

```text
zodiac-cipher-solvers-desk/         # ゲームのルート
├── index.html                      # 表紙と机の画面、共有用の情報
├── table.js / table.css            # 画面の遷移、操作、設定と進捗
├── data.js / ink.js                # 手紙のデータと記号の描画
├── post.js / post.css              # 練習2・3と別の手紙
├── story.js / story.css            # 事件編の画面と年表
├── archive.js / archive/           # 資料箱と原紙・似顔絵の画像6点
├── z340.jpg                        # Z340の原紙の画像
├── clues.js / clues.css            # 手紙を読むときの補足やヒント
├── familiar.js / familiar.css      # 案内役のミジンコ
├── gestures.js / gestures.css      # ミジンコの仕草
├── desk-art.js / desk-art.css      # 机に残る封筒やメモ
├── chapter-end.js / ending.js      # 章末とエンディングの進行
├── ending.css / sound.js           # エンディングの装飾とゲームの効果音
├── art/                            # 机やランプなどのSVG画像
├── record.js / folio.js            # 記録の集計と詳細画像の出力
├── card.js / card.css              # 記念カードの見本と保存
├── assets/                         # 共有用の画像と日英のスクリーンショット
├── tests/                          # 自動テストと照合用データ
├── package.json                    # npm testの定義
├── .github/workflows/test.yml      # GitHub Actionsの検査
├── .nojekyll                       # GitHub Pagesの静的配信
├── README.md / README.en.md        # 日本語・英語の案内
└── LICENSE                         # ソースコードの利用条件
```

## 💻 動作環境

JavaScriptを有効にしたブラウザーで遊べます。スマートフォンでは幅320ピクセルから表示できます。ゲームの実行に外部ライブラリーや外部フォントは不要です。

手元で遊ぶ場合は、リポジトリーのルートで `python -m http.server 8000 --bind 127.0.0.1` を実行して、[ローカルの表紙](http://127.0.0.1:8000/?lang=ja)を開きます。

表示言語は、URLのlang指定、前回の選択、ブラウザーの言語の順に決まります。最初の2つに指定がない場合、ブラウザーの言語が日本語なら日本語、それ以外なら英語で開きます。画面上部の［EN］と［JA］でも切り替えられます。

## 📄 ライセンス

ソースコードには[MITライセンス](LICENSE)を適用します。資料箱の原紙画像と似顔絵の権利表示は「画像の出典と権利表示」をご覧ください。

## 🛠️ このツールについて

本ツールは、「生成AIで作るセキュリティツール200」プロジェクトの一環として開発されました。
このプロジェクトでは、AIの支援を活用しながら、セキュリティに関連するさまざまなツールを100日間にわたり制作・公開していく取り組みを行っています。

プロジェクトの詳細やほかのツールについては、以下のページをご覧ください。

🔗 [https://akademeia.info/?page_id=44607](https://akademeia.info/?page_id=44607)

ソースコードは[GitHubリポジトリー](https://github.com/ipusiron/zodiac-cipher-solvers-desk)にあります。

このツールの進捗は、[ハッキング・ラボ・オンラインのこのツールのカード](https://hackinglab.online/#day140)で付けられます。

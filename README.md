# AZUMA Tax Accountant Office

税理士 AZUMA の個人の情報発信サイト（`index.html` の1ファイル。ビルド不要）。税の辞書へのリンク、発信している内容、ご意見の送り先を載せる。

個別の税務相談や業務のご依頼は受け付けない、と明記している（所属税理士としての立場に配慮）。ご意見フォームは送信先につないでおらず、入力内容を文面にしてコピーできるだけ。

GitHub Pages で公開するときは、Settings → Pages で公開元のブランチとルート（/）を選ぶ。

## 税の豆知識（Facebook 投稿）

トップページの「税の豆知識」欄と `archive.html`（アーカイブ）に、Facebook に毎日投稿している税の豆知識を載せる。

- `data/posts.json` … 載せる投稿のデータ。手で直さない（下の仕組みが作り直す）
- `scripts/build_posts.py` … 4つの辞書のリポジトリの `posts/` から投稿を集めて `data/posts.json` を作る。本文の最初の見出しの行・最後の「HPアドレス」とハッシュタグの行は外す
  - 所得税（income-tax-dictionary）: `posts/日付.json`（投稿案）のうち、`posts/日付.done.json`（投稿済みの印）がある日だけ
  - 消費税・法人税・相続税: 投稿できた日に、各リポジトリの投稿の仕組みが `posts/日付.json` を保存する
- `.github/workflows/posts-update.yml` … 1日5回（9:23・11:33・14:23・16:33・20:13、日本時間）に上のスクリプトを動かし、変わっていれば main に残す。4つとも公開リポジトリなので鍵やトークンは要らない。Actions の画面から手で動かすこともできる
- `tips.js` … 投稿の表示の共通部品（トップとアーカイブで使う）。各投稿の末尾に「詳しくは辞書でご確認ください」と辞書へのリンクを付ける
- `site.css` … トップとアーカイブで共通の見た目

手元で確かめるときは `python3 -m http.server` で開く（ファイルを直接開くと `data/posts.json` を読めない）。

## 更新履歴

トップページの「更新履歴」は `data/updates.json` を読んで表示する（`date` が今日より先の項目は、その日になるまで表示しない。`?date=YYYY-MM-DD` で確かめられる）（新しい日付が上。最初の8件を出し、残りは「すべての更新を見る」で開く）。更新したときは、次の形の1行を書き足す。

```json
{"date": "2026-12-20", "tags": ["home"], "text": "〇〇を追加しました。"},
```

`tags` には、対象を `home`（ホームページ）・`consumption`（消費税区分辞書）・`income`（所得税区分辞書）・`corporate`（法人税区分辞書）・`inheritance`（相続税区分辞書）から選んで入れる（いくつでも）。最後の行の後ろには `,` を付けない。

## アクセス解析と閲覧順位

- アクセス解析は GoatCounter（`https://azuma-tax-office.goatcounter.com`。Cookie を使わず、個人を特定しない）。`index.html` と `archive.html` の `<head>` で読み込み、ページの閲覧を数える
- 豆知識を開いたとき（「続きを読む」を押したとき・アーカイブへのリンクから直接開いたとき）は、その投稿を `/tips/税目-日付` として数える（`tips.js` の `countView`。同じタブで同じ投稿は1回だけ）
- `scripts/build_ranking.py` … 投稿ごとの閲覧数を GoatCounter の `/counter/パス.json` から読んで `data/ranking.json` を作る（直近365日の投稿。閲覧0件は書き出さない）。GoatCounter の Settings で「Allow adding visitor counts on your website」を有効にしておく
- `.github/workflows/ranking-update.yml` … 毎日 4:37（日本時間）に上のスクリプトを動かし、変わっていれば main に残す
- トップの豆知識欄とアーカイブに「よく読まれている豆知識」として上位5件を出す（アーカイブでは選んでいる税目の順位）。閲覧のある投稿が3件に満たないうちは出さない
- 自分の閲覧を数えないときは、そのブラウザでホームページのアドレスの最後に `#toggle-goatcounter` を付けて一度開く（もう一度開くと元に戻る）

## 税制改正解説

`kaisei.html` は `data/kaisei.json` を読んで、税制改正の主な内容を税目ごと（所得税・法人税・消費税・相続税・贈与税・地方税・その他）に表示する。

- 年度のタブで切り替える。左から新しい年度の順で、`kaisei.html` の `YEARS` に並べる（令和9年度：`data/kaisei.json`、令和8年度：`data/kaisei-r8.json`）。新しい年度を足すときは、データを作って `YEARS` の先頭に足す。
- アドレスは、いちばん新しい年度が `#income` のように税目だけ、ほかの年度は `#r8-income` のように年度を付ける。
- 速報でない年度は、`note` の文を出典の枠に表示する。

- `status` が `"速報"` のときは、財務省に大綱が載る前であることと、出典（自由民主党の発表ページ・PDF）、財務省のページへのリンクを表示する。
- 令和8年12月25日に財務省に大綱（閣議決定）が掲載されたので、`status` を `"閣議決定"`、`source` を財務省の資料（ページ・大綱PDF・概要PDF）に差し替えた。`previous` には差し替え前の速報の出典を残している。差し替えの際、自由民主党の大綱と閣議決定の大綱の改正内容を突き合わせ、違いがないことを確かめた（「わが国」→「我が国」の表記のみ）。
- 各項目は `tax`（income / corporate / consumption / inheritance / local / other）、`kind`（新設・拡充・見直し・延長・廃止・検討）、`title`、`summary`、必要に応じて `before`・`after`・`when` を持つ。

## シーズン特集

トップページの「シーズン特集」と `season.html` は `data/season.json` を読んで表示する（共通の処理は `season.js`）。

- 各特集は `id`、`months`（その特集を出す月）、`label`、`title`、`lead`、`highlights`、`updated`、`sections`（`h` 見出し、`p` 段落、`table`、`list`、`note`）、`links`、`source` を持つ。
- 今月が `months` に入っている特集をトップに出す。どれにも当たらないときは、`updated` がいちばん新しい特集を出す。
- `season.html#特集のid` で、その特集を直接開ける。
- 季節の特集を足すときは、`features` に1件足す（例：1月〜3月は確定申告）。
- `from`（公開日、YYYY-MM-DD）を付けた特集は、その日になるまでトップにも `season.html` にも出ない。`until`（掲載の最終日）を付けた特集は、その日を過ぎると出なくなる。今月が `months` に入る特集が複数あるときは、トップに全部並べる（`season.html` では先頭の特集を開く）。公開前の見た目は `season.html?date=2027-01-01` のように日付を付けて開くと確かめられる（トップページも `?date=` で同じように確かめられる）。
- `season.html` の OGP（`og:title`・`og:description`）は、特集の入れ替えに左右されない文言にしてある。

## SNS での表示（OGP）

各ページの `<head>` に、説明文（description）と OGP・X（Twitter）カードのメタタグを入れている。共有画像は `ogp.png`（1200×630px）。

- SNS のクローラーは JavaScript を動かさないので、タイトル・説明文は HTML に直接書いている。シーズン特集の `season.html` は、特集に左右されない共有文言にしてある。
- 変更後に Facebook で古い表示が残るときは、シェアデバッガー（https://developers.facebook.com/tools/debug/）で URL を入れて「もう一度スクレイピング」を押す。

## Google 検索

- `google0ebc5d949ce3912e.html`：Google サーチコンソールの所有権確認用ファイル（HTML ファイルによる確認）。消すと確認が外れるので残しておく。
- `sitemap.xml`：公開ページ（トップ・アーカイブ・税制改正解説・シーズン特集）の一覧。ページを足したら、ここにも足す。
- `robots.txt`：クロールを許可し、サイトマップの場所を書いている。ただし、このサイトは `github.io` の下のフォルダーにあるため、検索エンジンが読むのはドメイン直下の robots.txt だけで、このファイルは参考扱いになる。サイトマップはサーチコンソールの「サイトマップ」から送信する。

## 税の辞書（dict.html）

`dict.html?d=income`（`corporate`・`consumption`・`inheritance`）で、4つの辞書（別のサイト）を、ホームページの上のメニューを残したまま下の枠の中に表示する。辞書のリポジトリは変えていない。

- トップページの辞書のカード、豆知識の「辞書を開く」、シーズン特集のリンクは、このページにつなぐ。
- 枠の上のボタンで辞書を切り替えられる。「別のタブで開く」で辞書だけを開ける（辞書の中で移ったページに合わせてリンク先が変わる）。
- `dict.html?d=income#xxx` のハッシュは辞書に渡す。
- トップ以外のページ（archive・kaisei・season・dict）の上のメニューも、トップと同じ「特集・税の辞書・豆知識・税制改正・発信・ご意見」にそろえた。

## ご意見欄

トップページの「ご意見をお寄せください」は、Googleフォーム（https://forms.gle/E8Ts4VMTUhNcqiaM8 ）を別のタブで開くボタンにしている。フォームの持ち主はサイトの管理者で、回答はフォームの「回答」タブ（とつないだスプレッドシート）で見る。以前の、文面をコピーするだけのフォームは外した。

# 膳所高等学校吹奏楽班OB会 Webサイト

`main` ブランチを更新すると、確認のうえ自動で公開されます。

## どこを直すか

| 直したいもの | ファイル |
|---|---|
| 次の予定、お知らせ | `data/site.yml` |
| OB演奏会、現役演奏会、コンクールの記録 | `data/ob_concerts.yml`、`data/school_concerts.yml`、`data/contests.yml` |
| 短いURL（`/form-join` など）の移り先 | `data/site.yml` の `short_urls` |
| 役員、総会、連絡方法 | `pages/about.md` |
| 入会、会費、口座 | `pages/join.md` |
| 会則 | `pages/rules.md` |
| 見た目 | `templates/`、`assets/style.css` |
| Google Search Consoleの確認ファイル（消すと確認が外れます） | `static/` |

GitHubの画面でファイルを開き、鉛筆のボタンから編集できます。保存するときは「新しいブランチを作ってプルリクエストを出す」方を選び、内容を確かめてから取り込んでください。

## 表紙とプログラムの画像

- 表紙画像: `assets/covers/school-01.jpg`、`assets/covers/ob-01.jpg` のように置くと、その回に表示されます。
- プログラム（曲目のページ）の画像: `assets/programs/school-01.jpg`、`assets/programs/ob-01.jpg` のように置くと、表紙と一緒に表示され、押すと大きく見られます。幅1200ピクセルが目安です。名簿や生徒の氏名が写っているページは置かないでください。
- PDFは原則として置きません。`assets/programs/approved.txt` に書いていないPDFがあると公開は止まります。

このリポジトリは誰でも見られ、消したファイルも履歴に残ります。名簿を含むPDFの原本、WordPressのバックアップ、会員の連絡先は、一度も入れないでください。

## 手元で確認する

```
pip install -r requirements.txt
python build.py
```

`_site/index.html` をブラウザで開きます。

## 最初の公開

1. Settings → Pages → Source を「GitHub Actions」にする
2. このフォルダの中身を `main` に入れる（`.github` フォルダも忘れずに）
3. 担当者が替わっても管理を続けられるよう、organizationの管理者（Owner）を2名以上にする

公開先: https://zwo-ob.github.io/

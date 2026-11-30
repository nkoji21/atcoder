# atcoder

AtCoderの解答管理リポジトリ

<a href="https://atcoder.jp/users/nkoji21">
  <img src="https://atcoder-readme-stats.vercel.app/stats/nkoji21?show_icons=true&width=435&height=200" />
</a>

## 使い方

### 1. コンテストを設定

```sh
make sc
```

コンテスト名（例: `abc439`）を入力すると `contest` ファイルに保存される。

### 2. 問題を解く

`main.cpp` を編集して問題を解く。

```sh
make      # ビルド
make run  # 実行確認
```

### 3. 解答を保存

```sh
make sv
```

問題番号（例: `a`）を入力すると：
- `_result/{contest}/{problem}/main.cpp` に保存
- 自動でgitコミット
- `main.cpp` がテンプレートにリセット

## ディレクトリ構成

```
.
├── main.cpp         # 作業用ファイル
├── contest          # 現在のコンテスト名
├── Makefile         
├── shell/
│   ├── setc.sh      # コンテスト設定スクリプト
│   └── solve.sh     # 解答保存スクリプト
├── _template/       # テンプレート
└── _result/         # 解答保存先
    └── {contest}/
        └── {problem}/
            └── main.cpp
```

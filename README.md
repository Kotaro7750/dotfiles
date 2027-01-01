# dotfiles

## セットアップ
[Homebrew 公式のインストール手順](https://docs.brew.sh/Installation)に従い、Homebrew をインストールする。

```sh
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

インストール後、インストーラの案内に従って Homebrew をシェルの環境に追加し、動作を確認する。

```sh
brew --version
```

Homebrew で chezmoi をインストールする。

```sh
brew install chezmoi
chezmoi --version
```

### このリポジトリをそのまま使う

リポジトリのルートで設定例をコピーする。既存の設定がある場合は必要な項目だけを取り込む。

```sh
mkdir -p ~/.config/chezmoi
cp -n ./chezmoi.example.yaml ~/.config/chezmoi/chezmoi.yaml
chezmoi edit-config
```

`data.git` にユーザー名・メールアドレス・エディタ、`data.terminal` にフォントなどを設定する。`data.profile` は `personal`（既定）か `work` を選ぶ。

```sh
chezmoi --source ./config diff
```

差分を確認して適用し、開発ツールをインストールする。

```sh
chezmoi --source ./config apply
mise install -C ~
```

### 設定を編集する

設定は `config/` に直接置く。例えば Neovim の Lua ファイルは `config/dot_config/nvim/lua/` に追加する。ツールの導入に使うファイルは `tool/` に置き、`config/` から相対リンクで参照する。

| 設定 | 共通部分 | このリポジトリの拡張 | 生成先の拡張 |
| --- | --- | --- | --- |
| Git | `config/.chezmoitemplates/gitconfig` | `config/dot_gitconfig.tmpl` | `extensions/gitconfig.tmpl` |
| Zsh | `config/.chezmoitemplates/zshrc` | `config/dot_zshrc.tmpl` | `extensions/zshrc.tmpl` |

Git は共通テンプレートの末尾で `~/.gitconfig_dir/local.gitconfig` を読み込む。環境固有の上書きはテンプレート呼び出しの後に追記する。Zsh は呼び出しの前に PATH の設定、後にエイリアスなどを追記する。

## 別のリポジトリで使う

### 初回生成

Git と Python 3.9 以上を用意する。共有する変更をコミットし、GitHub の `Kotaro7750/dotfiles` に push してから、生成元のルートで未作成のディレクトリを指定する。

```sh
python3 scripts/create-dotfiles.py ../work-dotfiles
cd ../work-dotfiles
```

生成先は独立した Git リポジトリになる。生成元の HEAD を記録した `base.ref`、`fetch-base.py`、`chezmoi.example.yaml`、`extensions/`、`tool/`、`.gitignore` を利用側で管理する。別の端末ではこのリポジトリを clone する。

### 利用側での適用

Homebrew、chezmoi、Git、Python 3.9 以上を用意する。利用側のルートで設定例をコピーし、`data.git` と `data.terminal` を編集する。

```sh
mkdir -p ~/.config/chezmoi
cp -n ./chezmoi.example.yaml ~/.config/chezmoi/chezmoi.yaml
chezmoi edit-config
```

初期状態では `tool/Brewfile.tmpl` に chezmoi と mise のみを指定し、`tool/mise.toml.tmpl` のツール一覧は空にしている。必要なツールを追加する。`tool/install-packages.sh.tmpl` は生成時にコピーされ、利用側で独立して変更できる。

```sh
python3 fetch-base.py
chezmoi --source ./base/config diff
```

`fetch-base.py` は GitHub から指定コミットの `config/` を取得し、利用側の `extensions/` と `tool/` を接続する。取得した設定は Git 管理外の `.base/<コミットSHA>/` に保存し、`base/` から参照する。既存の `~/.Brewfile` や `~/mise.toml` を含めて差分を確認し、適用する。

```sh
chezmoi --source ./base/config apply
mise install -C ~
```

共通設定の更新や切り戻しでは `base.ref` を対象の40桁のコミット SHA に変更し、取得から再実行する。`extensions/` や `tool/` だけの変更では取得を省略できる。

## ツール管理
Homebrew は macOS/Linuxbrew のパッケージ管理に使う。GUI アプリ、システム寄りの CLI、mise 本体など、OS 側に配置するツールを扱う。

Homebrew のインストール対象は `tool/Brewfile.tmpl` で宣言する。このリポジトリを直接使う場合はプロファイルと OS に応じて `~/.Brewfile` を生成する。

`chezmoi apply` は Brewfile を配置した後、内容が変わったときに `tool/install-packages.sh.tmpl` を通じて `brew bundle install --no-upgrade` を実行する。既存パッケージの更新や一覧外パッケージの削除は自動では行わない。

一覧外のパッケージを削除したい場合は、まず削除候補を確認する。手動で導入した一覧外のパッケージも対象になる。

```sh
brew bundle cleanup --file="$HOME/.Brewfile"
```

候補を確認してから実際に削除する。

```sh
brew bundle cleanup --force --file="$HOME/.Brewfile"
```

mise は開発用ツールのバージョン管理に使う。インストール対象は `tool/mise.toml.tmpl` で宣言する。言語ランタイム、Language Server、コーディングエージェント、プロジェクト横断で使う開発補助ツールを扱う。

# リポジトリ運用ガイド

## 目的と適用範囲
- この文書は、このリポジトリ（dotfiles ルート）に対する日常的な編集・検証・レビューの実行ルールを定義する。
- 明示の指示がない限り、作業対象は `config/`、`tool/`、`template/`、`scripts/`、設定例と関連ドキュメントに限定する。
- 既存のローカル差分や機微情報を壊さないことを最優先とする。

## ディレクトリ構成と責務
### アクティブディレクトリ
- `config/`: chezmoi source directory。通常の設定と配置ルールを管理し、Git・Zsh の共通部分を `.chezmoitemplates/` に置く。
- `tool/` はこのリポジトリ用の Brewfile、mise.toml、導入スクリプトを管理する。`config/` からの相対リンクを維持する。
- `scripts/create-dotfiles.py` は `template/` から利用側リポジトリを生成し、HEAD を `base.ref` に記録する。導入スクリプトは生成時に `tool/` からコピーする。
- `template/fetch-base.py` は利用側で指定コミットの `config/` を取得する。利用側の `extensions/` と `tool/` は更新時も維持し、取得済みの `base/` や `.base/` は直接編集しない。

### 補助・ドキュメント
- `README.md` はセットアップ手順の正本とし、chezmoi の現行運用と一致させる。
- `AGENTS.md` は実装/編集時の実行ルールの正本とする。
- Homebrew は公式のインストール手順に従って導入する。
- Homebrew の導入は `/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"` を正準コマンドとして扱う。
- chezmoi の導入は `brew install chezmoi` を正準コマンドとして扱う。
- chezmoi の適用操作は `chezmoi --source ./config apply` を正準コマンドとして扱う。
- 適用前の差分確認は `chezmoi --source ./config diff` を使う。
- 別リポジトリは生成元をコミット・push 後に `python3 scripts/create-dotfiles.py ../work-dotfiles` で生成する。利用側のルートで初回と `base.ref` 変更時に `python3 fetch-base.py` を実行し、`chezmoi --source ./base/config diff` と `chezmoi --source ./base/config apply` を使う。
- chezmoi 適用後の mise 管理ツール導入は `mise install -C ~` を使う。
- Homebrew は OS 側に配置するパッケージ、mise は開発用ツールのバージョン管理に使う。

## 非推奨・対象外ディレクトリ
- `init/` および過去互換用ディレクトリは非推奨とする。
- 旧 Nix/Home Manager 構成や旧 top-level 設定ディレクトリは、現行の通常作業対象ではない。
- 非推奨領域は、ユーザーが明示的に指定した場合のみ編集してよい。
- 非推奨領域向けの旧コマンド（例: `./apply-home-manager.sh <host>` や `make -C init/linux ...`）は通常作業で使わない。

## 開発・編集ルール
### シェル/Lua/命名
- シェルスクリプトは原則 POSIX `sh` を使い、Bash 固有機能が必要な場合のみ `bash` を使う。
- シェバンは `#!/bin/sh -xeu` または `#!/bin/bash -xeu` を維持する。
- シェルは 2 スペースインデント、ファイル名は小文字ハイフン区切りを使う。
- 環境変数名は大文字を使う。
- Neovim Lua モジュールは snake_case を使い、設定は `vim.opt` / `vim.keymap.set` を優先する。

### 生成物・ロックファイル
- `.tmpl` は chezmoi テンプレートとして扱い、レンダリング後の内容も意識して編集する。
- `run_onchange_*.tmpl` は適用時にコマンドを実行し得るため、変更前に影響範囲を確認する。
- OS 分岐を変更した場合は、テンプレート条件と `config/.chezmoiignore` の整合を確認する。
- プラグイン更新時は、対応するロックファイルが存在する場合に更新をコミットに含める。
- 自動生成ファイルを更新した場合は、対応する設定変更と同一コミットに含める。

## 検証ルール
- 自動 CI は前提にしない。変更ごとにローカルで必要最小限の確認を行う。
- chezmoi 管理ファイルを変更した場合は `chezmoi --source ./config diff` を実行する。
- ユーザーが chezmoi 適用を依頼した場合は、README の手順に従い `chezmoi --source ./config apply` を実行する。
- Neovim 変更時は、適用先または同等の設定パスで `nvim --headless "+Lazy sync" +qa` を実行する。
- Zsh 変更時は `chezmoi --source ./config cat "$HOME/.zshrc" | zsh -n` でレンダリング後の構文を確認する。
- 生成・取得処理の変更時は一時リポジトリと一時 HOME で初回生成、更新、切り戻しを確認する。利用側の拡張とツール一覧が維持されることを検証する。
- 新規または更新したシェルスクリプトには `shellcheck` を実行する。chezmoi テンプレートの場合は、対象 OS 向けにレンダリングした内容を確認してから実行する。
- WSL 分岐や OS 分岐を変更した場合は、可能な範囲で WSL/非WSL の両方で挙動確認する。

## コミット・PRルール
- コミットメッセージは `Type: Summary` 形式（例: `Add: ...`, `Fix: ...`）を使う。
- 1コミット1目的を原則とし、ツール横断の無関係変更を混在させない。
- 振る舞いに影響する変更は、コミット本文または PR 説明で影響範囲を明示する。
- PR では検証環境（例: macOS, Ubuntu, WSL2）を明記し、UI変更はスクリーンショットや端末出力を添付する。

## セキュリティと機微情報
- セットアップ系スクリプトは実行前に内容を確認する。権限昇格やシステム設定変更を含む可能性がある。
- マシン固有情報や秘密情報はコミットしない。必要な上書きは未追跡ファイルで管理する。
- ログ共有時はユーザー名・パス・ホスト情報などの個人情報をマスクする。

## Skills運用
- Skills は特定パスに固定せず、そのセッションで有効な Codex の通常ルールに従って解決・適用する。
- スキル名が明示された場合、またはタスク内容がスキル説明と一致する場合は該当スキルを優先利用する。
- スキルが参照不能な場合は、その旨を短く示したうえで通常手順にフォールバックする。

## ドキュメント整合ルール
- `AGENTS.md` を更新する際は、必ず `README.md` と矛盾がないか確認する。
- 特に対象ディレクトリ、セットアップ手順、chezmoi 適用コマンド、mise 導入手順の整合を確認する。
- 差分が大きい場合は、同一変更で README も更新するか、更新しない理由を明記する。

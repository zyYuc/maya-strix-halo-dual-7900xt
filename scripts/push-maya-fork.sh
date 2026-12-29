#!/usr/bin/env bash
# 一键脱敏检查并推送本地魔改代码到自己的 GitHub fork 分支（默认 strix-halo-xt）。
# 用法：
#   ./scripts/push-maya-fork.sh
# 可选环境变量：
#   MAYA_LAB_REPO=~/src/maya-lab
#   BASE_TAG=lab-base-70725c61
#   FORK_REMOTE=fork
#   TARGET_BRANCH=strix-halo-xt
#   PROXY=http://127.0.0.1:7897   # 置空可直连
set -euo pipefail

REPO="${MAYA_LAB_REPO:-$HOME/src/maya-lab}"
BASE_TAG="${BASE_TAG:-lab-base-70725c61}"
FORK_REMOTE="${FORK_REMOTE:-fork}"
TARGET_BRANCH="${TARGET_BRANCH:-strix-halo-xt}"
PROXY="${PROXY-http://127.0.0.1:7897}"

PRIVACY_RE='(100\.[0-9]+\.|192\.168\.|117\.72\.|198\.23\.|/Users/|/home/|sk-[a-zA-Z0-9]{10,}|ghp_|gho_|BEGIN [A-Z ]*PRIVATE KEY)'

if [ ! -d "$REPO/.git" ]; then
    echo "错误：未找到 Git 仓库：$REPO" >&2
    exit 1
fi

echo "[1/3] 扫描 ${BASE_TAG}..main 的代码差异与提交信息..."
if git -C "$REPO" diff "${BASE_TAG}..main" | grep -En "$PRIVACY_RE"; then
    echo "拦截：diff 命中敏感模式，已取消推送。" >&2
    exit 1
fi
if git -C "$REPO" log "${BASE_TAG}..main" --format="%h %s%n%b" | grep -En "$PRIVACY_RE"; then
    echo "拦截：提交信息命中敏感模式，已取消推送。" >&2
    exit 1
fi
echo "      隐私扫描通过（0 命中）。"

echo "[2/3] 推送 main -> ${FORK_REMOTE}/${TARGET_BRANCH} ..."
if [ -n "$PROXY" ]; then
    https_proxy="$PROXY" http_proxy="$PROXY" git -C "$REPO" push "$FORK_REMOTE" "main:refs/heads/${TARGET_BRANCH}"
else
    git -C "$REPO" push "$FORK_REMOTE" "main:refs/heads/${TARGET_BRANCH}"
fi

echo "[3/3] 完成：https://github.com/zyYuc/project-maya/tree/${TARGET_BRANCH}"

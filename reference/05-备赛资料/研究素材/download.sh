#!/bin/bash
# 批量下载 knowledge-commons 云计算/Linux 相关素材
BASE="https://api.gitproxy.dev/raw.githubusercontent.com/TaiMaBenJi/knowledge-commons/main"
OUT="D:/Desktop/学习/研究素材"
cd "$OUT" || exit 1

dl() {
  local path="$1"
  local dir
  dir=$(dirname "$path")
  mkdir -p "$dir"
  for try in 1 2 3; do
    code=$(curl -sL --max-time 45 --ssl-no-revoke -o "$path" -w "%{http_code}" "$BASE/$path")
    if [ "$code" = "200" ] && [ -s "$path" ]; then
      echo "OK $path ($(wc -c < "$path") bytes)"
      return 0
    fi
    echo "RETRY$try $path code=$code"
    sleep 2
  done
  echo "FAIL $path"
  return 1
}

FILES="
learn/cloud/index.html
learn/cloud/week1.html
learn/cloud/4weeks.html
learn/cloud/sprint.html
learn/cloud/start.html
learn/cloud/books.html
learn/cloud/certs.html
learn/cloud/net.html
learn/cloud/lab.html
learn/sleep.html
lab/README.md
lab/lab-scenarios.js
aws-educate/README.md
aws-educate/course.zh.md
learn/cloud/contest/env/README.md
learn/cloud/contest/index.html
docs/contest/README.md
learn/dev/index.html
"

echo "$FILES" | grep -v '^$' | while read -r f; do
  dl "$f"
done
echo "=== ALL DONE ==="

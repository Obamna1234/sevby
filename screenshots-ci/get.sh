#!/bin/bash
# get.sh <repo> <tag> <asset> <sha256> : download a public release file and check it against its published digest
set -euo pipefail
curl -sSfL --retry 3 -o "$3" "https://github.com/Obamna1234/$1/releases/download/$2/$3"
if command -v sha256sum >/dev/null; then echo "$4  $3" | sha256sum -c -; else echo "$4  $3" | shasum -a 256 -c -; fi

#!/bin/sh
set -eu
BUILD=$HOME/nexus-build
cd "$BUILD"
git init -q 2>/dev/null || true
rm -f "$BUILD/.gitmodules"
git submodule update --init --recursive
echo "submodule no-op rc=$?"
ls "$BUILD/third_party/"

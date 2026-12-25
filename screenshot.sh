#!/bin/bash
cd /Users/mac/AI-montage/graphics/kerno-v2
python3 -m http.server 8791 --bind 127.0.0.1 >/dev/null 2>&1 &
SP=$!; sleep 1.5
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
shot(){ "$CH" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --window-size=$2,$3 --virtual-time-budget=8000 --screenshot=/Users/mac/AI-montage/graphics/kerno-v2/static/$1.png "http://127.0.0.1:8791/static_$1.html" 2>&1 | grep -i written; }
shot post_1x1 1080 1080; shot appstore_9x16 1080 1920; shot web_hero_16x9 1920 1080; shot brand_sheet 1920 1080
kill $SP

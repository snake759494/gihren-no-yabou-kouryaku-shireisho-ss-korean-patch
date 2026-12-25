# par.sh "이름|시작|끝|명령" ... 병렬 실행
for x in "$@"; do IFS='|' read -r n a b c <<<"$x"; timeout 75 python tools/go.py ${K:-o} "$a" "$b" $n.png "$c" >/tmp/$n.log 2>&1 & done; wait

#!/bin/bash
# Ghép ảnh khung đầu các cảnh thành 1 ảnh ngang để Claude soi (26/11: 2–8 cảnh).
# Thứ tự: truoc.png (C1), canh_2.png … canh_{N-1}.png (cảnh giữa), sau.png (cảnh cuối) → $D/cap_doi.jpg
# 2 cảnh thì y như cũ: 2 ảnh 540×960 cạnh nhau.
# Dùng: tools/ghep_anh_canh.sh output/NGAY/MA
D="${1%/}"
ANH=("$D/truoc.png")
for f in "$D"/canh_[0-9]*.png; do [[ "$(basename "$f")" =~ ^canh_[0-9]+\.png$ ]] && ANH+=("$f"); done
ANH+=("$D/sau.png")
N=${#ANH[@]}
W=540; [ "$N" -gt 2 ] && W=360; [ "$N" -gt 4 ] && W=270
H=$(( W * 16 / 9 ))
IN=(); F=""; L=""
for i in "${!ANH[@]}"; do IN+=(-i "${ANH[$i]}"); F="${F}[$i]scale=$W:$H[a$i];"; L="${L}[a$i]"; done
ffmpeg -v error -y "${IN[@]}" -filter_complex "${F}${L}hstack=inputs=$N" "$D/cap_doi.jpg"

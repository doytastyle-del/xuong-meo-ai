#!/bin/bash
# Ghép C1 + C2 thành video final 1080x1920:
# chuẩn hoá cả 2 clip, chớp sáng + tiếng "ting" ở điểm cắt (cú lột xác), ảnh host làm nhận diện kênh.
# Dùng: tools/ghep_video.sh c1.mp4 c2.mp4 final.mp4 [avatar.png] [--khong-ting]
#       tools/ghep_video.sh --nhieu final.mp4 <avatar.png|-> c1.mp4 c2.mp4 … cN.mp4   (26/11: 2–8 cảnh; chớp + "ting" trước cảnh cuối)
# Tốc độ final: config.toc_do_video (26/11: x1,2, giọng Flow hơi chậm) hoặc biến TOC_DO_VIDEO; 1 = giữ nguyên.
# Vị trí ảnh host: biến AVATAR_VI_TRI=trai|phai (mặc định: đọc config.watermark_phuong_an;
#   CHUA_CHON/B → trai (KHÔNG che watermark Veo), A/C → phai). Xem data/chinh-sach/LUAT-CHINH-SACH.md mục M2.
set -e
TING=1
if [ "$1" = "--nhieu" ]; then
  OUT="$2"; AVA="$3"; [ "$AVA" = "-" ] && AVA=""; shift 3; CLIPS=("$@")
else
  C1="$1"; C2="$2"; OUT="$3"; AVA="${4:-}"; CLIPS=("$C1" "$C2")
  [ "$5" = "--khong-ting" ] || [ "$4" = "--khong-ting" ] && TING=0
  [ "$4" = "--khong-ting" ] && AVA=""
fi
[ "${#CLIPS[@]}" -ge 2 ] || { echo "LOI: cần ít nhất 2 cảnh"; exit 1; }
TMP="$(mktemp -d)"
TD="${TOC_DO_VIDEO:-$(python3 -c "import json,os;print(json.load(open(os.path.join('$(cd "$(dirname "$0")/.." && pwd)','config/kenh.json'))).get('toc_do_video',1))" 2>/dev/null || echo 1)}"
if [ -z "$AVATAR_VI_TRI" ]; then
  PA=$(python3 -c "import json,os;print(json.load(open(os.path.join('$(cd "$(dirname "$0")/.." && pwd)','config/kenh.json'))).get('watermark_phuong_an','CHUA_CHON'))" 2>/dev/null)
  case "$PA" in A|C) AVATAR_VI_TRI=phai;; *) AVATAR_VI_TRI=trai;; esac
fi
# Chữ "Veo" (đo 23/11/2026, video 1080x1920) nằm ở x 1024–1056, y 1882–1896.
# Góc phải (A/C): thẻ host rộng 270px sát mép 6px → phủ x 804–1074, y ~1586–1914, trùm kín chữ "Veo".
if [ "$AVATAR_VI_TRI" = "phai" ]; then OVL="W-w-6:H-h-6"; AVA_W=270; else OVL="24:H-h-24"; AVA_W=240; fi
# 30/11: ảnh góc đã tách nền (góc trên trái trong suốt) → dán sát mép phải dưới, thân người đi ra ngoài khung (không lộ đường cắt lơ lửng)
if [ "$AVATAR_VI_TRI" = "phai" ] && [ -n "$AVA" ] && [ -f "$AVA" ]; then
  A0=$(ffmpeg -v error -i "$AVA" -vf "crop=1:1:0:0,format=rgba" -f rawvideo - 2>/dev/null | python3 -c "import sys; b=sys.stdin.buffer.read(); print(b[3] if len(b) >= 4 else 255)")
  # rộng 360 (30/11): logo Flow giờ là ngôi sao lấp lánh ở khoảng x 855–940, y 1695–1785 (khung 1080x1920); 270 chỉ che một phần, 360 che ~99%
  [ "${A0:-255}" -lt 128 ] && { OVL="W-w:H-h"; AVA_W=360; }
fi
norm() { # chuẩn hoá: 1080x1920, 30fps, stereo 44.1k (thêm tiếng im nếu clip không có âm thanh)
  if ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$1" | grep -q .; then
    ffmpeg -v error -y -i "$1" -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,fps=30,setsar=1" \
      -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -c:a aac -ar 44100 -ac 2 -b:a 192k "$2"
  else
    ffmpeg -v error -y -i "$1" -f lavfi -i anullsrc=r=44100:cl=stereo -shortest \
      -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,fps=30,setsar=1" \
      -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -c:a aac -ar 44100 -ac 2 -b:a 192k "$2"
  fi
}
# các cảnh trước cảnh cuối: chuẩn hoá; cảnh cuối: chớp trắng 0,15s đầu cảnh = cú lột xác
LAST=$(( ${#CLIPS[@]} - 1 )); : > "$TMP/list.txt"; D1=0
for ((j = 0; j < LAST; j++)); do
  norm "${CLIPS[$j]}" "$TMP/a$j.mp4"
  printf "file '%s'\n" "$TMP/a$j.mp4" >> "$TMP/list.txt"
  D1=$(python3 -c "print(float('$D1') + float('$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$TMP/a$j.mp4")'))")
done
C2="${CLIPS[$LAST]}"
ffmpeg -v error -y -i "$C2" -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,fps=30,setsar=1,fade=t=in:st=0:d=0.15:color=white" \
  -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -c:a aac -ar 44100 -ac 2 -b:a 192k "$TMP/b0.mp4" 2>/dev/null || norm "$C2" "$TMP/b0.mp4"
if ! ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$TMP/b0.mp4" | grep -q .; then
  ffmpeg -v error -y -i "$TMP/b0.mp4" -f lavfi -i anullsrc=r=44100:cl=stereo -shortest -c:v copy -c:a aac "$TMP/b.mp4"
else mv "$TMP/b0.mp4" "$TMP/b.mp4"; fi
printf "file '%s'\n" "$TMP/b.mp4" >> "$TMP/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$TMP/list.txt" -c copy "$TMP/cat.mp4"
CUT_MS=$(python3 -c "print(int(max(0,float('$D1')-0.04)*1000))")

FILTER=""; INPUTS=(-i "$TMP/cat.mp4"); VMAP="0:v"; AMAP="0:a"; idx=1
if [ "$TING" = "1" ]; then
  # tiếng "ting": 2 sóng sin 2093Hz + 3136Hz tắt dần 0,45s
  INPUTS+=(-f lavfi -t 0.45 -i "aevalsrc=0.35*(sin(2*PI*2093*t)+0.6*sin(2*PI*3136*t))*exp(-9*t):s=44100:c=stereo")
  FILTER="[$idx:a]adelay=${CUT_MS}|${CUT_MS}[t];[0:a][t]amix=inputs=2:duration=first:normalize=0[aout]"
  AMAP="[aout]"; idx=$((idx+1))
fi
if [ -n "$AVA" ] && [ -f "$AVA" ]; then
  INPUTS+=(-i "$AVA")
  [ -n "$FILTER" ] && FILTER="$FILTER;"
  FILTER="${FILTER}[$idx:v]scale=${AVA_W}:-1[av];[0:v][av]overlay=${OVL}[vout]"
  VMAP="[vout]"
fi
if python3 -c "import sys; sys.exit(0 if abs(float('$TD') - 1) > 0.001 else 1)"; then   # tăng tốc cả hình lẫn tiếng
  VI=$([ "$VMAP" = "0:v" ] && echo "[0:v]" || echo "$VMAP"); AI=$([ "$AMAP" = "0:a" ] && echo "[0:a]" || echo "$AMAP")
  [ -n "$FILTER" ] && FILTER="$FILTER;"
  FILTER="${FILTER}${VI}setpts=PTS/${TD},fps=30[vtd];${AI}atempo=${TD}[atd]"
  VMAP="[vtd]"; AMAP="[atd]"
fi
if [ -n "$FILTER" ]; then
  ffmpeg -v error -y "${INPUTS[@]}" -filter_complex "$FILTER" -map "$VMAP" -map "$AMAP" \
    -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$OUT"
else
  ffmpeg -v error -y -i "$TMP/cat.mp4" -c copy -movflags +faststart "$OUT"
fi
rm -rf "$TMP"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")
echo "DA_GHEP $OUT (${DUR}s, cắt ở ${CUT_MS}ms trước tăng tốc, ảnh host góc ${AVATAR_VI_TRI}, tốc độ x${TD})"

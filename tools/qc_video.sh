#!/bin/bash
# Kiểm tra nhanh 1 clip/video: thời lượng, độ phân giải, có âm thanh không, âm lượng, trích 6 khung hình thành 1 ảnh lưới để Claude soi.
# Dùng: tools/qc_video.sh <video.mp4> [thoi_luong_mong_doi_giay]
V="$1"; EXP="${2:-}"
[ -f "$V" ] || { echo "LOI: không thấy file $V"; exit 1; }
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V")
RES=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 "$V")
HASA=$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$V" | head -1)
VOL="khong_co_am_thanh"
if [ -n "$HASA" ]; then
  VOL=$(ffmpeg -v info -i "$V" -af volumedetect -f null - 2>&1 | grep mean_volume | sed 's/.*mean_volume: //')
fi
GRID="${V%.*}_qc.jpg"
ffmpeg -v error -y -i "$V" -vf "fps=6/$(python3 -c "print(max(float('$DUR'),1))"),scale=270:-1,tile=6x1" -frames:v 1 "$GRID"
echo "FILE=$V"
echo "THOI_LUONG=${DUR}s  DO_PHAN_GIAI=$RES  AM_THANH=$VOL"
echo "LUOI_KHUNG_HINH=$GRID  (đọc ảnh này để soi: đúng vật, đúng tay/đồng hồ, mặt không méo, không chữ lạ, không con vật)"
LOI=0
if [ -n "$EXP" ]; then python3 -c "import sys; sys.exit(0 if abs(float('$DUR')-float('$EXP'))<=1.5 else 1)" || { echo "CANH_BAO: thời lượng lệch so với ${EXP}s"; LOI=1; }; fi
[ -z "$HASA" ] && { echo "CANH_BAO: không có âm thanh"; LOI=1; }
if [ -n "$HASA" ]; then python3 -c "import sys; v=float('$VOL'.split()[0]); sys.exit(0 if v>-40 else 1)" 2>/dev/null || { echo "CANH_BAO: âm thanh quá nhỏ/gần như im lặng ($VOL)"; LOI=1; }; fi
# Nếu máy có whisper (tuỳ chọn) thì chép lời để so thoại
if command -v whisper >/dev/null 2>&1 && [ -n "$HASA" ]; then
  NN=$(python3 "$(dirname "$0")/ngon_ngu.py" "$V" whisper 2>/dev/null); [ -n "$NN" ] || NN=vi   # 27/11: kênh tiếng Mông Cổ → mn
  whisper "$V" --language "$NN" --model small --output_format txt --output_dir "$(dirname "$V")" >/dev/null 2>&1 && echo "LOI_THOAI=$(cat "${V%.*}.txt" 2>/dev/null)"
fi
exit $LOI

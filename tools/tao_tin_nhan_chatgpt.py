#!/usr/bin/env python3
"""Ghép tin nhắn đầu tiên gửi ChatGPT: HUONG-DAN-CHATGPT.md + thẻ nhân vật + kịch bản đã duyệt.
Dùng: python3 tools/tao_tin_nhan_chatgpt.py <data/kich-ban/NGAY.json> <KB_id> <out.txt>
Kênh lấy từ trường "kenh" của kịch bản (K1/K2/K3) → thẻ nhân vật, giọng, hashtag của kênh đó.
"""
import json, re, sys

def kenh_cua(cfg, ma):
    for k in cfg["cac_kenh"]:
        if k["ma"] == ma: return k
    raise SystemExit(f"Không có kênh {ma} trong config/kenh.json")

def main(kb_file, kb_id, out):
    cfg = json.load(open("config/kenh.json", encoding="utf-8"))
    guide = open("chatgpt/HUONG-DAN-CHATGPT.md", encoding="utf-8").read()
    # bỏ phần ghi chú cho agent ở đầu file (các dòng bắt đầu bằng '>')
    guide = "\n".join(l for l in guide.splitlines() if not l.startswith(">"))
    data = json.load(open(kb_file, encoding="utf-8"))
    kb = next(k for k in data["kich_ban"] if k["id"] == kb_id)
    ma_kenh = kb.get("kenh") or kb.get("kenh_de_xuat") or "K1"
    kenh = kenh_cua(cfg, ma_kenh)
    card_md = open(kenh["nhan_vat_file"], encoding="utf-8").read()
    m = re.search(r"```\n(.*?)```", card_md, re.S)
    card = m.group(1).strip() if m else card_md
    if "{{" in card:
        print("CANH_BAO: thẻ nhân vật còn chỗ trống {{...}}. Hãy chốt nhân vật trước khi sản xuất.", file=sys.stderr)
    fields = ["tieu_de", "noi_dau", "cong_thuc", "truoc", "sau", "c1_hanh_dong", "c1_thoai",
              "c2_hanh_dong", "c2_thoai", "caption", "an_toan"]
    kb_txt = "\n".join(f"- {f.upper()}: {kb.get(f, '')}" for f in fields)
    kb_txt += ("\n\nGIỮ NGUYÊN VĂN thoại C1/C2 ở trên (chỉ sửa chính tả; không gọi tên dung môi/hoá chất nhạy cảm trong Script, không thêm câu xin thả tim/chia sẻ)."
               " Bây giờ làm LƯỢT 1: trả về đủ 8 khối.")
    msg = (guide.replace("{{TEN_KENH}}", kenh["ten_kenh"])
                .replace("{{GIONG}}", kenh["giong"])
                .replace("{{HASHTAG_KENH}}", kenh["hashtag_kenh"])
                .replace("{{THE_NHAN_VAT}}", card)
                .replace("{{KICH_BAN}}", kb_txt))
    open(out, "w", encoding="utf-8").write(msg)
    print("DA_TAO", out, len(msg), "ky tu", "| kênh", ma_kenh)

if __name__ == "__main__":
    main(*sys.argv[1:4])

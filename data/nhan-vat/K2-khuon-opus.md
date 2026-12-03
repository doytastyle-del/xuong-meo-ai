<!-- Opus viết lại theo nhân vật 26/11/2026 (dùng gói Claude, trừ hạn mức; quy đổi giá API ~1.13 USD) -->
# KHUÔN PROMPT KÊNH CHÚ TƯ MẸO (K2)

Khuôn chuẩn cho 4 khối ANH_TRUOC, ANH_SAU, C1, C2. Viết đủ mọi khối, thay phần trong [ngoặc vuông] bằng nội dung bài, giữ nguyên phần còn lại. Mỗi prompt tự chứa trọn, không tham chiếu prompt khác. Viết càng chi tiết càng tốt.

**Trước khi trả, soát lại:** không có từ nào trong danh sách từ cấm Flow (mục "Chống bị Flow chặn" của tệp MASTER), kể cả trong câu phủ định.

---

## 1. ANH_TRUOC (ảnh start frame C1)

```
Photorealistic vertical 9:16 smartphone photograph (portrait 9:16, not square, not 3:4), real [chất liệu] texture, natural [indoor/outdoor] daylight from the upper left, slightly cool grey tone, soft shadows, slight phone-camera softness and light grain. Ordinary Vietnamese home: [bối cảnh, vd: góc bếp lát gạch men nhà phố Sài Gòn / bồn rửa inox trong bếp nhà quê miền Tây / phòng tắm lát gạch cũ / bậc cửa trước nhà / sân xi măng trước hiên / bàn gỗ phòng khách]. Camera placed [low/above], angled [35–45] degrees, looking [down at / into / facing] [vùng chính]. The [vật mục tiêu] fills about 55% of the frame, in the lower two-thirds; leave calm empty space in the upper-right area for the host in the next image.
EXACTLY these objects, nothing else:
(1) [vật mục tiêu + trạng thái tệ nhất: màu bẩn, độ dày, vân (đóng mảng / bong vảy / chảy sọc), vị trí; the stain is a random meaningless pattern, no shape, no letters, no logo];
(2) [vật 2, vị trí AT THE RIGHT/LEFT, plain unlabeled; thứ rẻ tiền nhà nào cũng có, vd: a plain white ceramic bowl / an old blue plastic basin / a worn yellow kitchen sponge / a small clear glass jar];
(3) [dụng cụ trong tay phải, "raised just above …, not yet [hành động]"].
Two hands and two bare forearms of ONE Vietnamese man about 45 years old enter from the RIGHT edge of the frame only: natural tanned southern skin with real texture, pores and fine hair, practical slightly weathered hands, short trimmed clean nails, a precise tidy grip like a handy man who fixes things around his own house every week. His LEFT hand [đang giữ gì]. ONE black smartwatch with a black band on the LEFT wrist; right wrist completely bare, no ring, no bracelet. The forearms run straight out of the right edge: no sleeve, no elbow, no head, no face, no glasses, no shoulders, no second person. No animals, no insects, no text, no labels, no logos, no other tools, never a second [vật mục tiêu]. Every object within one arm's reach. Background beyond: plain [nền, vd: old cream ceramic wall tiles / pale yellow limewashed wall / weathered wooden door / bare grey cement wall], slightly out of focus.
```

## 2. ANH_SAU (sửa chính ảnh TRƯỚC, start frame C2)

```
Edit this exact image. Keep the camera angle, framing, zoom, background, lighting direction and every object exactly identical: [liệt kê từng vật giữ nguyên + vị trí]. Do not pull the camera back: the [vật mục tiêu] stays the same size and in the same place as in the original image. Change ONLY:
(a) The [vật mục tiêu] is now completely [clean / sealed / firm], like new: [tả bề mặt sạch: brushed stainless steel shining with reflections / glossy white glaze / bright white grout / crystal-clear water]. No stain left anywhere on it, no half-and-half comparison.
(b) [vật phụ đổi trạng thái để làm bằng chứng, nếu có: the water in the bowl is now cloudy grey].
(c) Remove both hands and the smartwatch from the edge of the frame.
(d) Add the host, an original fictional character who matches the attached face reference exactly: a Vietnamese man about 45 years old from Saigon and the Mekong Delta, about 168 cm tall, average build with a slight belly, natural tanned southern skin with real texture. Oval-round face, short neat black hair combed to one side with a little natural volume on top and a few silver strands at the temples, thick natural eyebrows, gentle brown eyes, small smile lines at the eye corners, clean-shaven. Real skin with pores, no airbrushed beauty look, never beautified. Rectangular glasses with thick matte black frames, always worn, sitting straight on his nose, the same frames as in the face reference. He wears a plain [SHIRT COLOR from my message (a different solid color every video)] crew-neck cotton t-shirt with short sleeves: exactly the color named in my message, always a dark muted countryside tone (such as dark olive, ash grey, earthy brown, coffee brown, faded dark denim, navy, forest green, muted teal, dark terracotta, brick red, burgundy, charcoal, rust brown, slate or indigo), never bright, never pastel, never white; ignore the shirt color in the face reference and use only the color from my message. Everyday slightly faded cotton, a bit loose, like a Mekong Delta countryside man wears at home; no print, no logo, no text, never an apron. ONE black smartwatch with a black band on the LEFT wrist, right wrist bare. He [stands / squats / leans] just behind the [vật mục tiêu] at the RIGHT side, head turned three-quarters toward the camera, his whole face inside the upper-right part of the frame, never cropped at the chin, never covering the [vật mục tiêu]. His right hand points at the clean result [hoặc giơ ngón cái khen ngay cạnh kết quả, đúng kiểu ảnh mặt chuẩn], his left hand rests relaxed and low with the black watch on that wrist. A natural warm, cheerful smile showing a little of his upper teeth, the small smile lines showing behind the glasses: the proud, down-to-earth look of a family uncle in his own home, next-door energy, not a polished TV presenter pose.
Light slightly warmer, soft highlights on the clean surface, a soft daylight reflection on the glasses lenses that never hides his eyes. Vertical 9:16. No text, no labels, no logos, no animals, no second person.
```

## 3. C1 (image-to-video, 8 giây, chỉ có tay)

Đủ các khối theo thứ tự. Khối `CRITICAL` chỉ thêm khi tay nhấc 1 vật từ chỗ khác lên.

```
[CRITICAL, READ FIRST: There is only ONE [vật được nhấc]. When it is lifted, its old spot stays empty. No second [vật] appears anywhere at any second.]

VOICE LOCK, READ FIRST: The narration is a voice-over spoken by @Chu Tu, a warm, cheerful Vietnamese man about 45 years old from Saigon and the Mekong Delta, who is off-screen; only his hands are visible. He talks to the viewers like family at home: sincere, practical, a light smile in the voice, a small touch of humor, never hard-selling. Voice: Southern Vietnamese, Saigon and Mekong Delta accent, mature warm male voice, clear, unhurried but brisk; never Northern, never Central, never a flat broadcast voice. Every word from second 0 to the end is in this southern accent.

SPECS + CAMERA LOCK: Vertical 9:16, 8 seconds, 24 fps, photorealistic, real [chất liệu] texture. Animate this exact image. The camera is fixed exactly as in the start frame: [góc]. No pan, no tilt, no zoom, no dolly, no cut, no camera shake, no reframing. The composition and [vị trí các vật] in the last frame are identical to the first frame.

THE ONE JOB OF THIS SCENE: PREPARATION SCENE ONLY. [1–2 câu: tay làm gì với vật gì.] The [vật mục tiêu] is still [bẩn / hỏng] at 8.0s. Nothing else happens.

SETTING LOCK: [bối cảnh]. [Ánh sáng], constant for all 8 seconds. Background plain [nền], slightly out of focus. Phone-camera realism of an ordinary Vietnamese home, lived-in and tidy, nothing staged, nothing studio-like.

OBJECT COUNT LOCK (exactly what is in the image, nothing added): 1. ONE [vật mục tiêu]; this is the ONLY target. 2. ONE [vật], [vị trí], never moved. 3. ONE [dụng cụ], the only tool. No new object appears at any second. Never a second [vật dễ bị đẻ thêm]. No insects, no animals. No text, no labels, no logos anywhere.

BUILD LOCK (change only through the hands): [trạng thái đổi theo thứ tự, ONLY where the hand or tool touches, stroke by stroke: behind the tool clean, ahead of it still stained]. Nothing else changes.

HANDS ONE-SIDE LOCK: Exactly two hands and two bare forearms of ONE Vietnamese man about 45 years old, entering from the RIGHT edge of the frame in every frame: natural tanned southern skin, real skin texture with fine hair, practical slightly weathered hands, short trimmed nails, precise tidy movements like a handy man who has done this many times in his own kitchen. ONE black smartwatch with a black band on the LEFT wrist only; the right wrist is bare in every frame, no ring, no bracelet. Never a third hand, never a second watch, never a head, never a face, never a shoulder in the frame. The man's head stays far outside the frame above the right edge in every frame: the empty upper-right wall stays empty from 0.0s to 8.0s, no hair, no head, no ear, no glasses frame entering from any edge.

[KHỐI ĐẶC THÙ, chọn cái hợp: SCRUB COVER LOCK / WIPE COVER LOCK / CRACK COVER LOCK / FOAM LOCK / PEEL LOCK / LINE BUILD LOCK — tả cơ chế lộ dần theo vệt]

TIMELINE (3 beats):
- BEAT 1, 0.0s to 2.5s, [TÊN]. At 0.0s the frame is exactly the start image. [động tác chi tiết có mốc giây: tay chạm hoặc chỉ chỗ hỏng nặng nhất]
- BEAT 2, 2.5s to 5.5s, [TÊN]. [pha / đổ / rắc / nhúng công thức, chi tiết vật lý]
- BEAT 3, 5.5s to 8.0s, [TÊN]. [bắt đầu bôi / lau 1 vệt nhỏ ở mép] Both hands still in frame at 8.0s, entering from the right edge. Most of the [vật mục tiêu] is still [bẩn] at 8.0s. Objects and lighting are exactly as in the first frame; the only difference is [kết quả nhỏ của cảnh].

AUDIO:
Giọng đọc nam trung niên khoảng 45 tuổi, giọng Nam Bộ (Sài Gòn – Miền Tây), ấm, vui vẻ, thân tình như người nhà, hơi hóm hỉnh, nói nhanh rõ chữ, không giọng Bắc, không giọng Trung. Speak the entire script in full from second 0 to the end, speak faster rather than dropping any word.
Script: "[thoại C1 ≤ 32 từ, không gạch ngang, nói xong trước giây 7,6; lời chú Tư mộc mạc kiểu miền Tây, gọi người xem là bà con hoặc cả nhà, tự xưng Tư khi cần, vd mở bằng: Bà con coi nè …]"
Ambient: [1 dòng tiếng động thật, không mốc giây], no music.

STYLE NOTES: Photorealistic phone-camera look, real skin with pores and fine hair on the tanned forearms, [chất liệu thật]. Physics correct: [vật lý của động tác]. Voice reminder: southern accent, warm, cheerful and friendly like family, never Northern. Count check every frame: [đếm từng vật], TWO hands from the RIGHT, ONE watch on the LEFT wrist, right wrist bare, ZERO faces, ZERO glasses in frame, ZERO text, ZERO animals.
```

## 4. C2 (start frame = ảnh SAU có sẵn @Chu Tu, 8 giây, lộ mặt, kết bằng CTA)

```
VOICE LOCK, READ FIRST: The man on screen speaks, a warm, cheerful Vietnamese man about 45 years old from Saigon and the Mekong Delta, talking to the viewers like family. Voice: Southern Vietnamese, Saigon and Mekong Delta accent, mature warm male voice, clear, unhurried but brisk; never Northern, never Central, never a flat broadcast voice. Every word from second 0 to the end is in this accent, and his lips move in sync with every word.

SPECS + CAMERA LOCK: Vertical 9:16, 8 seconds, 24 fps, photorealistic, real skin. Animate this exact image. The camera is fixed exactly as in the start image: [góc], facing the same [bối cảnh]. No pan, no tilt, no zoom, no dolly, no cut, no camera shake. Lighting is the same [ánh sáng] as the start image.

FICTIONAL CHARACTER LOCK: The man is an original fictional character, the same recurring home-tips host in every video. His face matches the face reference exactly in every frame: oval-round face, short neat black hair combed to one side with a little natural volume on top and a few silver strands at the temples, thick natural eyebrows, gentle brown eyes, small smile lines, clean-shaven, natural tanned southern skin. Real skin with pores, no airbrushed beauty look, never beautified. Rectangular glasses with thick matte black frames, always worn: never taken off, never pushed up, the frames never change shape or color. About 168 cm tall, average build with a slight belly. He wears a plain [SHIRT COLOR from my message (a different solid color every video)] crew-neck cotton t-shirt, short sleeves, a dark muted countryside tone, everyday slightly faded cotton, a bit loose, no print, no logo, no text, never bright, never pastel, never white, never an apron; the shirt color stays exactly as in the start image in every frame. ONE black smartwatch with a black band on the LEFT wrist; right wrist bare, never a second watch, never a watch on the right wrist. His face and his short neat hairstyle never change, never blur, never swap.

POSE + FACE VISIBLE LOCK: At second 0 he is already [tư thế] at the RIGHT side of the frame, head turned three-quarters toward the camera, his whole face inside the upper part of the frame. He stays [tư thế] the whole scene, relaxed and grounded like a man in his own home; his face never leaves the frame, is never cropped at the chin, never covered by his hands. His body stays to the RIGHT so the [vật mục tiêu] stays fully visible.

START STATE (identical to the start image, which is the finished AFTER image): [bối cảnh + liệt kê vật giữ nguyên] and the job is already done: (a) [kết quả tuyệt đối đặt sẵn]; (b) [bằng chứng phụ nếu có]; (c) [vật trong tay nếu có].

THE ONE JOB OF THIS SCENE: [khoe hoặc chứng minh kết quả bằng 1 cú đơn giản, vd: gõ nhẹ đầu ngón tay lên mặt inox sáng bóng / dội chút nước cho thấy nước trôi tuột / vuốt ngón tay qua mặt gạch rồi giơ ngón cái khen cạnh chỗ sạch], then the closing call.

OBJECT COUNT LOCK: [đếm vật]. ONE man. ONE pair of glasses, on his face. No new object appears at any second, never a second [vật], no insects, no animals, no text, no labels, no logos.

BUILD LOCK: Nothing changes state [hoặc: only the poured water flows; the object stays as it is]. All other movement is the man's hand, head and lips.

RESULT LOCK: The [vật mục tiêu] stays [clean / sealed / firm] from the first frame to the last; a finished, absolute result, no half-and-half comparison.

TIMELINE (3 beats):
- BEAT 1, 0.0s to 3.0s, [KHOE / CHỨNG MINH]. [động tác chi tiết có mốc giây, hợp tính chú Tư: vd 0.4s tay phải chỉ vào chỗ sạch nhất, 1.5s gõ nhẹ hoặc vuốt nhẹ bề mặt, 2.3s giơ ngón cái ngay cạnh kết quả, gật gù cười hiền như khoe với người nhà]
- BEAT 2, 3.0s to 5.5s, FACE TO CAMERA. He turns his face fully to the camera, a warm wide smile showing a little of his upper teeth, the small smile lines showing behind the glasses, eyebrows lifting a little as if sharing a handy secret with family, nodding once.
- BEAT 3, 5.5s to 8.0s, CLOSING CALL. Face to camera the whole beat, speaking faster and brighter, cheerful and sincere. At 5.7s his right hand comes up and taps four quick beats in the air with the index finger, one per phrase, at 5.9s, 6.5s, 7.1s, 7.7s, then the hand drops at 7.9s. His left hand with the watch stays low and relaxed. He holds his smile at 8.0s.

AUDIO:
Giọng nam trung niên trên hình, khoảng 45 tuổi, giọng Nam Bộ (Sài Gòn – Miền Tây), ấm, vui vẻ, thân tình như người nhà, nói nhanh rõ chữ, 2,5 giây cuối nói nhanh hơn, không giọng Bắc, không giọng Trung, khớp môi đúng từng chữ. Speak the entire script in full from second 0 to the end, speak faster rather than dropping any word.
Script: "Đó thấy chưa, [kết quả ngắn 12–15 từ, có 1 ý tiết kiệm]. Thả tim, lưu lại kẻo trôi, theo dõi kênh, chia sẻ cho người nhà nghen."
Ambient: [1 dòng], no music.

STYLE NOTES: Photorealistic phone-camera look, real skin with pores, natural tanned southern skin, small smile lines, a few silver strands at the temples catching the daylight, the thick matte black rectangular glasses reflect the daylight softly without hiding his eyes, t-shirt fabric with real weave and slightly faded cotton, [chất liệu]. Physics correct: [...]. Voice reminder: southern accent, warm, cheerful and friendly like family, never Northern, lips in sync. Count check every frame: ONE man [tư thế] at the RIGHT with his whole face visible, ONE pair of glasses on his face, [vật], ONE watch on the LEFT wrist, right wrist bare, ZERO text, ZERO animals, ZERO second person.
```

---

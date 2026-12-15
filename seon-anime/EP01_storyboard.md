# 《선(線)》 1화 「금빛 실」 — 컷별 콘티 & AI 프롬프트 세트

- 목표 길이: 약 5분 (49컷)
- 화면비: 16:9 (쇼츠용은 편집 단계에서 9:16로 재크롭)
- 작업 순서: **캐릭터 레퍼런스 고정 → 컷별 이미지 생성 → 이미지를 영상으로 → 편집·자막·사운드**

---

## 0. 작업 전에 꼭 읽기

### 0-1. 제작 원칙
1. **이미지 먼저, 영상은 나중에.** 모든 컷은 이미지로 먼저 뽑고, 마음에 드는 이미지를 영상 툴(Kling, Hailuo, Veo, Seedance, Runway 등)의 "이미지 → 영상" 기능에 넣으세요. 텍스트만으로 영상을 바로 만들면 그림체와 얼굴이 매번 달라져요.
2. **캐릭터 레퍼런스는 한 번 만들고 계속 재사용.** 아래 1장의 캐릭터 시트를 먼저 만들고, 이후 모든 컷에서 이미지 툴의 캐릭터 레퍼런스 기능(예: Midjourney의 캐릭터/옴니 레퍼런스)에 그 이미지를 넣으세요.
3. **글자는 AI로 만들지 말 것.** 문자 메시지, 뉴스 자막, 간판, 타이틀은 AI가 한글을 잘 못 써요. 빈 화면으로 생성하고 편집 프로그램에서 글자를 얹으세요. 프롬프트에 `no text` 를 넣어둔 이유예요.
4. **컷당 3~5번 생성은 기본.** 제일 좋은 것만 골라 쓰세요. 1화 기준 이미지 150~250장, 영상 100~150회 생성 정도를 예상하면 돼요.
5. **영상 프롬프트는 짧게, 동작 하나만.** "카메라가 천천히 다가간다 + 머리카락이 바람에 날린다"처럼 한 컷에 움직임 1~2개만 지시해야 깨짐이 적어요.

### 0-2. 공통 스타일 태그 (모든 이미지 프롬프트 끝에 붙이기)

**[STYLE] 현실 장면용**
```
anime style, modern Seoul, cinematic lighting, highly detailed background, soft film grain, shallow depth of field, dramatic composition, theatrical anime film quality, no text, no watermark --ar 16:9
```

**[SEONGYE] 선계(정신세계) 장면용** — 레퍼런스 영상 느낌
```
anime style, surreal spirit realm, blood-red sky, endless field of glowing threads stretching to the horizon, golden light particles, floating embers, volumetric god rays, epic scale, high contrast gold and crimson palette, cinematic, no text, no watermark --ar 16:9
```

**[CHIBI] 코믹 데포르메 컷용**
```
super deformed chibi anime style, exaggerated comedic expression, simple pastel background, speed lines, no text --ar 16:9
```

**네거티브 프롬프트 (지원하는 툴에서)**
```
text, letters, watermark, logo, extra fingers, deformed hands, blurry face, 3d render, photorealistic, western cartoon
```

### 0-3. 실(線) 색깔 규칙 — 모든 컷에서 통일
| 실 | 프롬프트 표현 |
|---|---|
| 성공 (금) | `glowing golden thread, warm gold light, shimmering` |
| 실패 (적) | `frayed crimson red thread, snapping, flickering` |
| 파괴 (흑) | `writhing black thread like smoke and ink, dark aura, red sparks` |

---

## 1. 캐릭터 레퍼런스 시트 (가장 먼저 만들기)

각 캐릭터마다 **정면 / 3/4 측면 / 전신** 3장을 뽑아 고정하세요.

### 차선우 (28, 주인공)
```
character design sheet, Korean man age 28, messy black hair with long fringe partly covering eyes, tired eyes with faint dark circles, slim build, sharp jawline, wearing a faded navy hoodie over white t-shirt, black jeans, worn white sneakers, slightly slouched posture, front view, three-quarter view and full body, plain light gray background, anime style, clean lineart, theatrical anime film quality, no text
```
- **면접 의상 버전:** `wearing a cheap slightly oversized black suit, loose tie` 로 의상 부분 교체
- **각성 버전:** `right eye iris glowing gold with fine thread-like patterns, faint golden light trailing from the eye` 추가

### 차정만 (58, 아버지)
```
character design sheet, Korean man age 58, short gray hair, kind wrinkled face, light stubble, warm smile, sturdy build, wearing a navy factory work jumpsuit with rolled sleeves, oil-stained hands, front view, three-quarter view and full body, plain light gray background, anime style, clean lineart, theatrical anime film quality, no text
```

### 백무현 (50대, 빌런)
```
character design sheet, Korean man in his mid 50s, slicked-back black hair with silver streaks, thin rimless glasses, gentle polite smile with cold eyes, tall and lean, wearing an immaculate charcoal three-piece suit, black leather gloves, a small black thread-shaped tie pin, front view, three-quarter view and full body, plain light gray background, anime style, clean lineart, theatrical anime film quality, no text
```

### 단역 (필요할 때만)
- **면접관:** `middle-aged Korean male interviewer, bored expression, gray suit, reading glasses`
- **편의점 직원 아주머니:** `cheerful Korean woman in her 50s, convenience store uniform vest, permed hair`
- **꽃다발 남자:** `nervous young Korean man in his 20s, neat shirt, holding a large rose bouquet, sweating`
- **비서:** `young Korean woman secretary in black suit, holding a black umbrella, expressionless`

---

## 2. 컷별 콘티

> 표기: **[컷번호] 시작 시각 · 길이 · 샷 크기**
> 샷 크기: ECU(초접사) / CU(클로즈업) / MS(미디엄) / WS(풀샷) / EWS(초광각)

---

### ① 콜드 오픈 (0:00 ~ 0:22)
**BGM:** 저음 드론 → 웅장한 타악기 빌드업 / **톤:** 레퍼런스 영상 그대로

**[C01] 0:00 · 4초 · ECU**
- 화면: 붉은 하늘을 배경으로 금빛 실 한 가닥이 팽팽하게 떨린다.
- 소리: 현악기 줄을 튕기는 듯한 "팅—" 하는 고음.
- 이미지: `extreme close-up of a single glowing golden thread vibrating in the air, tiny golden sparks falling from it, blurred crimson sky background, [SEONGYE]`
- 영상: `the thread vibrates and hums, sparks drift down slowly, subtle camera push in`

**[C02] 0:04 · 5초 · WS**
- 화면: 정장 차림의 선우가 금빛 실을 칼처럼 쥐고 서 있다. 맞은편에는 검은 실들이 거대한 파도처럼 몰려온다.
- 이미지: `Cha Seon-woo in a black suit standing on a vast plain, holding a glowing golden thread like a sword in a low stance, facing a giant wave of writhing black threads rushing toward him, wind blowing his hair and jacket, back three-quarter view, [SEONGYE]`
- 영상: `the wave of black threads surges forward, he raises the golden thread, his jacket flaps violently in the wind`

**[C03] 0:09 · 4초 · MS**
- 화면: 금빛 실과 검은 실이 정면으로 충돌. 금색 섬광과 불꽃이 원형으로 터진다.
- 소리: 금속 충돌음 + 폭발음.
- 이미지: `golden thread and black threads clashing head-on, massive radial explosion of golden sparks and embers, shockwave ring, debris flying, [SEONGYE]`
- 영상: `explosive impact, shockwave expands outward, sparks burst toward camera, camera shake`

**[C04] 0:13 · 2초 · 플래시**
- 화면: 화면 전체가 하얗게 터진다. (편집에서 흰색 화면 + 빛 번짐 효과로 처리해도 됨)

**[C05] 0:15 · 5초 · WS**
- 화면: **하드 컷.** 형광등 켜진 평범한 회의실. 사람들이 지루하게 서류를 넘긴다. 선우는 무표정하게 앉아 있다.
- 소리: 모든 음악이 뚝 끊기고, 종이 넘기는 소리와 에어컨 소리만.
- 대사(선우 내레이션): *"믿기 힘들겠지만… 지금 이거, 회의 중이다."*
- 이미지: `ordinary corporate meeting room with fluorescent lights, several office workers in suits flipping through documents with bored faces, Cha Seon-woo in a black suit sitting at the table with a blank deadpan expression, muted desaturated colors, [STYLE]`
- 영상: `people slowly flip pages, one person sips coffee, static camera`

**[C06] 0:20 · 2초 · 타이틀**
- 화면: 검은 화면에 금빛 실이 그어지며 「線」 → 《선》 타이틀이 완성된다.
- 제작: **편집 프로그램에서 직접 제작** (금색 선 애니메이션 + 글자).

---

### ② 47번째 면접 (0:22 ~ 1:02) / 코미디
**BGM:** 가볍고 어설픈 피치카토 현악

**[C07] 0:22 · 4초 · EWS**
- 화면: 아침, 서울 도심의 유리 오피스 빌딩 외관.
- 자막(편집): `3일 전`
- 이미지: `establishing shot of a tall glass office building in downtown Seoul on a bright morning, people commuting, clear blue sky, [STYLE]`
- 영상: `slow upward tilt along the building, clouds moving`

**[C08] 0:26 · 6초 · MS**
- 화면: 면접장. 면접관 3명 중 가운데 면접관이 서류를 뒤적이며 묻는다.
- 대사(면접관): *"본인의 강점은요?"*
- 이미지: `job interview room, three interviewers sitting behind a long table, the middle middle-aged interviewer in a gray suit and reading glasses holding a resume with a bored expression, view from behind the applicant's shoulder, [STYLE]`
- 영상: `the interviewer lazily flips the resume and looks up, slight camera drift`

**[C09] 0:32 · 4초 · CU**
- 화면: 큰 정장을 입은 선우. 이마에 땀 한 방울.
- 대사(선우): *"…성실함입니다."*
- 이미지: `close-up of Cha Seon-woo in an oversized cheap black suit and loose tie, nervous forced smile, a bead of sweat on his forehead, interview room background blurred, [STYLE]`
- 영상: `a sweat drop slides down his forehead, he swallows nervously`

**[C10] 0:36 · 3초 · CU**
- 화면: 면접관이 입이 찢어질 듯 하품한다. (코믹 컷)
- 소리: 과장된 "하아아암~" 효과음.
- 이미지: `close-up of the bored middle-aged interviewer yawning hugely with exaggerated comedic expression, tears in the corners of his eyes, [STYLE]`
- 영상: `huge exaggerated yawn, glasses slide down his nose`

**[C11] 0:39 · 5초 · MS**
- 대사(면접관): *"5년 후 본인 모습은요?"*
- 화면: 면접관 질문 → 선우 얼굴로 컷.
- 이미지: C09 이미지 재사용 가능 (표정만 `blank stare` 로 교체)

**[C12] 0:44 · 4초 · CHIBI**
- 화면: 데포르메 선우가 머리를 감싸 쥐고 속으로 절규한다.
- 대사(선우 속마음): *"그걸 알면 내가 여기 있겠냐고…!"*
- 이미지: `chibi Cha Seon-woo in oversized black suit clutching his head and screaming internally, comedic despair, swirling eyes, [CHIBI]`
- 영상: `he shakes his head frantically, comedic bounce`

**[C13] 0:48 · 5초 · MS**
- 화면: 빌딩 밖으로 나오자마자 휴대폰 진동. 화면을 본다.
- 소리: "지잉—" 진동음.
- 이미지: `Cha Seon-woo in black suit walking out of a glass office building entrance, looking down at his phone with a tired face, midday city street, [STYLE]`
- 영상: `he stops walking and looks at the vibrating phone`

**[C14] 0:53 · 3초 · ECU**
- 화면: 휴대폰 화면 — 불합격 문자. "귀하의 앞날을 응원합니다" 부분 강조.
- 제작: `close-up of a smartphone screen held in a hand, blank message app interface, [STYLE]` 로 빈 화면 생성 → **편집에서 문자 내용 합성**

**[C15] 0:56 · 6초 · WS**
- 화면: 축 처진 뒷모습으로 벤치에 앉아 삼각김밥을 까는 순간, 비둘기가 김밥을 낚아채 날아간다.
- 대사(선우): *"……응원 감사합니다."*
- 이미지: `Cha Seon-woo in black suit sitting slumped on a park bench seen from behind, unwrapping a triangle rice ball, a pigeon swooping toward it, comedic timing, afternoon city park, [STYLE]`
- 영상: `a pigeon snatches the rice ball from his hand and flies away, he freezes with an empty hand`

---

### ③ 아버지의 공장 (1:02 ~ 1:42) / 따뜻함
**BGM:** 잔잔한 피아노 + 어쿠스틱 기타

**[C16] 1:02 · 5초 · EWS**
- 화면: 노을 지는 서울 외곽 공장 골목. 작은 공장 하나에 불이 켜져 있다.
- 이미지: `narrow industrial alley on the outskirts of Seoul at sunset, small old factories with rolling shutters, one small factory glowing with warm light inside, orange and purple sky, nostalgic atmosphere, [STYLE]`
- 영상: `slow pan across the alley, warm light flickers, birds fly across the sunset`

**[C17] 1:07 · 6초 · MS**
- 화면: 아버지가 기름 묻은 손으로 은빛 부품을 들어 자랑스럽게 보여준다.
- 대사(아버지): *"선우야, 이게 우리 집 인생 역전이다."*
- 이미지: `Cha Jeong-man in navy work jumpsuit proudly holding up a small shiny metallic battery component with oil-stained hands, beaming smile, cluttered small factory interior with machines and tools, warm sunset light through the window, [STYLE]`
- 영상: `he lifts the part into the light, it gleams, he grins widely`

**[C18] 1:13 · 5초 · MS**
- 화면: 선우가 나무 상자에 앉아 컵라면을 먹으며 투덜대지만 웃고 있다.
- 대사(선우): *"그 말만 열 번째예요, 아빠."*
- 이미지: `Cha Seon-woo in navy hoodie sitting on a wooden crate in a small factory eating cup ramen, rolling his eyes but smiling, steam rising from the cup, warm golden light, [STYLE]`
- 영상: `he slurps noodles and smirks, steam rises`

**[C19] 1:18 · 6초 · MS 투샷**
- 화면: 아버지가 웃으며 선우 머리를 헝클어뜨린다. 선우가 "아 쫌!" 하고 피한다.
- 이미지: `father in work jumpsuit playfully ruffling his son's messy hair, son in hoodie holding a cup ramen and dodging with an annoyed but happy face, small factory interior at sunset, heartwarming, [STYLE]`
- 영상: `the father ruffles the son's hair, the son pulls away laughing`

**[C20] 1:24 · 4초 · ECU**
- 화면: 아들을 바라보는 아버지의 눈동자에 **아주 잠깐** 금빛이 스친다. (복선)
- 이미지: `extreme close-up of an older man's kind eye with wrinkles, a faint golden glint flickering in his iris, reflection of a young man in the eye, [STYLE]`
- 영상: `a subtle golden light flickers across the iris for a moment and fades`

**[C21] 1:28 · 6초 · WS**
- 화면: 부자의 뒷모습. 공장 안쪽에서 용접 불꽃이 튄다. 노을이 저문다.
- 이미지: `back view of father and son sitting side by side in a small factory doorway watching the sunset, welding sparks glowing in the dark interior behind them, long shadows, peaceful moment, [STYLE]`
- 영상: `sunset slowly fades, sparks drift, very slow camera pull back`

**[C22] 1:34 · 8초 · 전환**
- 화면: 노을이 빠르게 밤으로 바뀌고, 비가 내리기 시작한다. 골목 저편에서 헤드라이트가 다가온다.
- 소리: 피아노가 불협화음으로 끊기고 빗소리.
- 이미지: `the same industrial alley at night in the rain, wet asphalt reflecting lights, a pair of car headlights approaching from the far end, ominous mood, [STYLE]`
- 영상: `rain intensifies, headlights slowly approach and grow brighter`

---

### ④ 손님 (1:42 ~ 2:22) / 긴장
**BGM:** 낮은 첼로 + 심장박동 같은 저음

**[C23] 1:42 · 5초 · MS**
- 화면: 검은 고급 세단이 공장 앞에 멈춘다. 비서가 검은 우산을 펼친다.
- 이미지: `a sleek black luxury sedan stopping in front of a small old factory in the rain at night, a female secretary in a black suit opening a black umbrella beside the rear door, [STYLE]`
- 영상: `the car stops, the rear door opens, rain falls on the umbrella`

**[C24] 1:47 · 4초 · ECU**
- 화면: 반짝이는 검은 구두가 물웅덩이를 밟는다. 웅덩이에 비친 불빛이 일그러진다.
- 이미지: `extreme close-up of a polished black leather shoe stepping into a rain puddle, ripples distorting the reflected streetlight, [STYLE]`
- 영상: `the shoe steps down, slow motion splash and ripples`

**[C25] 1:51 · 6초 · MS**
- 화면: 공장 사무실. 백무현이 온화하게 웃으며 책상 위로 계약서를 밀어준다.
- 대사(백무현): *"사장님 기술, 저희가 세상에 알려드리겠습니다."*
- 이미지: `Baek Mu-hyeon in a charcoal three-piece suit and black gloves sitting across a cluttered old office desk, gently smiling and sliding a thick contract document toward the viewer, dim fluorescent light, rain on the window behind, [STYLE]`
- 영상: `he slides the contract forward with two gloved fingers, his smile widens slightly`

**[C26] 1:57 · 4초 · CU**
- 화면: 악수. 기름 묻은 손과 검은 장갑.
- 이미지: `close-up of a handshake between an oil-stained rough hand and a black leather gloved hand, dramatic side lighting, [STYLE]`
- 영상: `the hands clasp firmly, slow push in`

**[C27] 2:01 · 6초 · 아버지 시점**
- 화면: 세상이 흑백으로 빠지고, 계약서에서 **검은 실**이 뱀처럼 기어 나와 아버지 손목을 감는다.
- 소리: 모든 소리가 먹먹해지고 "스르륵" 하는 불길한 소리.
- 이미지: `point of view shot looking down at a contract on a desk, the world desaturated to black and white, writhing black threads like smoke and ink crawling out of the contract and coiling around a man's wrist, red sparks, horror atmosphere, [STYLE]`
- 영상: `black threads slither out of the paper and wrap around the wrist, everything else stays still`

**[C28] 2:07 · 3초 · ECU**
- 화면: 아버지의 얼굴이 굳는다. 식은땀.
- 이미지: `extreme close-up of an older Korean man's face frozen in shock, cold sweat, pupils shrinking, dim light, [STYLE]`
- 영상: `his pupils contract, sweat runs down his temple`

**[C29] 2:10 · 7초 · CU**
- 화면: 백무현이 몸을 기울여 아버지에게만 들리게 속삭인다. 안경 렌즈에 검은 실이 비친다.
- 대사(백무현): *"오랜만입니다, 선생님. …여전히 보이시나 봐요."*
- 이미지: `close-up of Baek Mu-hyeon leaning forward with a polite gentle smile, his rimless glasses reflecting writhing black threads, cold eyes, dark office background, sinister atmosphere, [STYLE]`
- 영상: `he leans in slowly, the black threads swirl in the reflection of his glasses`

**[C30] 2:17 · 5초 · WS**
- 화면: 백무현이 우산 아래로 떠난다. 창 너머로 그를 바라보는 아버지의 실루엣.
- 이미지: `wide shot of Baek Mu-hyeon walking away under a black umbrella in the rainy night alley, seen through the factory office window, silhouette of a man standing still inside, [STYLE]`
- 영상: `he walks away into the rain, the car's red tail lights fade`

---

### ⑤ 무너지는 날 (2:22 ~ 3:02) / 비극
**BGM:** 슬픈 피아노 단선율 → 무음

**[C31] 2:22 · 5초 · MS**
- 화면: 어두운 거실. TV에서 뉴스가 나온다.
- 자막(편집, TV 화면에): `[속보] 정만정밀 부도… 핵심 특허 헤일로 인베스트먼트로`
- 이미지: `dark small living room at night, the only light comes from an old TV showing a news broadcast screen with a blank news ticker, silhouette of a young man standing frozen in front of it, [STYLE]`
- 영상: `TV light flickers on his face, he drops his phone`

**[C32] 2:27 · 6초 · WS**
- 화면: 텅 빈 공장. 기계마다 압류 딱지(붉은 종이)가 붙어 있다. 아버지가 혼자 서 있다.
- 이미지: `empty small factory interior, every machine covered with red seizure notice papers, cold blue morning light through dusty windows, a lone older man in a work jumpsuit standing in the middle with his back turned, desolate, [STYLE]`
- 영상: `dust particles float in the light beams, very slow push in toward the man`

**[C33] 2:33 · 4초 · MS**
- 화면: 아버지가 휘청이며 쓰러진다. 문 쪽에서 선우가 뛰어 들어온다.
- 대사(선우): *"아빠!!"*
- 이미지: `older man in work jumpsuit collapsing to his knees in an empty factory, a young man in a hoodie bursting through the door in the background running toward him, dramatic, [STYLE]`
- 영상: `the father collapses, the son sprints toward him in slow motion`

**[C34] 2:37 · 7초 · MS**
- 화면: 선우가 무릎 꿇고 아버지를 안는다. 아버지가 마지막 힘으로 선우 손을 꽉 잡는다.
- 대사(아버지, 희미하게): *"선우야… 이제… 네가 봐라."*
- 이미지: `young man in navy hoodie kneeling on the factory floor holding his collapsed father in his arms, the father weakly gripping his son's hand, tears in the son's eyes, cold light, red seizure papers in the background, [STYLE]`
- 영상: `the father's hand tightens around the son's hand, the son trembles`

**[C35] 2:44 · 6초 · ECU**
- 화면: 맞잡은 두 손. 아버지 손에서 금빛 실이 흘러나와 선우 손으로 스며든다.
- 소리: 맑은 종소리 같은 "띠잉—".
- 이미지: `extreme close-up of two clasped hands, an old wrinkled hand and a young hand, dozens of fine glowing golden threads flowing from the old hand into the young hand like liquid light, golden particles, dark background, [STYLE]`
- 영상: `golden threads flow from one hand into the other, glow intensifies`

**[C36] 2:50 · 4초 · CU**
- 화면: 선우의 오른쪽 눈동자가 금색으로 물든다.
- 이미지: `extreme close-up of a young man's right eye with tears, the iris turning from dark brown to glowing gold with fine thread-like patterns, [STYLE]`
- 영상: `gold spreads through the iris from the pupil outward`

**[C37] 2:54 · 8초 · 플래시 → 암전**
- 화면: 금빛이 폭발하듯 화면 전체를 덮고, 완전한 무음 속 암전. (2초 정적)
- 이미지: `massive radial burst of golden light filling the entire frame from the center, light rays, [SEONGYE]`
- 영상: `golden light explodes outward and fills the screen`
- 편집: 폭발 후 **검은 화면 2초 + 완전 무음**

---

### ⑥ 각성 (3:02 ~ 4:02) / 영상미 + 코미디
**BGM:** 신비로운 신스 패드 → 코미디 구간에서 경쾌하게 전환

**[C38] 3:02 · 5초 · MS**
- 화면: 병원 복도 의자에서 눈을 뜨는 선우. 오른쪽 눈이 금색으로 빛난다.
- 이미지: `Cha Seon-woo in navy hoodie slumped on a hospital corridor bench at night, slowly opening his eyes, right eye glowing gold, cold blue fluorescent light, empty corridor, [STYLE]`
- 영상: `he slowly opens his eyes, his right eye flares gold`

**[C39] 3:07 · 8초 · EWS** ★ 1화 영상미 하이라이트
- 화면: 병원 밖 밤거리. 휴대폰, 광고판, 전단지, 간판마다 금색·붉은색·검은색 실이 수천 가닥 뻗어 나와 도시 전체를 덮는다.
- 소리: 수천 명이 동시에 속삭이는 듯한 소리가 겹친다.
- 이미지: `Cha Seon-woo standing in the middle of a busy Seoul street at night, thousands of glowing threads in gold, crimson and black streaming out of every smartphone, billboard, poster and shop sign, the whole city woven with light threads, neon reflections on wet asphalt, awe-inspiring, wide shot, [STYLE]`
- 영상: `slow 180-degree orbit around him, threads ripple and flow through the city`

**[C40] 3:15 · 4초 · CU**
- 화면: 압도당한 선우가 한쪽 눈을 감싸 쥔다.
- 대사(선우): *"뭐야… 이게 다 뭐야…!"*
- 이미지: `close-up of Cha Seon-woo covering his glowing right eye with his hand, overwhelmed and panicked expression, colorful threads blurred around him, [STYLE]`
- 영상: `he staggers back and covers his eye, threads swirl around him`

**[C41] 3:19 · 5초 · MS** (코미디 ①)
- 화면: 편의점 앞 손글씨 안내판에서 **눈부신 금빛 실**이 하늘 높이 치솟는다. 직원 아주머니는 아무것도 모른 채 하품.
- 편집: 안내판 글씨 `오늘의 추천 도시락: 제육 + 계란말이` 합성
- 이미지: `front of a small convenience store at night, a handwritten chalkboard sign on a stand emitting a blinding pillar of golden light shooting into the sky, a cheerful middle-aged female clerk in a store vest yawning obliviously next to it, comedic contrast, [STYLE]`
- 영상: `the golden pillar of light blazes upward, the clerk yawns and scratches her head`

**[C42] 3:24 · 3초 · CU**
- 대사(선우, 무표정): *"…저게 왜 대박이야?"*
- 이미지: `close-up of Cha Seon-woo with a completely deadpan expression, golden light reflecting on his face, [STYLE]`

**[C43] 3:27 · 5초 · MS** (코미디 ②)
- 화면: 거대한 장미 꽃다발을 든 남자가 긴장해서 심호흡. 꽃다발에서 붉은 실이 나오다가 "툭" 끊어진다.
- 소리: 실 끊어지는 "틱."
- 이미지: `nervous young man in a neat shirt holding a huge rose bouquet on a night street, taking a deep breath, a frayed crimson red thread extending from the bouquet and snapping in the middle, [STYLE]`
- 영상: `the red thread snaps and the broken ends fall, he is unaware and fixes his hair`

**[C44] 3:32 · 3초 · MS**
- 대사(선우, 진지하게 어깨를 잡으며): *"그거 하지 마세요."*
- 이미지: `Cha Seon-woo grabbing the shoulder of the nervous man with the rose bouquet, serious face, the man looking back confused, [STYLE]`

**[C45] 3:35 · 2초 · CU (임팩트 프레임)**
- 화면: **짝!** 뺨 맞는 순간. 화면 정지 + 속도선.
- 이미지: `comedic anime impact frame, Cha Seon-woo getting slapped across the face, his head snapping sideways, exaggerated speed lines, rose petals flying, [STYLE]`
- 편집: 0.3초 정지 + 화면 흔들림 + 과장된 "짝!" 효과음

**[C46] 3:37 · 5초 · WS**
- 화면: 붉은 손자국이 찍힌 뺨을 감싼 선우. 3초 뒤 멀리서 들려오는 소리.
- 소리(멀리서): *"…미안해. 우리 그만하자!"* + 꽃다발 떨어지는 소리
- 이미지: `Cha Seon-woo standing alone on a night street holding his cheek with a bright red handprint, blank expression, in the far background a tiny figure of a man kneeling with a dropped bouquet, [STYLE]`
- 영상: `he stands still, in the far background a bouquet falls to the ground`

**[C47] 3:42 · 6초 · CU** (대가 암시)
- 화면: 코에서 코피 한 방울. 선우가 닦다가 멈칫한다.
- 대사(선우): *"…근데 나 점심 뭐 먹었지?"*
- 이미지: `close-up of Cha Seon-woo with a single drop of blood running from his nose, wiping it with the back of his hand, puzzled frown, night city lights blurred behind, [STYLE]`
- 영상: `a drop of blood runs down, he wipes it and freezes in confusion`

**[C48] 3:48 · 4초 · CHIBI**
- 화면: 데포르메 선우의 머릿속에서 삼각김밥, 제육볶음, 짜장면이 날개 달고 날아간다.
- 이미지: `chibi Cha Seon-woo with a confused face, cartoon food items like a rice ball, a bowl of noodles and a plate of stir-fried pork with little wings flying away out of his head, [CHIBI]`
- 영상: `the winged food items flutter away one by one, he reaches out to catch them`

**[C49] 3:52 · 10초 · 전환 몽타주**
- 화면: 비 오는 밤, 선우가 압류된 공장으로 걸어간다. (뒷모습 → 철문 → 압류 딱지)
- 소리: 코믹 BGM이 뚝 끊기고 빗소리만.
- 이미지: `Cha Seon-woo in a hoodie walking alone toward a dark shuttered small factory in the rain at night, red seizure notices on the rusted iron gate, only one flickering streetlight, lonely and determined, back view, [STYLE]`
- 영상: `he walks slowly toward the gate through the rain, the streetlight flickers`

---

### ⑦ 엔딩 (4:02 ~ 4:50) / 훅
**BGM:** 무음 → 저음 드론 → 엔딩 직전 오케스트라 한 방

**[C50] 4:02 · 5초 · MS**
- 화면: 어둡고 어지러운 사무실. 바닥에 떨어진 서류 더미 속에서 선우가 헤일로의 인수 계약서를 줍는다.
- 이미지: `dark ransacked small factory office at night, papers scattered across the floor, Cha Seon-woo crouching and picking up a thick contract document, moonlight through the rainy window, [STYLE]`
- 영상: `he picks up the document and slowly stands`

**[C51] 4:07 · 4초 · ECU**
- 화면: 손가락이 서류를 쥐는 순간 금빛 눈이 번쩍 타오른다.
- 이미지: `extreme close-up of a young man's glowing golden right eye flaring intensely, black threads reflected in the iris, [STYLE]`
- 영상: `the golden eye flares bright, pupils contract`

**[C52] 4:11 · 6초 · FPV 돌진**
- 화면: 카메라가 서류 속으로 빨려 들어가 수천 개의 실 사이를 고속으로 통과한다.
- 소리: 터널을 빠져나가는 듯한 "쉬이이익" 바람 소리.
- 이미지: `first-person view rushing through a tunnel of countless glowing threads in gold, crimson and black, motion blur, speed lines, light at the end of the tunnel, [SEONGYE]`
- 영상: `fast forward camera flight through the thread tunnel, accelerating`

**[C53] 4:17 · 7초 · EWS** ★ 엔딩 하이라이트
- 화면: 선계. 붉은 하늘 아래 끝없이 뻗은 거대한 검은 실 위에 한 남자가 등을 보이고 서 있다. 그가 손짓하자 주변 금빛 실들이 하나씩 끊어지며 불꽃이 된다.
- 이미지: `vast surreal spirit realm under a blood-red sky, a tall man in a charcoal three-piece suit and black gloves standing with his back turned on a gigantic black thread suspended over an abyss, golden threads around him snapping and dissolving into embers as he moves his gloved hand, Cha Seon-woo small in the foreground watching, epic scale, [SEONGYE]`
- 영상: `golden threads snap one after another and burst into embers, the man's coat tails sway in the wind`

**[C54] 4:24 · 6초 · MS**
- 화면: 남자가 천천히 돌아본다. 백무현. 온화한 미소.
- 대사(백무현): *"……보이는구나."*
- 이미지: `Baek Mu-hyeon slowly turning his head over his shoulder with a gentle chilling smile, rimless glasses glinting, black threads swirling around him, embers floating, blood-red sky, [SEONGYE]`
- 영상: `he turns slowly toward the camera, glasses glint, smile widens`

**[C55] 4:30 · 3초 · ECU**
- 화면: 백무현의 눈. 안경 렌즈 너머로 선우의 모습이 비친다.
- 이미지: `extreme close-up of a man's cold eye behind rimless glasses, reflection of a young man with a glowing golden eye in the lens, black threads in the iris, [SEONGYE]`
- 영상: `his eye narrows slowly`

**[C56] 4:33 · 2초 · 암전**
- 화면: 검은 화면. "툭" 실 끊어지는 소리 하나.
- 편집: 완전 암전 + 효과음 하나

**[C57] 4:35 · 15초 · 다음 화 예고** (코미디로 마무리)
- 화면: 밝은 카페. 구만수가 회색 돌멩이를 들고 열정적으로 발표한다.
- 대사(구만수): *"반려 돌멩이 구독 서비스! 매달 새로운 돌이 찾아갑니다!"*
- 화면: 선우의 시점 — 만수의 기획서에서 실이 나오자마자 **즉시 불타서 재가 된다.**
- 대사(선우): *"……형, 이건 보지 않아도 알겠어요."*
- 자막(편집): `2화 「반려 돌멩이 구독 서비스」`
- 구만수 레퍼런스: `Korean man age 36, slightly chubby, curly permed hair, thick-rimmed glasses, colorful loud patterned shirt, overconfident grin, anime style`
- 이미지: `enthusiastic Korean man in his mid 30s with curly permed hair, thick glasses and a loud patterned shirt, holding up a plain gray rock proudly like a precious jewel, presenting in a bright cafe, a business proposal document on the table instantly bursting into flames and turning to ash, comedic, [STYLE]`
- 영상: `he holds up the rock dramatically, the document on the table bursts into flames and crumbles to ash`

---

## 3. 사운드 체크리스트

| 구간 | BGM 분위기 | 핵심 효과음 |
|---|---|---|
| ① 콜드 오픈 | 웅장한 오케스트라, 타악기 | 실 튕기는 소리, 금속 충돌, 폭발 |
| ② 면접 | 가벼운 피치카토 | 하품, 진동음, 비둘기 날갯짓 |
| ③ 공장 | 잔잔한 피아노 + 기타 | 용접 소리, 컵라면 후루룩 |
| ④ 손님 | 낮은 첼로, 심장박동 | 빗소리, 구두 물웅덩이, 실이 기어가는 소리 |
| ⑤ 무너짐 | 슬픈 피아노 → 무음 | 뉴스 소리, 쓰러지는 소리, 맑은 종소리 |
| ⑥ 각성 | 신비로운 신스 → 코믹 | 수천 개의 속삭임, 짝!, 실 끊기는 틱 |
| ⑦ 엔딩 | 무음 → 드론 → 오케스트라 | 바람 터널, 실 끊어지는 툭 |

- 음원은 **저작권 걱정 없는 소스**(유튜브 오디오 보관함, 직접 구매한 라이선스, 상업 이용이 허용된 AI 음악 툴)만 사용하세요.
- 대사 녹음: 직접 녹음하거나, 상업 이용이 허용된 AI 음성 툴을 쓰세요. **캐릭터별 목소리를 한 번 정하면 끝까지 고정**하는 게 중요해요.

---

## 4. 쇼츠로 잘라 쓸 구간

| 쇼츠 | 컷 | 길이 | 포인트 |
|---|---|---|---|
| ① "이거 회의 중이다" | C01~C06 | 약 22초 | 화려함 → 반전 개그. 채널 대표 쇼츠 |
| ② 고백 말렸다가 뺨 맞음 | C43~C46 | 약 15초 | 순수 코미디, 공유하기 좋음 |
| ③ 아버지의 마지막 선물 | C33~C37 | 약 25초 | 감동, 각성 연출 |
| ④ "보이는구나" | C52~C56 | 약 25초 | 미스터리 훅, 본편 유입용 |

---

## 5. 제작 체크리스트

- [ ] 캐릭터 시트 3명(선우, 아버지, 백무현) 완성 및 고정
- [ ] 선계 배경 레퍼런스 1장 고정 (모든 선계 컷에서 재사용)
- [ ] ① 콜드 오픈 (C01~C06)
- [ ] ② 면접 (C07~C15)
- [ ] ③ 공장 (C16~C22)
- [ ] ④ 손님 (C23~C30)
- [ ] ⑤ 무너짐 (C31~C37)
- [ ] ⑥ 각성 (C38~C49)
- [ ] ⑦ 엔딩 + 예고 (C50~C57)
- [ ] 대사 녹음 / 자막 / 한글 텍스트 합성
- [ ] BGM·효과음 믹싱
- [ ] 쇼츠 4개 재편집 (9:16)
- [ ] 썸네일: C39(실로 뒤덮인 도시) 또는 C54(돌아보는 백무현) 추천

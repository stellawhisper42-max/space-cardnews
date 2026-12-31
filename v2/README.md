# 카드뉴스 스튜디오 v2

`spec.v2.json` 하나로 릴스(1080×1920, 소리 포함)와 4:5 카드, 표지를 만든다.

```
bash v2/setup.sh
python3 v2/make_post.py requests cards/<폴더>/spec.v2.json   # 사진 요청 → commit·push → 1~2분 뒤 git pull
python3 v2/make_post.py stills   cards/<폴더>/spec.v2.json   # 01.jpg… cover.jpg sheet.jpg
python3 v2/make_post.py reel     cards/<폴더>/spec.v2.json   # 위 + reel.mp4
```

기준 예시(운영자 승인본): `cards/2027-01-04_space`, `cards/2027-01-06_mystery`, `cards/2027-01-08_whatif`

## 꼭 지킬 것
- 6장면, 총 16~18초(장면 2.5~3.6초). 도입 장 없이 2번째 장면에서 바로 답이나 가장 놀라운 사실.
- 여섯 장면의 구도가 모두 달라야 한다. 아래 구도 사전에서 서로 다른 여섯 개를 고른다. 직전 두 글의 표지 구도와도 겹치지 않는다.
- 행성 사진만 이어지는 글 금지. 사람·물건·음식·동물·생활 장면 같은 재미 요소가 세 장면 이상.
- 표지는 1초 안에 이해되는 궁금증 하나(찾기, 정체 묻기, 뜻밖의 장면). 답은 표지에 쓰지 않는다.
- 배경색도 장면마다 바꾼다(검정·남색만 이어지지 않게). 전환(`in`)은 slide·up·down·zoom을 섞는다.
- 마지막 장면은 답하기 쉬운 질문 하나 + 행동 하나(`cta`).
- 글자는 y 300~1420 안. 4:5 카드는 y 240~1590만 남는다. 출처·서명 줄은 y 1490.
- 제목 한 줄 9자 안팎, 최대 두 줄. 화면 폭(좌우 72px)을 넘지 않게 `size`를 맞춘다.
- 그림으로 그린 사람·합성은 `credit`에 "그림"·"상상 합성"을 적는다. 실제 사진은 크레딧 원문.

## 구도 사전
1 틀린 그림 찾기(같은 자리 두 장 비교) 2 확대 추적(동그라미 → 확대) 3 저울·계량기 숫자 변화 4 화면 반반 비교(지구 vs 저곳, 비·속도·크기) 5 폴라로이드 증거 사진 + 화살표 6 준비물·체크리스트 종이 7 용의자 줄 세우기(가설 캐릭터) 8 사건 파일 봉투 + 도장 9 대화창·교신 기록 10 같은 물건 수십 개 쌓기(개수 체감) 11 물건 배달·택배 상자 12 메뉴판·영수증 13 지도 + 핀 14 단면도·엘리베이터(깊이, 높이) 15 달력·시계(시간 경과) 16 게임 화면·선택지 A/B 17 신문 1면 18 사람 크기 비교(사람 옆에 거대한 것) 19 말풍선 만화 두 컷 20 표지판·경고문

## spec
```
{"series","format","signature":"@stellawhisper42","coverAt":1.6,
 "assets":{"이름":{"file":"assets/img/x.jpg","url":"원본 이미지 직접 주소","page":"원본 페이지","credit","license"}},
 "scenes":[{"role":"cover|end","dur":2.8,"in":"zoom|slide|up|down","foot":"plain","footColor":"#333","cam":{"zoom":[1,1.06],"at":[540,1000],"ease":"out"},
   "layers":[…],"text":{…},"texts":[{…}],"tags":[{"text","x","y","t"}],"credit":"…","sfx":[[1.0,"tick"]]}]}
```
`foot:"plain"`은 밝은 바탕용(아래 어두운 띠 없음). 값이 `[a,b]`면 장면 동안 a→b로 움직인다.

### layers
| type | 쓰임 |
|---|---|
| photo | 전면 사진. `focus:[cx,cy]`(0~1), `h`(세로로 담을 비율, 작을수록 확대), `at:[x,y]`, `clamp:false`, `filter`, `mask` |
| panel | 사진 조각. `src:[x0,y0,x1,y1]`, `box:[x,y,w,h]`, `frame:"polaroid"|"line"`, `rot`, `show`, `from`, `caption` |
| svg | 코드로 그린 그림(1080×1920 좌표). 속성은 작은따옴표. 아래 움직임 속성 사용 |
| icons | 같은 그림 n개가 쌓임. `n`, `cols`, `box`, `code`(0~100 좌표), `start`, `over`, `tilt` |
| rain | 비·입자. `box`, `v`(초속 px), `n`, `len`, `size`, `round`, `mask` |
| body | 천체 원반. `disc:[cx,cy,r]`, `x`, `y`, `d`, `shade`, `glow` |
| fill · grad · stars · dot · ring | 단색 · CSS 그라데이션 · 별 · 점 · 원 |

svg 움직임: `data-show='시각'`(톡 등장+소리) `data-fade='시각,길이'` `data-draw='시각,길이'`(선 그리기+소리) `data-slide='dx,dy,시각,길이'` `data-flap='초당횟수,폭'` `data-bob='초당횟수,dy,각도'` `data-num='from,to,소수자리,시각,길이'`. 움직임 속성을 붙인 요소에는 자기 transform을 두지 않고 바깥 `<g>`에 둔다.

### text
`lines`(제목), `hl`(강조할 말), `hlColor`, `size`, `top` 또는 `bottom`, `left`, `right`, `align`, `color`, `plain:true`(그림자 없음), `style:"label"`(글자 뒤 색 띠, `labelColor`), `rot`, `at`(등장 시각), `chip`, `big:{value,from,suffix,dec,size}`, `desc`, `descSize`, `cta`, `ctaCss`. 표지는 `instant:true`.

## 검수(예약 전 반드시)
`sheet.jpg`와 `01~06.jpg`를 눈으로 보고: 글자 잘림·겹침 없음, 사진 위 글자가 읽힘, 장면마다 구도가 다름, 출처 줄이 보임, 표지만 봐도 궁금함. `ffprobe`로 1080×1920·16~18초·소리 트랙 확인. 하나라도 어긋나면 고쳐서 다시 렌더한다.

# 영어 그림 낱말 퀴즈 300단어 — 매핑 설계·근거 문서

> 작성 2026-12-27 · 대상: 말랑 낱말 퀴즈 (`repos/clay-word-quiz/`, GitHub `mixqz/claw-word-quiz` `main` → GitHub Pages)
> 원본 데이터: `tools/en_pic300_content.py` · 빌드: `tools/build_en_pic_data.py` → `en-pic-data.js`, `en-imgdata-pic-1..4.js`

## 1. 목표 vs 실제

| 난이도 | 목표 | 활성 단어 | 기존 영어 81장 | 국어 그림 451 재사용 | 국어 아카이브 여분(kx) | 신규 생성 | 미생성 대기 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 쉬움 easy | 100 | 100 | 30 | 47 | 5 | 18 | 0 |
| 보통 mid | 100 | 100 | 28 | 47 | 1 | 24 | 0 |
| 어려움 hard | 100 | 100 | 23 | 45 | 1 | 31 | 0 |
| **합계** | **300** | **300** | **81** | **139** | **7** | **73** | **0** |

- **활성 300단어 · pending 0** (`en-pic-data.js` `"pending": []`) — 목표 300단어를 모두 이미지와 함께 확보했다.
- 이미지 재사용 우선: 기존 영어 그림 **81장 전부**(1회씩) + 기존 국어 그림 451장 중 **1:1 매핑 139장**(139단어) + 국어 원본 아카이브의 여분 클레이 그림 7장(7단어) + 신규 생성 **73장**(73단어) = 300.
- 신규 생성은 구독 한도 안에서 완료됐고 `energy_exhausted`·유료 결제·리셋 티켓은 없었다. `pic_clip`만 결과가 부적절해 1회 재생성(총 74회 호출, 73장 활성).
- 같은 난이도 안에서 그림·한글 뜻·혼동쌍이 겹치지 않는다. 같은 그림이 두 단어에 쓰인 경우도 없다(교차 난이도 포함 0건).

## 2. 선정 원칙

1. **눈으로 딱 보고 알 수 있는 것만** — 동물·음식·사물·자연·장소·사람·몸·옷·탈것·동작·색깔·도구를 골랐고, 추상어(예: fun, job, luck, idea)는 넣지 않았다.
2. **기존 영어 EN.words(600단어) 최우선** — 그림으로 표현 가능한 기존 영어 단어를 먼저 포함했다. 300단어 중 **230단어(77%)**가 기존 영어 단어다.
   - 기존 영어 81장 그림(en_*)이 붙어 있던 81단어는 전부 재사용.
   - 그림이 없던 기존 영어 단어 149개는 국어 그림 재사용(일부) 또는 신규 생성으로 그림을 채웠다.
3. **난이도 = 파닉스 단계 밴드** — `easy` E1~E2 · `mid` E3~E4 · `hard` E5~E6. 각 100단어로 균등 배분.
4. **국어 그림 재사용은 뜻이 1:1로 명확한 것만** — 451장 중 영단어와 정확히 같은 것만 매핑하고(139장), 맞춤법 비교용 특수 연출/추상어(예: 괜찮아, 됐다, 며칠, 금세, 없다, 깊다, 넓다, 짧다, 싹둑, 잔뜩, 시끌벅적)는 제외했다. 후보 80여 장은 눈으로 1장씩 확인했다.
5. **4지선다가 혼동 없이** — 같은 난이도 안에서 첫 글자가 겹치지 않는 3개 오답을 우선 고르고, 동의어·거의 같은 그림 쌍(`near`, 51쌍)은 오답으로도 금지했다.
6. **소리**: 300단어 전부에 단일 목소리 `Kore` 오프라인 음원 스프라이트가 붙는다(2026-12-28 전체 재녹음). `en-audio-pic-easy/mid/hard.js`(100단어씩 · MP3 24kHz mono 48kbps · clip 사이 0.30s 무음 갭 · head 100ms/tail 180ms 여유 패딩 · 활성 RMS −18dBFS 정규화)를 tier 진입 시 지연 로딩하고, `mode === 'pic'`에서는 기존 E1~E6 스프라이트보다 **`window.CWQ_EN_AUDIO_PIC`를 최우선**으로 Blob URL로 재생한다. `다시 듣기`(1.0x)·`느리게 0.75x`(`preservesPitch = true`) 모두 같은 스프라이트. 기존 E1~E6 스프라이트/Web Speech는 폴백으로만 남는다.

## 3. 재사용 매핑 근거

### 3.1 기존 영어 클레이 그림 81장 — 전부 1회씩 사용
| # | 그림 키 | 단어 | 뜻 | 난이도 |
|---:|---|---|---|---|
| 1 | `en_cot` | cot | 아기 침대 | easy |
| 2 | `en_cap` | cap | 야구 모자 | easy |
| 3 | `en_hat` | hat | 챙 넓은 모자 | easy |
| 4 | `en_dog` | dog | 개 | easy |
| 5 | `en_mat` | mat | 매트 | easy |
| 6 | `en_map` | map | 지도 | easy |
| 7 | `en_pan` | pan | 프라이팬 | easy |
| 8 | `en_pot` | pot | 냄비 | easy |
| 9 | `en_mop` | mop | 대걸레 | easy |
| 10 | `en_top` | top | 팽이 | easy |
| 11 | `en_box` | box | 상자 | easy |
| 12 | `en_fox` | fox | 여우 | easy |
| 13 | `en_log` | log | 통나무 | easy |
| 14 | `en_van` | van | 밴 | easy |
| 15 | `en_fan` | fan | 선풍기 | easy |
| 16 | `en_bus` | bus | 버스 | easy |
| 17 | `en_mug` | mug | 머그컵 | easy |
| 18 | `en_tub` | tub | 욕조 | easy |
| 19 | `en_pup` | pup | 강아지 | easy |
| 20 | `en_jug` | jug | 주전자 | easy |
| 21 | `en_cub` | cub | 새끼 곰 | easy |
| 22 | `en_hut` | hut | 오두막 | easy |
| 23 | `en_net` | net | 그물 | easy |
| 24 | `en_jet` | jet | 제트기 | easy |
| 25 | `en_web` | web | 거미줄 | easy |
| 26 | `en_gem` | gem | 보석 | easy |
| 27 | `en_wig` | wig | 가발 | easy |
| 28 | `en_bin` | bin | 쓰레기통 | easy |
| 29 | `en_fog` | fog | 안개 | easy |
| 30 | `en_yak` | yak | 야크 | easy |
| 31 | `en_shell` | shell | 조개껍데기 | mid |
| 32 | `en_moth` | moth | 나방 | mid |
| 33 | `en_duck` | duck | 오리 | mid |
| 34 | `en_sock` | sock | 양말 | mid |
| 35 | `en_rock` | rock | 바위 | mid |
| 36 | `en_ring` | ring | 반지 | mid |
| 37 | `en_king` | king | 왕 | mid |
| 38 | `en_wing` | wing | 날개 | mid |
| 39 | `en_drum` | drum | 북 | mid |
| 40 | `en_star` | star | 별 | mid |
| 41 | `en_swim` | swim | 수영하다 | mid |
| 42 | `en_lamp` | lamp | 램프 | mid |
| 43 | `en_nest` | nest | 둥지 | mid |
| 44 | `en_hand` | hand | 손 | mid |
| 45 | `en_gift` | gift | 선물 | mid |
| 46 | `en_wave` | wave | 파도 | mid |
| 47 | `en_cape` | cape | 망토 | mid |
| 48 | `en_face` | face | 얼굴 | mid |
| 49 | `en_bike` | bike | 자전거 | mid |
| 50 | `en_hike` | hike | 하이킹 | mid |
| 51 | `en_kite` | kite | 연 | mid |
| 52 | `en_pine` | pine | 소나무 | mid |
| 53 | `en_ride` | ride | 타다 | mid |
| 54 | `en_hide` | hide | 숨다 | mid |
| 55 | `en_bone` | bone | 뼈다귀 | mid |
| 56 | `en_cone` | cone | 아이스크림 콘 | mid |
| 57 | `en_rose` | rose | 장미 | mid |
| 58 | `en_rope` | rope | 밧줄 | mid |
| 59 | `en_car` | car | 자동차 | hard |
| 60 | `en_jar` | jar | 둥근 유리병 | hard |
| 61 | `en_park` | park | 공원 | hard |
| 62 | `en_barn` | barn | 헛간 | hard |
| 63 | `en_harp` | harp | 하프 | hard |
| 64 | `en_shark` | shark | 상어 | hard |
| 65 | `en_fork` | fork | 포크 | hard |
| 66 | `en_corn` | corn | 옥수수 | hard |
| 67 | `en_horn` | horn | 뿔 | hard |
| 68 | `en_storm` | storm | 폭풍 | hard |
| 69 | `en_horse` | horse | 말 | hard |
| 70 | `en_bee` | bee | 꿀벌 | hard |
| 71 | `en_tree` | tree | 나무 | hard |
| 72 | `en_sheep` | sheep | 양 | hard |
| 73 | `en_train` | train | 기차 | hard |
| 74 | `en_goat` | goat | 염소 | hard |
| 75 | `en_snow` | snow | 눈 | hard |
| 76 | `en_moon` | moon | 달 | hard |
| 77 | `en_cow` | cow | 소 | hard |
| 78 | `en_coin` | coin | 동전 | hard |
| 79 | `en_boy` | boy | 남자아이 | hard |
| 80 | `en_knife` | knife | 칼 | hard |
| 81 | `en_lamb` | lamb | 새끼 양 | hard |

### 3.2 기존 국어 클레이 그림 451장 재사용 (139장 = 139단어)
| 그림 키 | 영단어 | 뜻 | 난이도 | 기존 영어 단어였나 |
|---|---|---|---|---|
| `mama_cat_v3` | cat | 고양이 | easy | 예(뜻·그림 그대로) |
| `school_bag_v4` | bag | 가방 | easy | 예(뜻·그림 그대로) |
| `tea_cup_v3` | cup | 컵 | easy | 예(뜻·그림 그대로) |
| `pig` | pig | 돼지 | easy | 예(뜻·그림 그대로) |
| `sun` | sun | 해 | easy | 예(뜻·그림 그대로) |
| `carpet` | rug | 양탄자 | easy | 예(뜻·그림 그대로) |
| `flower_bud_v4` | bud | 꽃봉오리 | easy | 예(뜻·그림 그대로) |
| `dirt_pile_v4` | mud | 진흙 | easy | 예(뜻·그림 그대로) |
| `sit_hug` | hug | 안아주기 | easy | 예(뜻·그림 그대로) |
| `red_color_v3` | red | 빨간 | easy | 예(뜻·그림 그대로) |
| `hen` | hen | 암탉 | easy | 예(뜻·그림 그대로) |
| `egg` | egg | 달걀 | easy | 예(뜻·그림 그대로) |
| `lips_v3` | lip | 입술 | easy | 예(뜻·그림 그대로) |
| `hop_hop_v3` | hop | 깡충 뛰기 | easy | 예(뜻·그림 그대로) |
| `nodding_v3` | nod | 끄덕이기 | easy | 예(뜻·그림 그대로) |
| `jam_v4` | jam | 잼 | easy | 예(뜻·그림 그대로) |
| `candle_wax_v4` | wax | 촛농 | easy | 예(뜻·그림 그대로) |
| `bolpen_v4` | pen | 펜 | easy | 예(뜻·그림 그대로) |
| `nap_v3` | nap | 낮잠 | easy | 예(뜻·그림 그대로) |
| `dad_v4` | dad | 아빠 | easy | 예(뜻·그림 그대로) |
| `ham_v4` | ham | 햄 | easy | 예(뜻·그림 그대로) |
| `gum_v4` | gum | 풍선껌 | easy | 예(뜻·그림 그대로) |
| `taxi` | cab | 택시 | easy | 예(뜻·그림 그대로) |
| `little_kid_v4` | kid | 아이 | easy | 예(뜻·그림 그대로) |
| `turtle` | turtle | 거북이 | easy | 보충 |
| `rainbow` | rainbow | 무지개 | easy | 보충 |
| `rabbit` | rabbit | 토끼 | easy | 보충 |
| `flower` | flower | 꽃 | easy | 보충 |
| `eraser` | eraser | 지우개 | easy | 보충 |
| `toothbrush` | toothbrush | 칫솔 | easy | 보충 |
| `swing` | swing | 그네 | easy | 보충 |
| `shrimp` | shrimp | 새우 | easy | 보충 |
| `sparrow` | sparrow | 참새 | easy | 보충 |
| `stairs` | stairs | 계단 | easy | 보충 |
| `pillow` | pillow | 베개 | easy | 보충 |
| `snail` | snail | 달팽이 | easy | 보충 |
| `whale` | whale | 고래 | easy | 보충 |
| `juice` | juice | 주스 | easy | 보충 |
| `clock` | clock | 시계 | easy | 보충 |
| `snake` | snake | 뱀 | easy | 보충 |
| `key` | key | 열쇠 | easy | 보충 |
| `broom` | broom | 빗자루 | easy | 보충 |
| `orange` | orange | 오렌지 | easy | 보충 |
| `robot` | robot | 로봇 | easy | 보충 |
| `ice_v3` | ice | 얼음 | easy | 보충 |
| `pizza_v4` | pizza | 피자 | easy | 보충 |
| `strawberry_v3` | strawberry | 딸기 | easy | 보충 |
| `sailboat_v3` | ship | 배 | mid | 예(뜻·그림 그대로) |
| `flower_shop_v4` | shop | 가게 | mid | 예(뜻·그림 그대로) |
| `fish_v3` | fish | 물고기 | mid | 예(뜻·그림 그대로) |
| `plate_v3` | dish | 접시 | mid | 예(뜻·그림 그대로) |
| `wash_face_v3` | wash | 씻다 | mid | 예(뜻·그림 그대로) |
| `brush_v3` | brush | 솔 | mid | 예(뜻·그림 그대로) |
| `new_chick_v3` | chick | 병아리 | mid | 예(뜻·그림 그대로) |
| `school_meal_v3` | lunch | 점심 | mid | 예(뜻·그림 그대로) |
| `dirt_road_v4` | path | 오솔길 | mid | 예(뜻·그림 그대로) |
| `lock_v3` | lock | 자물쇠 | mid | 예(뜻·그림 그대로) |
| `frog` | frog | 개구리 | mid | 예(뜻·그림 그대로) |
| `crab` | crab | 게 | mid | 예(뜻·그림 그대로) |
| `flag_v4` | flag | 깃발 | mid | 예(뜻·그림 그대로) |
| `desk_v4` | desk | 책상 | mid | 예(뜻·그림 그대로) |
| `camping_v3` | tent | 텐트 | mid | 예(뜻·그림 그대로) |
| `milk_bottle_v3` | milk | 우유 | mid | 예(뜻·그림 그대로) |
| `cake` | cake | 케이크 | mid | 예(뜻·그림 그대로) |
| `lake_shore_v3` | lake | 호수 | mid | 예(뜻·그림 그대로) |
| `game` | game | 놀이 | mid | 예(뜻·그림 그대로) |
| `gate_v4` | gate | 대문 | mid | 예(뜻·그림 그대로) |
| `tape_v3` | tape | 테이프 | mid | 예(뜻·그림 그대로) |
| `toy_block` | cube | 정육면체 | mid | 예(뜻·그림 그대로) |
| `flute_v4` | flute | 플루트 | mid | 예(뜻·그림 그대로) |
| `sand` | sand | 모래 | mid | 예(뜻·그림 그대로) |
| `clap_v3` | clap | 박수 치다 | mid | 예(뜻·그림 그대로) |
| `vase_v3` | vase | 꽃병 | mid | 예(뜻·그림 그대로) |
| `teacher` | teacher | 선생님 | mid | 보충 |
| `notebook` | notebook | 공책 | mid | 보충 |
| `tomato` | tomato | 토마토 | mid | 보충 |
| `crayon` | crayon | 크레용 | mid | 보충 |
| `rocket` | rocket | 로켓 | mid | 보충 |
| `cabbage` | cabbage | 배추 | mid | 보충 |
| `bamboo` | bamboo | 대나무 | mid | 보충 |
| `fridge` | fridge | 냉장고 | mid | 보충 |
| `curtain` | curtain | 커튼 | mid | 보충 |
| `melon` | melon | 멜론 | mid | 보충 |
| `jacket` | jacket | 재킷 | mid | 보충 |
| `ketchup` | ketchup | 케첩 | mid | 보충 |
| `battery` | battery | 배터리 | mid | 보충 |
| `remote` | remote | 리모컨 | mid | 보충 |
| `television` | television | 텔레비전 | mid | 보충 |
| `caterpillar_v3` | caterpillar | 애벌레 | mid | 보충 |
| `mushroom_v3` | mushroom | 버섯 | mid | 보충 |
| `swan_v3` | swan | 백조 | mid | 보충 |
| `hanger_v3` | hanger | 옷걸이 | mid | 보충 |
| `sunflower` | sunflower | 해바라기 | mid | 보충 |
| `zebra` | zebra | 얼룩말 | mid | 보충 |
| `left_arm_v4` | arm | 팔 | hard | 예(뜻·그림 그대로) |
| `backyard_v4` | yard | 마당 | hard | 예(뜻·그림 그대로) |
| `bird_v4` | bird | 새 | hard | 예(뜻·그림 그대로) |
| `shirt_v3` | shirt | 셔츠 | hard | 예(뜻·그림 그대로) |
| `wet_stir_v3` | stir | 젓다 | hard | 예(뜻·그림 그대로) |
| `hurt_past_v4` | hurt | 아프다 | hard | 예(뜻·그림 그대로) |
| `leaf` | leaf | 나뭇잎 | hard | 예(뜻·그림 그대로) |
| `tail_v3` | tail | 꼬리 | hard | 예(뜻·그림 그대로) |
| `boat_v4` | boat | 배 | hard | 예(뜻·그림 그대로) |
| `coat_v4` | coat | 외투 | hard | 예(뜻·그림 그대로) |
| `bowl_v3` | bowl | 그릇 | hard | 예(뜻·그림 그대로) |
| `spoon_v4` | spoon | 숟가락 | hard | 예(뜻·그림 그대로) |
| `book_v4` | book | 책 | hard | 예(뜻·그림 그대로) |
| `left_foot_v4` | foot | 발 | hard | 예(뜻·그림 그대로) |
| `rented_house_v3` | house | 집 | hard | 예(뜻·그림 그대로) |
| `little_mouse_v3` | mouse | 생쥐 | hard | 예(뜻·그림 그대로) |
| `front_paw_v4` | paw | 동물의 발바닥 | hard | 예(뜻·그림 그대로) |
| `straw_v4` | straw | 빨대 | hard | 예(뜻·그림 그대로) |
| `light` | light | 빛 | hard | 예(뜻·그림 그대로) |
| `knee` | knee | 무릎 | hard | 예(뜻·그림 그대로) |
| `knot_v3` | knot | 매듭 | hard | 예(뜻·그림 그대로) |
| `comb` | comb | 빗 | hard | 예(뜻·그림 그대로) |
| `seed_v4` | seed | 씨앗 | hard | 예(뜻·그림 그대로) |
| `chain_v4` | chain | 사슬 | hard | 예(뜻·그림 그대로) |
| `crow_v4` | crow | 까마귀 | hard | 예(뜻·그림 그대로) |
| `helicopter` | helicopter | 헬리콥터 | hard | 보충 |
| `escalator` | escalator | 에스컬레이터 | hard | 보충 |
| `tornado_v3` | tornado | 회오리 | hard | 보충 |
| `crosswalk_v3` | crosswalk | 횡단보도 | hard | 보충 |
| `waiter_v3` | waiter | 웨이터 | hard | 보충 |
| `pharmacy_v4` | pharmacy | 약국 | hard | 보충 |
| `computer_v3` | computer | 컴퓨터 | hard | 보충 |
| `printer_v4` | printer | 프린터 | hard | 보충 |
| `monitor_v4` | monitor | 모니터 | hard | 보충 |
| `speaker_v4` | speaker | 스피커 | hard | 보충 |
| `blender_v4` | blender | 블렌더 | hard | 보충 |
| `toaster_v4` | toaster | 토스터 | hard | 보충 |
| `trumpet_v4` | trumpet | 트럼펫 | hard | 보충 |
| `recorder_v4` | recorder | 리코더 | hard | 보충 |
| `sandwich` | sandwich | 샌드위치 | hard | 보충 |
| `broccoli_v3` | broccoli | 브로콜리 | hard | 보충 |
| `helmet_v3` | helmet | 헬멧 | hard | 보충 |
| `towel_v3` | towel | 타월 | hard | 보충 |
| `pancake_v4` | pancake | 팬케이크 | hard | 보충 |
| `croissant_v4` | croissant | 크루아상 | hard | 보충 |

### 3.3 국어 아카이브 여분 클레이 그림 (kx_*) — 7장
| 그림 키 | 원본 파일 | 영단어 | 뜻 | 난이도 |
|---|---|---|---|---|
| `kx_banana` | `banana.png` | banana | 바나나 | easy |
| `kx_tiger` | `tiger.png` | tiger | 호랑이 | easy |
| `kx_owl` | `owl.png` | owl | 부엉이 | easy |
| `kx_umbrella` | `umbrella.png` | umbrella | 우산 | easy |
| `kx_watermelon` | `watermelon.png` | watermelon | 수박 | easy |
| `kx_squirrel` | `squirrel.png` | squirrel | 다람쥐 | mid |
| `kx_toad` | `toad.png` | toad | 두꺼비 | hard |

### 3.4 신규 생성 73장 — 프롬프트
| 단어 | 난이도 | 그림 프롬프트 (subject) | 배경 |
|---|---|---|---|
| bed | easy | a cozy little child bed with a soft pillow and a colorful patchwork blanket | sky blue |
| bat | easy | a cute little flying bat with round wings and big friendly eyes | lavender |
| bug | easy | a cute little round green bug with tiny antennae and a smiling face | mint green |
| rat | easy | a cute small gray rat with round ears and a long thin tail | peach |
| pin | easy | a push pin with a round red plastic head and a sharp metal point | cream |
| can | easy | a small shiny silver tin can with a pull tab lid | sky blue |
| lid | easy | a round cooking pot lid with a knob handle | cream |
| nut | easy | a small pile of cute mixed nuts, a walnut, an almond and a hazelnut | warm yellow |
| bun | easy | a soft round golden bread bun with a tiny smile | peach |
| fig | easy | a purple fig fruit cut open showing pink seeds with a green leaf | cream |
| zip | easy | a colorful jacket zipper with a cute zipper pull | sky blue |
| kit | easy | a small open tool kit box with a toy hammer and a screwdriver | mint green |
| peg | easy | a wooden clothespin peg with a metal spring clip | lavender |
| leg | easy | a cute little clay leg wearing a striped sock and a sneaker | soft pink |
| pod | easy | a green pea pod split open showing round green peas | cream |
| elf | easy | a cute tiny elf with pointy ears, a green hat and a little bell | lavender |
| elk | easy | a cute brown elk with big branching antlers standing | mint green |
| pug | easy | a cute small pug puppy with a wrinkled flat face and a curly tail | soft pink |
| plane | mid | a cute small toy airplane with rounded wings and a smiling face | sky blue |
| cage | mid | a small golden bird cage with a tiny yellow bird inside | cream |
| cane | mid | a wooden walking cane with a curved handle | lavender |
| mane | mid | a cute brown horse head with a fluffy flowing mane | mint green |
| mole | mid | a cute little mole popping out of a small dirt mound with pink paws | warm brown |
| pole | mid | a tall wooden pole with a round ball on top | sky blue |
| tube | mid | a squishy colorful toothpaste tube with a cap | mint green |
| mule | mid | a cute gray mule with long ears standing | peach |
| cave | mid | a rocky cave opening in a small mountain with a dark entrance | lavender |
| maze | mid | a small green hedge maze made of clay with a tiny flag in the center | cream |
| hive | mid | a golden beehive hanging from a tree branch with bees flying around | warm yellow |
| pipe | mid | a bent blue water pipe with a small valve handle | cream |
| pile | mid | a small pile of colorful toy blocks stacked up | sky blue |
| page | mid | an open book with one page turning | cream |
| stove | mid | a cute kitchen stove with a small pot and a blue flame | mint green |
| smoke | mid | a curly puff of gray smoke rising from a small chimney | sky blue |
| hole | mid | a round hole in the ground with a small mound of dirt around it | mint green |
| robe | mid | a cozy bath robe with a belt hanging on a hanger | soft pink |
| clip | mid | a simple classic silver metal paper clip, plain rounded loop shape | cream |
| chess | mid | a small chessboard with a few cute chess pieces | cream |
| neck | mid | a cute giraffe with a long neck and a little bow tie | lavender |
| brick | mid | a small stack of red clay bricks | mint green |
| sled | mid | a cute red wooden sled with runners | sky blue |
| whisk | mid | a metal kitchen whisk with a wooden handle | soft pink |
| shore | hard | a sandy beach shore with gentle blue waves, a seashell and a starfish | sky blue |
| dirt | hard | a small mound of brown garden soil with a tiny green sprout and a little trowel | mint green |
| tea | hard | a cute ceramic teacup filled with hot amber tea with a tea bag string and a small steam curl | cream |
| road | hard | a small gray paved road with a dashed center line winding over a green hill | mint green |
| farm | hard | a small farm with a red barn, a tiny tractor and a fenced field | sky blue |
| card | hard | a cute greeting card with a heart on the front and a small envelope | soft pink |
| cart | hard | a small wooden hand cart with two wheels and a handle | mint green |
| port | hard | a small harbor port with a ship, a dock and a tiny lighthouse | sky blue |
| torch | hard | a burning wooden torch with a bright flame held upright | lavender |
| cork | hard | a brown wine cork stopper plug standing upright | mint green |
| girl | hard | a cute little girl with pigtails wearing a pink dress | lavender |
| skirt | hard | a cute pleated pink skirt on a small hanger | cream |
| nurse | hard | a kind nurse wearing a white cap and uniform with a tiny heart | mint green |
| purse | hard | a cute pink handbag purse with a round clasp | lavender |
| dart | hard | a small dartboard with a red bullseye and one dart stuck in it | cream |
| stork | hard | a tall white stork with long legs and a long orange beak | sky blue |
| pork | hard | a cute slice of cooked pork meat with a bone on a small plate | peach |
| fort | hard | a small sandcastle fort with little towers and a tiny flag | sky blue |
| porch | hard | a cozy house porch with steps, a small roof and a potted plant | mint green |
| church | hard | a small cute church building with a tall steeple and a round window | sky blue |
| sea | hard | a small blue sea with soft rolling waves and a tiny sailboat far away | sky blue |
| rain | hard | a fluffy blue cloud with little raindrops falling down | sky blue |
| nail | hard | a shiny metal nail with a flat head and a pointy tip | cream |
| tray | hard | a wooden serving tray with a small cup of tea on it | mint green |
| cloud | hard | a fluffy white smiling cloud floating in the sky | sky blue |
| room | hard | a cute tidy bedroom with a small bed, a lamp and a window | cream |
| toy | hard | a small pile of colorful toys, a toy ball, a teddy bear and a block | soft pink |
| saw | hard | a hand saw with a wooden handle and a toothed metal blade | cream |
| glue | hard | a small white glue bottle with a blue cap and a drop of glue | mint green |
| fruit | hard | a small basket full of colorful fruits, an apple, an orange, a banana and grapes | cream |
| crown | hard | a shiny golden crown with colorful jewels | lavender |

공통 스타일: `cute 3D polymer clay {subject}, soft pastel {color} studio background, handmade clay texture with subtle fingerprints, soft rounded studio lighting, centered square composition, no text, no letters, no numbers, no watermark`

원본 PNG는 저장소 밖 `mini-apps/clay-word-quiz-images/en-pic/pic_<word>.png`에 보관하고, 배포 번들에는 360×360 WebP q60 base64(`en-imgdata-pic-1..4.js`, 20장씩 4분할)만 담았다.

## 4. 300단어 전체 표

### 쉬움 (E1~E2 · 만 5~6세 추천) — 100단어
| # | 단어 | 뜻 | IPA | 주제 | 그림 | 출처 |
|---:|---|---|---|---|---|---|
| 1 | **cat** | 고양이 | /kæt/ | 동물 | `mama_cat_v3` | 국어 그림 451 재사용 |
| 2 | **cot** | 아기 침대 | /kɑt/ | 도구 | `en_cot` | 기존 영어 81장 |
| 3 | **cap** | 야구 모자 | /kæp/ | 옷 | `en_cap` | 기존 영어 81장 |
| 4 | **hat** | 챙 넓은 모자 | /hæt/ | 옷 | `en_hat` | 기존 영어 81장 |
| 5 | **bag** | 가방 | /bæg/ | 도구 | `school_bag_v4` | 국어 그림 451 재사용 |
| 6 | **cup** | 컵 | /kʌp/ | 도구 | `tea_cup_v3` | 국어 그림 451 재사용 |
| 7 | **dog** | 개 | /dɔg/ | 동물 | `en_dog` | 기존 영어 81장 |
| 8 | **pig** | 돼지 | /pɪg/ | 동물 | `pig` | 국어 그림 451 재사용 |
| 9 | **mat** | 매트 | /mæt/ | 도구 | `en_mat` | 기존 영어 81장 |
| 10 | **map** | 지도 | /mæp/ | 도구 | `en_map` | 기존 영어 81장 |
| 11 | **pan** | 프라이팬 | /pæn/ | 도구 | `en_pan` | 기존 영어 81장 |
| 12 | **pot** | 냄비 | /pɑt/ | 도구 | `en_pot` | 기존 영어 81장 |
| 13 | **mop** | 대걸레 | /mɑp/ | 도구 | `en_mop` | 기존 영어 81장 |
| 14 | **top** | 팽이 | /tɑp/ | 도구 | `en_top` | 기존 영어 81장 |
| 15 | **box** | 상자 | /bɑks/ | 도구 | `en_box` | 기존 영어 81장 |
| 16 | **fox** | 여우 | /fɑks/ | 동물 | `en_fox` | 기존 영어 81장 |
| 17 | **log** | 통나무 | /lɔg/ | 자연 | `en_log` | 기존 영어 81장 |
| 18 | **van** | 밴 | /væn/ | 탈것 | `en_van` | 기존 영어 81장 |
| 19 | **fan** | 선풍기 | /fæn/ | 도구 | `en_fan` | 기존 영어 81장 |
| 20 | **sun** | 해 | /sʌn/ | 자연 | `sun` | 국어 그림 451 재사용 |
| 21 | **bus** | 버스 | /bʌs/ | 탈것 | `en_bus` | 기존 영어 81장 |
| 22 | **mug** | 머그컵 | /mʌg/ | 도구 | `en_mug` | 기존 영어 81장 |
| 23 | **rug** | 양탄자 | /rʌg/ | 도구 | `carpet` | 국어 그림 451 재사용 |
| 24 | **tub** | 욕조 | /tʌb/ | 도구 | `en_tub` | 기존 영어 81장 |
| 25 | **pup** | 강아지 | /pʌp/ | 동물 | `en_pup` | 기존 영어 81장 |
| 26 | **bud** | 꽃봉오리 | /bʌd/ | 자연 | `flower_bud_v4` | 국어 그림 451 재사용 |
| 27 | **mud** | 진흙 | /mʌd/ | 자연 | `dirt_pile_v4` | 국어 그림 451 재사용 |
| 28 | **hug** | 안아주기 | /hʌg/ | 동작 | `sit_hug` | 국어 그림 451 재사용 |
| 29 | **jug** | 주전자 | /dʒʌg/ | 도구 | `en_jug` | 기존 영어 81장 |
| 30 | **cub** | 새끼 곰 | /kʌb/ | 동물 | `en_cub` | 기존 영어 81장 |
| 31 | **hut** | 오두막 | /hʌt/ | 장소 | `en_hut` | 기존 영어 81장 |
| 32 | **red** | 빨간 | /red/ | 색깔 | `red_color_v3` | 국어 그림 451 재사용 |
| 33 | **hen** | 암탉 | /hen/ | 동물 | `hen` | 국어 그림 451 재사용 |
| 34 | **net** | 그물 | /net/ | 도구 | `en_net` | 기존 영어 81장 |
| 35 | **jet** | 제트기 | /dʒet/ | 탈것 | `en_jet` | 기존 영어 81장 |
| 36 | **web** | 거미줄 | /web/ | 도구 | `en_web` | 기존 영어 81장 |
| 37 | **egg** | 달걀 | /eg/ | 음식 | `egg` | 국어 그림 451 재사용 |
| 38 | **gem** | 보석 | /dʒem/ | 도구 | `en_gem` | 기존 영어 81장 |
| 39 | **wig** | 가발 | /wɪg/ | 도구 | `en_wig` | 기존 영어 81장 |
| 40 | **bin** | 쓰레기통 | /bɪn/ | 도구 | `en_bin` | 기존 영어 81장 |
| 41 | **lip** | 입술 | /lɪp/ | 몸 | `lips_v3` | 국어 그림 451 재사용 |
| 42 | **fog** | 안개 | /fɑg/ | 자연 | `en_fog` | 기존 영어 81장 |
| 43 | **hop** | 깡충 뛰기 | /hɑp/ | 동작 | `hop_hop_v3` | 국어 그림 451 재사용 |
| 44 | **nod** | 끄덕이기 | /nɑd/ | 동작 | `nodding_v3` | 국어 그림 451 재사용 |
| 45 | **jam** | 잼 | /dʒæm/ | 음식 | `jam_v4` | 국어 그림 451 재사용 |
| 46 | **yak** | 야크 | /jæk/ | 동물 | `en_yak` | 기존 영어 81장 |
| 47 | **wax** | 촛농 | /wæks/ | 도구 | `candle_wax_v4` | 국어 그림 451 재사용 |
| 48 | **pen** | 펜 | /pen/ | 도구 | `bolpen_v4` | 국어 그림 451 재사용 |
| 49 | **nap** | 낮잠 | /næp/ | 도구 | `nap_v3` | 국어 그림 451 재사용 |
| 50 | **dad** | 아빠 | /dæd/ | 사람 | `dad_v4` | 국어 그림 451 재사용 |
| 51 | **ham** | 햄 | /hæm/ | 음식 | `ham_v4` | 국어 그림 451 재사용 |
| 52 | **gum** | 풍선껌 | /gʌm/ | 음식 | `gum_v4` | 국어 그림 451 재사용 |
| 53 | **cab** | 택시 | /kæb/ | 사람 | `taxi` | 국어 그림 451 재사용 |
| 54 | **kid** | 아이 | /kɪd/ | 사람 | `little_kid_v4` | 국어 그림 451 재사용 |
| 55 | **bed** | 침대 | /bed/ | 도구 | `pic_bed` | 신규 생성 |
| 56 | **bat** | 박쥐 | /bæt/ | 동물 | `pic_bat` | 신규 생성 |
| 57 | **bug** | 벌레 | /bʌg/ | 동물 | `pic_bug` | 신규 생성 |
| 58 | **rat** | 쥐 | /ræt/ | 동물 | `pic_rat` | 신규 생성 |
| 59 | **pin** | 핀 | /pɪn/ | 도구 | `pic_pin` | 신규 생성 |
| 60 | **can** | 캔 | /kæn/ | 도구 | `pic_can` | 신규 생성 |
| 61 | **lid** | 뚜껑 | /lɪd/ | 도구 | `pic_lid` | 신규 생성 |
| 62 | **nut** | 견과류 | /nʌt/ | 음식 | `pic_nut` | 신규 생성 |
| 63 | **bun** | 동그란 빵 | /bʌn/ | 음식 | `pic_bun` | 신규 생성 |
| 64 | **fig** | 무화과 | /fɪg/ | 음식 | `pic_fig` | 신규 생성 |
| 65 | **zip** | 지퍼 | /zɪp/ | 도구 | `pic_zip` | 신규 생성 |
| 66 | **kit** | 도구 상자 | /kɪt/ | 도구 | `pic_kit` | 신규 생성 |
| 67 | **peg** | 빨래집게 | /peg/ | 도구 | `pic_peg` | 신규 생성 |
| 68 | **leg** | 다리 | /leg/ | 몸 | `pic_leg` | 신규 생성 |
| 69 | **pod** | 꼬투리 | /pɑd/ | 음식 | `pic_pod` | 신규 생성 |
| 70 | **elf** | 요정 | /elf/ | 사람 | `pic_elf` | 신규 생성 |
| 71 | **elk** | 사슴 | /elk/ | 동물 | `pic_elk` | 신규 생성 |
| 72 | **pug** | 퍼그 | /pʌg/ | 동물 | `pic_pug` | 신규 생성 |
| 73 | **turtle** | 거북이 | /ˈtɜːrtl/ | 동물 | `turtle` | 국어 그림 451 재사용 |
| 74 | **rainbow** | 무지개 | /ˈreɪnboʊ/ | 자연 | `rainbow` | 국어 그림 451 재사용 |
| 75 | **rabbit** | 토끼 | /ˈræbɪt/ | 동물 | `rabbit` | 국어 그림 451 재사용 |
| 76 | **flower** | 꽃 | /ˈflaʊər/ | 자연 | `flower` | 국어 그림 451 재사용 |
| 77 | **eraser** | 지우개 | /ɪˈreɪsər/ | 도구 | `eraser` | 국어 그림 451 재사용 |
| 78 | **toothbrush** | 칫솔 | /ˈtuːθbrʌʃ/ | 도구 | `toothbrush` | 국어 그림 451 재사용 |
| 79 | **swing** | 그네 | /swɪŋ/ | 도구 | `swing` | 국어 그림 451 재사용 |
| 80 | **shrimp** | 새우 | /ʃrɪmp/ | 동물 | `shrimp` | 국어 그림 451 재사용 |
| 81 | **sparrow** | 참새 | /ˈspæroʊ/ | 동물 | `sparrow` | 국어 그림 451 재사용 |
| 82 | **stairs** | 계단 | /sterz/ | 도구 | `stairs` | 국어 그림 451 재사용 |
| 83 | **pillow** | 베개 | /ˈpɪloʊ/ | 도구 | `pillow` | 국어 그림 451 재사용 |
| 84 | **snail** | 달팽이 | /sneɪl/ | 동물 | `snail` | 국어 그림 451 재사용 |
| 85 | **whale** | 고래 | /weɪl/ | 동물 | `whale` | 국어 그림 451 재사용 |
| 86 | **juice** | 주스 | /dʒuːs/ | 음식 | `juice` | 국어 그림 451 재사용 |
| 87 | **clock** | 시계 | /klɑːk/ | 도구 | `clock` | 국어 그림 451 재사용 |
| 88 | **snake** | 뱀 | /sneɪk/ | 동물 | `snake` | 국어 그림 451 재사용 |
| 89 | **key** | 열쇠 | /kiː/ | 도구 | `key` | 국어 그림 451 재사용 |
| 90 | **broom** | 빗자루 | /bruːm/ | 도구 | `broom` | 국어 그림 451 재사용 |
| 91 | **orange** | 오렌지 | /ˈɔːrɪndʒ/ | 도구 | `orange` | 국어 그림 451 재사용 |
| 92 | **robot** | 로봇 | /ˈroʊbɑːt/ | 도구 | `robot` | 국어 그림 451 재사용 |
| 93 | **ice** | 얼음 | /aɪs/ | 도구 | `ice_v3` | 국어 그림 451 재사용 |
| 94 | **banana** | 바나나 | /bəˈnænə/ | 음식 | `kx_banana` | 국어 아카이브 여분 재사용 |
| 95 | **pizza** | 피자 | /ˈpiːtsə/ | 음식 | `pizza_v4` | 국어 그림 451 재사용 |
| 96 | **tiger** | 호랑이 | /ˈtaɪɡər/ | 동물 | `kx_tiger` | 국어 아카이브 여분 재사용 |
| 97 | **owl** | 부엉이 | /aʊl/ | 동물 | `kx_owl` | 국어 아카이브 여분 재사용 |
| 98 | **umbrella** | 우산 | /ʌmˈbrelə/ | 도구 | `kx_umbrella` | 국어 아카이브 여분 재사용 |
| 99 | **strawberry** | 딸기 | /ˈstrɔːberi/ | 음식 | `strawberry_v3` | 국어 그림 451 재사용 |
| 100 | **watermelon** | 수박 | /ˈwɔːtərmelən/ | 음식 | `kx_watermelon` | 국어 아카이브 여분 재사용 |

### 보통 (E3~E4 · 만 7세·초1 추천) — 100단어
| # | 단어 | 뜻 | IPA | 주제 | 그림 | 출처 |
|---:|---|---|---|---|---|---|
| 1 | **ship** | 배 | /ʃɪp/ | 탈것 | `sailboat_v3` | 국어 그림 451 재사용 |
| 2 | **shop** | 가게 | /ʃɑp/ | 장소 | `flower_shop_v4` | 국어 그림 451 재사용 |
| 3 | **fish** | 물고기 | /fɪʃ/ | 동물 | `fish_v3` | 국어 그림 451 재사용 |
| 4 | **dish** | 접시 | /dɪʃ/ | 도구 | `plate_v3` | 국어 그림 451 재사용 |
| 5 | **wash** | 씻다 | /wɑʃ/ | 동작 | `wash_face_v3` | 국어 그림 451 재사용 |
| 6 | **shell** | 조개껍데기 | /ʃel/ | 동물 | `en_shell` | 기존 영어 81장 |
| 7 | **brush** | 솔 | /brʌʃ/ | 도구 | `brush_v3` | 국어 그림 451 재사용 |
| 8 | **chick** | 병아리 | /tʃɪk/ | 동물 | `new_chick_v3` | 국어 그림 451 재사용 |
| 9 | **lunch** | 점심 | /lʌntʃ/ | 음식 | `school_meal_v3` | 국어 그림 451 재사용 |
| 10 | **path** | 오솔길 | /pæθ/ | 자연 | `dirt_road_v4` | 국어 그림 451 재사용 |
| 11 | **moth** | 나방 | /mɔθ/ | 동물 | `en_moth` | 기존 영어 81장 |
| 12 | **duck** | 오리 | /dʌk/ | 동물 | `en_duck` | 기존 영어 81장 |
| 13 | **sock** | 양말 | /sɑk/ | 옷 | `en_sock` | 기존 영어 81장 |
| 14 | **lock** | 자물쇠 | /lɑk/ | 도구 | `lock_v3` | 국어 그림 451 재사용 |
| 15 | **rock** | 바위 | /rɑk/ | 자연 | `en_rock` | 기존 영어 81장 |
| 16 | **ring** | 반지 | /rɪŋ/ | 도구 | `en_ring` | 기존 영어 81장 |
| 17 | **king** | 왕 | /kɪŋ/ | 사람 | `en_king` | 기존 영어 81장 |
| 18 | **wing** | 날개 | /wɪŋ/ | 동물 | `en_wing` | 기존 영어 81장 |
| 19 | **frog** | 개구리 | /frɑg/ | 동물 | `frog` | 국어 그림 451 재사용 |
| 20 | **crab** | 게 | /kræb/ | 동물 | `crab` | 국어 그림 451 재사용 |
| 21 | **drum** | 북 | /drʌm/ | 도구 | `en_drum` | 기존 영어 81장 |
| 22 | **flag** | 깃발 | /flæg/ | 도구 | `flag_v4` | 국어 그림 451 재사용 |
| 23 | **star** | 별 | /stɑr/ | 자연 | `en_star` | 기존 영어 81장 |
| 24 | **swim** | 수영하다 | /swɪm/ | 동작 | `en_swim` | 기존 영어 81장 |
| 25 | **desk** | 책상 | /desk/ | 도구 | `desk_v4` | 국어 그림 451 재사용 |
| 26 | **tent** | 텐트 | /tent/ | 도구 | `camping_v3` | 국어 그림 451 재사용 |
| 27 | **lamp** | 램프 | /læmp/ | 도구 | `en_lamp` | 기존 영어 81장 |
| 28 | **nest** | 둥지 | /nest/ | 동물 | `en_nest` | 기존 영어 81장 |
| 29 | **hand** | 손 | /hænd/ | 몸 | `en_hand` | 기존 영어 81장 |
| 30 | **milk** | 우유 | /mɪlk/ | 음식 | `milk_bottle_v3` | 국어 그림 451 재사용 |
| 31 | **gift** | 선물 | /gɪft/ | 도구 | `en_gift` | 기존 영어 81장 |
| 32 | **cake** | 케이크 | /keɪk/ | 음식 | `cake` | 국어 그림 451 재사용 |
| 33 | **lake** | 호수 | /leɪk/ | 자연 | `lake_shore_v3` | 국어 그림 451 재사용 |
| 34 | **game** | 놀이 | /geɪm/ | 동작 | `game` | 국어 그림 451 재사용 |
| 35 | **gate** | 대문 | /geɪt/ | 도구 | `gate_v4` | 국어 그림 451 재사용 |
| 36 | **wave** | 파도 | /weɪv/ | 자연 | `en_wave` | 기존 영어 81장 |
| 37 | **tape** | 테이프 | /teɪp/ | 도구 | `tape_v3` | 국어 그림 451 재사용 |
| 38 | **cape** | 망토 | /keɪp/ | 옷 | `en_cape` | 기존 영어 81장 |
| 39 | **face** | 얼굴 | /feɪs/ | 몸 | `en_face` | 기존 영어 81장 |
| 40 | **bike** | 자전거 | /baɪk/ | 탈것 | `en_bike` | 기존 영어 81장 |
| 41 | **hike** | 하이킹 | /haɪk/ | 동작 | `en_hike` | 기존 영어 81장 |
| 42 | **kite** | 연 | /kaɪt/ | 도구 | `en_kite` | 기존 영어 81장 |
| 43 | **pine** | 소나무 | /paɪn/ | 자연 | `en_pine` | 기존 영어 81장 |
| 44 | **ride** | 타다 | /raɪd/ | 동작 | `en_ride` | 기존 영어 81장 |
| 45 | **hide** | 숨다 | /haɪd/ | 동작 | `en_hide` | 기존 영어 81장 |
| 46 | **bone** | 뼈다귀 | /boʊn/ | 몸 | `en_bone` | 기존 영어 81장 |
| 47 | **cone** | 아이스크림 콘 | /koʊn/ | 도구 | `en_cone` | 기존 영어 81장 |
| 48 | **rose** | 장미 | /roʊz/ | 자연 | `en_rose` | 기존 영어 81장 |
| 49 | **rope** | 밧줄 | /roʊp/ | 도구 | `en_rope` | 기존 영어 81장 |
| 50 | **cube** | 정육면체 | /kjuːb/ | 도구 | `toy_block` | 국어 그림 451 재사용 |
| 51 | **flute** | 플루트 | /fluːt/ | 도구 | `flute_v4` | 국어 그림 451 재사용 |
| 52 | **sand** | 모래 | /sænd/ | 자연 | `sand` | 국어 그림 451 재사용 |
| 53 | **clap** | 박수 치다 | /klæp/ | 동작 | `clap_v3` | 국어 그림 451 재사용 |
| 54 | **vase** | 꽃병 | /veɪs/ | 도구 | `vase_v3` | 국어 그림 451 재사용 |
| 55 | **plane** | 비행기 | /pleɪn/ | 탈것 | `pic_plane` | 신규 생성 |
| 56 | **cage** | 새장 | /keɪdʒ/ | 도구 | `pic_cage` | 신규 생성 |
| 57 | **cane** | 지팡이 | /keɪn/ | 도구 | `pic_cane` | 신규 생성 |
| 58 | **mane** | 갈기 | /meɪn/ | 몸 | `pic_mane` | 신규 생성 |
| 59 | **mole** | 두더지 | /moʊl/ | 동물 | `pic_mole` | 신규 생성 |
| 60 | **pole** | 기둥 | /poʊl/ | 도구 | `pic_pole` | 신규 생성 |
| 61 | **tube** | 관 | /tuːb/ | 도구 | `pic_tube` | 신규 생성 |
| 62 | **mule** | 노새 | /mjuːl/ | 동물 | `pic_mule` | 신규 생성 |
| 63 | **cave** | 동굴 | /keɪv/ | 장소 | `pic_cave` | 신규 생성 |
| 64 | **maze** | 미로 | /meɪz/ | 도구 | `pic_maze` | 신규 생성 |
| 65 | **hive** | 벌집 | /haɪv/ | 자연 | `pic_hive` | 신규 생성 |
| 66 | **pipe** | 파이프 | /paɪp/ | 도구 | `pic_pipe` | 신규 생성 |
| 67 | **pile** | 더미 | /paɪl/ | 도구 | `pic_pile` | 신규 생성 |
| 68 | **page** | 쪽 | /peɪdʒ/ | 도구 | `pic_page` | 신규 생성 |
| 69 | **stove** | 난로 | /stoʊv/ | 도구 | `pic_stove` | 신규 생성 |
| 70 | **smoke** | 연기 | /smoʊk/ | 자연 | `pic_smoke` | 신규 생성 |
| 71 | **hole** | 구멍 | /hoʊl/ | 도구 | `pic_hole` | 신규 생성 |
| 72 | **robe** | 가운 | /roʊb/ | 옷 | `pic_robe` | 신규 생성 |
| 73 | **clip** | 클립 | /klɪp/ | 도구 | `pic_clip` | 신규 생성 |
| 74 | **chess** | 체스 | /tʃes/ | 도구 | `pic_chess` | 신규 생성 |
| 75 | **neck** | 목 | /nek/ | 몸 | `pic_neck` | 신규 생성 |
| 76 | **brick** | 벽돌 | /brɪk/ | 도구 | `pic_brick` | 신규 생성 |
| 77 | **sled** | 썰매 | /sled/ | 도구 | `pic_sled` | 신규 생성 |
| 78 | **whisk** | 거품기 | /wɪsk/ | 도구 | `pic_whisk` | 신규 생성 |
| 79 | **teacher** | 선생님 | /ˈtiːtʃər/ | 사람 | `teacher` | 국어 그림 451 재사용 |
| 80 | **notebook** | 공책 | /ˈnoʊtbʊk/ | 도구 | `notebook` | 국어 그림 451 재사용 |
| 81 | **tomato** | 토마토 | /təˈmeɪtoʊ/ | 음식 | `tomato` | 국어 그림 451 재사용 |
| 82 | **crayon** | 크레용 | /ˈkreɪɑːn/ | 도구 | `crayon` | 국어 그림 451 재사용 |
| 83 | **rocket** | 로켓 | /ˈrɑːkɪt/ | 도구 | `rocket` | 국어 그림 451 재사용 |
| 84 | **cabbage** | 배추 | /ˈkæbɪdʒ/ | 도구 | `cabbage` | 국어 그림 451 재사용 |
| 85 | **bamboo** | 대나무 | /ˌbæmˈbuː/ | 도구 | `bamboo` | 국어 그림 451 재사용 |
| 86 | **fridge** | 냉장고 | /frɪdʒ/ | 도구 | `fridge` | 국어 그림 451 재사용 |
| 87 | **curtain** | 커튼 | /ˈkɜːrtn/ | 도구 | `curtain` | 국어 그림 451 재사용 |
| 88 | **melon** | 멜론 | /ˈmelən/ | 음식 | `melon` | 국어 그림 451 재사용 |
| 89 | **jacket** | 재킷 | /ˈdʒækɪt/ | 옷 | `jacket` | 국어 그림 451 재사용 |
| 90 | **ketchup** | 케첩 | /ˈketʃəp/ | 음식 | `ketchup` | 국어 그림 451 재사용 |
| 91 | **battery** | 배터리 | /ˈbætəri/ | 도구 | `battery` | 국어 그림 451 재사용 |
| 92 | **remote** | 리모컨 | /rɪˈmoʊt/ | 도구 | `remote` | 국어 그림 451 재사용 |
| 93 | **television** | 텔레비전 | /ˈtelɪvɪʒn/ | 도구 | `television` | 국어 그림 451 재사용 |
| 94 | **caterpillar** | 애벌레 | /ˈkætərpɪlər/ | 동물 | `caterpillar_v3` | 국어 그림 451 재사용 |
| 95 | **mushroom** | 버섯 | /ˈmʌʃrʊm/ | 도구 | `mushroom_v3` | 국어 그림 451 재사용 |
| 96 | **swan** | 백조 | /swɑːn/ | 동물 | `swan_v3` | 국어 그림 451 재사용 |
| 97 | **hanger** | 옷걸이 | /ˈhæŋər/ | 도구 | `hanger_v3` | 국어 그림 451 재사용 |
| 98 | **sunflower** | 해바라기 | /ˈsʌnflaʊər/ | 자연 | `sunflower` | 국어 그림 451 재사용 |
| 99 | **zebra** | 얼룩말 | /ˈziːbrə/ | 동물 | `zebra` | 국어 그림 451 재사용 |
| 100 | **squirrel** | 다람쥐 | /ˈskwɜːrəl/ | 동물 | `kx_squirrel` | 국어 아카이브 여분 재사용 |

### 어려움 (E5~E6 · 초2~3 추천) — 100단어
| # | 단어 | 뜻 | IPA | 주제 | 그림 | 출처 |
|---:|---|---|---|---|---|---|
| 1 | **car** | 자동차 | /kɑr/ | 탈것 | `en_car` | 기존 영어 81장 |
| 2 | **jar** | 둥근 유리병 | /dʒɑr/ | 도구 | `en_jar` | 기존 영어 81장 |
| 3 | **arm** | 팔 | /ɑrm/ | 몸 | `left_arm_v4` | 국어 그림 451 재사용 |
| 4 | **park** | 공원 | /pɑrk/ | 장소 | `en_park` | 기존 영어 81장 |
| 5 | **barn** | 헛간 | /bɑrn/ | 장소 | `en_barn` | 기존 영어 81장 |
| 6 | **harp** | 하프 | /hɑrp/ | 도구 | `en_harp` | 기존 영어 81장 |
| 7 | **shark** | 상어 | /ʃɑrk/ | 동물 | `en_shark` | 기존 영어 81장 |
| 8 | **yard** | 마당 | /jɑrd/ | 장소 | `backyard_v4` | 국어 그림 451 재사용 |
| 9 | **fork** | 포크 | /fɔrk/ | 도구 | `en_fork` | 기존 영어 81장 |
| 10 | **corn** | 옥수수 | /kɔrn/ | 음식 | `en_corn` | 기존 영어 81장 |
| 11 | **horn** | 뿔 | /hɔrn/ | 도구 | `en_horn` | 기존 영어 81장 |
| 12 | **storm** | 폭풍 | /stɔrm/ | 자연 | `en_storm` | 기존 영어 81장 |
| 13 | **horse** | 말 | /hɔrs/ | 동물 | `en_horse` | 기존 영어 81장 |
| 14 | **shore** | 물가 | /ʃɔr/ | 자연 | `pic_shore` | 신규 생성 |
| 15 | **bird** | 새 | /bɜrd/ | 동물 | `bird_v4` | 국어 그림 451 재사용 |
| 16 | **dirt** | 흙 | /dɜrt/ | 자연 | `pic_dirt` | 신규 생성 |
| 17 | **shirt** | 셔츠 | /ʃɜrt/ | 옷 | `shirt_v3` | 국어 그림 451 재사용 |
| 18 | **stir** | 젓다 | /stɜr/ | 동작 | `wet_stir_v3` | 국어 그림 451 재사용 |
| 19 | **hurt** | 아프다 | /hɜrt/ | 동작 | `hurt_past_v4` | 국어 그림 451 재사용 |
| 20 | **bee** | 꿀벌 | /biː/ | 동물 | `en_bee` | 기존 영어 81장 |
| 21 | **tree** | 나무 | /triː/ | 자연 | `en_tree` | 기존 영어 81장 |
| 22 | **sheep** | 양 | /ʃiːp/ | 동물 | `en_sheep` | 기존 영어 81장 |
| 23 | **leaf** | 나뭇잎 | /liːf/ | 자연 | `leaf` | 국어 그림 451 재사용 |
| 24 | **tea** | 차 | /tiː/ | 음식 | `pic_tea` | 신규 생성 |
| 25 | **train** | 기차 | /treɪn/ | 탈것 | `en_train` | 기존 영어 81장 |
| 26 | **tail** | 꼬리 | /teɪl/ | 몸 | `tail_v3` | 국어 그림 451 재사용 |
| 27 | **boat** | 배 | /boʊt/ | 탈것 | `boat_v4` | 국어 그림 451 재사용 |
| 28 | **coat** | 외투 | /koʊt/ | 옷 | `coat_v4` | 국어 그림 451 재사용 |
| 29 | **road** | 길 | /roʊd/ | 자연 | `pic_road` | 신규 생성 |
| 30 | **goat** | 염소 | /goʊt/ | 동물 | `en_goat` | 기존 영어 81장 |
| 31 | **snow** | 눈 | /snoʊ/ | 자연 | `en_snow` | 기존 영어 81장 |
| 32 | **bowl** | 그릇 | /boʊl/ | 도구 | `bowl_v3` | 국어 그림 451 재사용 |
| 33 | **moon** | 달 | /muːn/ | 자연 | `en_moon` | 기존 영어 81장 |
| 34 | **spoon** | 숟가락 | /spuːn/ | 도구 | `spoon_v4` | 국어 그림 451 재사용 |
| 35 | **book** | 책 | /bʊk/ | 도구 | `book_v4` | 국어 그림 451 재사용 |
| 36 | **foot** | 발 | /fʊt/ | 몸 | `left_foot_v4` | 국어 그림 451 재사용 |
| 37 | **house** | 집 | /haʊs/ | 장소 | `rented_house_v3` | 국어 그림 451 재사용 |
| 38 | **mouse** | 생쥐 | /maʊs/ | 동물 | `little_mouse_v3` | 국어 그림 451 재사용 |
| 39 | **cow** | 소 | /kaʊ/ | 동물 | `en_cow` | 기존 영어 81장 |
| 40 | **coin** | 동전 | /kɔɪn/ | 도구 | `en_coin` | 기존 영어 81장 |
| 41 | **boy** | 남자아이 | /bɔɪ/ | 사람 | `en_boy` | 기존 영어 81장 |
| 42 | **paw** | 동물의 발바닥 | /pɔː/ | 몸 | `front_paw_v4` | 국어 그림 451 재사용 |
| 43 | **straw** | 빨대 | /strɔː/ | 도구 | `straw_v4` | 국어 그림 451 재사용 |
| 44 | **light** | 빛 | /laɪt/ | 도구 | `light` | 국어 그림 451 재사용 |
| 45 | **knee** | 무릎 | /niː/ | 몸 | `knee` | 국어 그림 451 재사용 |
| 46 | **knife** | 칼 | /naɪf/ | 도구 | `en_knife` | 기존 영어 81장 |
| 47 | **knot** | 매듭 | /nɑt/ | 도구 | `knot_v3` | 국어 그림 451 재사용 |
| 48 | **lamb** | 새끼 양 | /læm/ | 동물 | `en_lamb` | 기존 영어 81장 |
| 49 | **comb** | 빗 | /koʊm/ | 도구 | `comb` | 국어 그림 451 재사용 |
| 50 | **seed** | 씨앗 | /siːd/ | 자연 | `seed_v4` | 국어 그림 451 재사용 |
| 51 | **chain** | 사슬 | /tʃeɪn/ | 도구 | `chain_v4` | 국어 그림 451 재사용 |
| 52 | **toad** | 두꺼비 | /toʊd/ | 동물 | `kx_toad` | 국어 아카이브 여분 재사용 |
| 53 | **crow** | 까마귀 | /kroʊ/ | 동물 | `crow_v4` | 국어 그림 451 재사용 |
| 54 | **farm** | 농장 | /fɑrm/ | 장소 | `pic_farm` | 신규 생성 |
| 55 | **card** | 카드 | /kɑrd/ | 도구 | `pic_card` | 신규 생성 |
| 56 | **cart** | 수레 | /kɑrt/ | 탈것 | `pic_cart` | 신규 생성 |
| 57 | **port** | 항구 | /pɔrt/ | 장소 | `pic_port` | 신규 생성 |
| 58 | **torch** | 횃불 | /tɔrtʃ/ | 도구 | `pic_torch` | 신규 생성 |
| 59 | **cork** | 코르크 | /kɔrk/ | 도구 | `pic_cork` | 신규 생성 |
| 60 | **girl** | 여자아이 | /gɜrl/ | 사람 | `pic_girl` | 신규 생성 |
| 61 | **skirt** | 치마 | /skɜrt/ | 옷 | `pic_skirt` | 신규 생성 |
| 62 | **nurse** | 간호사 | /nɜrs/ | 사람 | `pic_nurse` | 신규 생성 |
| 63 | **purse** | 지갑 | /pɜrs/ | 도구 | `pic_purse` | 신규 생성 |
| 64 | **dart** | 다트 | /dɑrt/ | 도구 | `pic_dart` | 신규 생성 |
| 65 | **stork** | 황새 | /stɔrk/ | 동물 | `pic_stork` | 신규 생성 |
| 66 | **pork** | 돼지고기 | /pɔrk/ | 음식 | `pic_pork` | 신규 생성 |
| 67 | **fort** | 요새 | /fɔrt/ | 장소 | `pic_fort` | 신규 생성 |
| 68 | **porch** | 현관 | /pɔrtʃ/ | 장소 | `pic_porch` | 신규 생성 |
| 69 | **church** | 교회 | /tʃɜrtʃ/ | 장소 | `pic_church` | 신규 생성 |
| 70 | **sea** | 바다 | /siː/ | 자연 | `pic_sea` | 신규 생성 |
| 71 | **rain** | 비 | /reɪn/ | 자연 | `pic_rain` | 신규 생성 |
| 72 | **nail** | 못 | /neɪl/ | 도구 | `pic_nail` | 신규 생성 |
| 73 | **tray** | 쟁반 | /treɪ/ | 도구 | `pic_tray` | 신규 생성 |
| 74 | **cloud** | 구름 | /klaʊd/ | 자연 | `pic_cloud` | 신규 생성 |
| 75 | **room** | 방 | /ruːm/ | 장소 | `pic_room` | 신규 생성 |
| 76 | **toy** | 장난감 | /tɔɪ/ | 도구 | `pic_toy` | 신규 생성 |
| 77 | **saw** | 톱 | /sɔː/ | 도구 | `pic_saw` | 신규 생성 |
| 78 | **glue** | 풀 | /gluː/ | 도구 | `pic_glue` | 신규 생성 |
| 79 | **fruit** | 과일 | /fruːt/ | 음식 | `pic_fruit` | 신규 생성 |
| 80 | **crown** | 왕관 | /kraʊn/ | 도구 | `pic_crown` | 신규 생성 |
| 81 | **helicopter** | 헬리콥터 | /ˈhelɪkɑːptər/ | 탈것 | `helicopter` | 국어 그림 451 재사용 |
| 82 | **escalator** | 에스컬레이터 | /ˈeskəleɪtər/ | 탈것 | `escalator` | 국어 그림 451 재사용 |
| 83 | **tornado** | 회오리 | /tɔːrˈneɪdoʊ/ | 자연 | `tornado_v3` | 국어 그림 451 재사용 |
| 84 | **crosswalk** | 횡단보도 | /ˈkrɔːswɔːk/ | 장소 | `crosswalk_v3` | 국어 그림 451 재사용 |
| 85 | **waiter** | 웨이터 | /ˈweɪtər/ | 사람 | `waiter_v3` | 국어 그림 451 재사용 |
| 86 | **pharmacy** | 약국 | /ˈfɑːrməsi/ | 장소 | `pharmacy_v4` | 국어 그림 451 재사용 |
| 87 | **computer** | 컴퓨터 | /kəmˈpjuːtər/ | 도구 | `computer_v3` | 국어 그림 451 재사용 |
| 88 | **printer** | 프린터 | /ˈprɪntər/ | 도구 | `printer_v4` | 국어 그림 451 재사용 |
| 89 | **monitor** | 모니터 | /ˈmɑːnɪtər/ | 도구 | `monitor_v4` | 국어 그림 451 재사용 |
| 90 | **speaker** | 스피커 | /ˈspiːkər/ | 도구 | `speaker_v4` | 국어 그림 451 재사용 |
| 91 | **blender** | 블렌더 | /ˈblendər/ | 도구 | `blender_v4` | 국어 그림 451 재사용 |
| 92 | **toaster** | 토스터 | /ˈtoʊstər/ | 도구 | `toaster_v4` | 국어 그림 451 재사용 |
| 93 | **trumpet** | 트럼펫 | /ˈtrʌmpɪt/ | 도구 | `trumpet_v4` | 국어 그림 451 재사용 |
| 94 | **recorder** | 리코더 | /rɪˈkɔːrdər/ | 도구 | `recorder_v4` | 국어 그림 451 재사용 |
| 95 | **sandwich** | 샌드위치 | /ˈsænwɪtʃ/ | 음식 | `sandwich` | 국어 그림 451 재사용 |
| 96 | **broccoli** | 브로콜리 | /ˈbrɑːkəli/ | 음식 | `broccoli_v3` | 국어 그림 451 재사용 |
| 97 | **helmet** | 헬멧 | /ˈhelmɪt/ | 옷 | `helmet_v3` | 국어 그림 451 재사용 |
| 98 | **towel** | 타월 | /ˈtaʊəl/ | 도구 | `towel_v3` | 국어 그림 451 재사용 |
| 99 | **pancake** | 팬케이크 | /ˈpænkeɪk/ | 음식 | `pancake_v4` | 국어 그림 451 재사용 |
| 100 | **croissant** | 크루아상 | /krwɑːˈsɑːn/ | 음식 | `croissant_v4` | 국어 그림 451 재사용 |

## 5. 오답 금지 혼동쌍 (`near`)

cap↔hat, cup↔mug, bed↔cot, pen↔pin, pin↔peg, pug↔pup, pug↔dog, pup↔dog, net↔web, elk↔yak, rose↔sunflower, rock↔brick, swan↔duck, chick↔duck, plane↔kite, mushroom↔brick, sheep↔lamb, sheep↔goat, goat↔lamb, sea↔shore, light↔torch, boy↔girl, nurse↔girl, room↔house, porch↔house, room↔porch, park↔yard, park↔farm, farm↔barn, cloud↔rain, rain↔storm, snow↔storm, tornado↔storm, tornado↔cloud, trumpet↔recorder, bird↔crow, stork↔crow, stork↔bird, fork↔spoon, shirt↔coat, shirt↔skirt, coat↔skirt, car↔cart, port↔sea, port↔shore, monitor↔computer, blender↔toaster, waiter↔nurse, saw↔knife, crosswalk↔road, tray↔bowl

## 6. UI/UX 재편 — 단어 듣기와의 중복 해소

- **영어 홈 `#en-modes`**: 4 학습 카드 — ① `그림 낱말 퀴즈`(300단어, 신규 메인 어휘) · ② `소리·글자`(파닉스) · ③ `짧은 문장` · ④ `하트워드 220`.
- 기존 `단어 듣기`(최소대립쌍 소리 구분) 카드는 홈에서 내렸다. 기능은 지우지 않고 **`소리·글자` Level 3 안의 보조 블록 `#path-en-word-aux`**로 옮겼다 (묶음 3버튼 + 단계 칩 E1~E6).
- **Level 3 `#path-level`** (그림 낱말 퀴즈): `← 영어 홈` · `영어 › 그림 낱말 퀴즈` · 나이 칩 6개 + 추천 문구 · 3단 난이도 카드(추천 배지, 잠금 없음) · `#path-pic-info`(단계별 100단어 · 주제 목록 · 4지선다 안내).
- **풀이 `#en-play` (mode `pic`)**: 큰 클레이 이미지(`alt='그림'` — 정답 단어 미노출) + 컴팩트 `다시 듣기` / `느리게 0.75x` 알약(44px) + 2×2 4지선다. 첫 화면(360×640, 도크 위)에 이미지·선택지 4개가 스크롤 0으로 들어온다.
- **피드백**: 정답/오답 즉시 `단어 — 뜻 (IPA)` 표시, 오답이면 정답·뜻 안내. SRS 카드는 기존 체계 그대로 `cwen_card_en:p:<word>`.
- **복습·기록**: `enParseCardId`에 `en:p:` 추가 → 복습 탭 영어 묶음에 그림 카드가 뜨고 `startEnReview`가 같은 4지선다로 재출제. 기록 탭 최근 영어 기록 라벨 `그림 낱말`(mode `en-pic`).
- **저장 키**: 새 저장 키 없음. `cwen_card_en:p:<word>` · `cwen_best_group-<tier>:pic` · `cwen_stats.bySkill['en-pic:<tier>']` · 공용 `cwq_history_<ts>`(`mode:'en-pic'`, `sub:'en'`) · `cwq_streak`만 쓴다.
- **sw.js**: `CACHE = mallang-word-quiz-v4`, ASSETS에 `en-pic-data.js` · `en-imgdata-pic-1..4.js` 추가.

## 7. 검증 요약

- 정적·mock-DOM: `tools/test_en_pic300.py` **34/34** (300단어·이미지 디코드·정답 누설 0·난이도/나이·52키 보존)
- 기존 스위트 11종 전부 통과: `test_v40.py` 215 · `test_phase_a.py` 121 · `test_phase_b0.py` 111 · `test_phase_b1.py` 130 · `test_phase_b2.py` 203 · `test_phase_b3.py` 245 · `test_phase_b4.py` 82 · `test_phase_c1.py` 99 · `test_phase_d.py` 73 · `test_entry_path.py` 66 · `test_optimization.py` 47
- Playwright headless: `tools/verify_en_pic300.py` **108/108** (360×640 · 390×720 · 412×780) + `tools/verify_entry_path.py` **195/195**
- 스크린샷: `/workspace/downloads/en-pic300-shots/` (영어 홈 · Level 3 · easy/mid/hard 풀이 화면 × 3 뷰포트)


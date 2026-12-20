/* Phase B-0: E1 파일럿 오디오 스프라이트 인덱스 + 최소대립쌍 데이터 (tools/build_en_data_e1.py 생성) */
window.CWEN_AUDIO = {
 "id": "e1-pilot",
 "stage": "E1",
 "title": "E1 단모음 CVC 샘플",
 "file": "en-sprite-e1.mp3",
 "voice": "Aoede",
 "sampleRate": 22050,
 "bitrateKbps": 48,
 "duration": 19.419,
 "roundSize": 10,
 "slowRate": 0.75,
 "vowelGuide": {
  "a": {
   "ipa": "/æ/",
   "hint": "애",
   "desc": "입을 크게 벌려 “애”"
  },
  "e": {
   "ipa": "/e/",
   "hint": "에",
   "desc": "입을 살짝 벌려 “에”"
  },
  "i": {
   "ipa": "/ɪ/",
   "hint": "이",
   "desc": "짧게 “이”"
  },
  "o": {
   "ipa": "/ɑ/",
   "hint": "아",
   "desc": "입을 동그랗게 “아”"
  },
  "u": {
   "ipa": "/ʌ/",
   "hint": "어",
   "desc": "짧게 “어”"
  }
 },
 "words": {
  "cat": {
   "ko": "고양이",
   "ipa": "/kæt/",
   "vowel": "a",
   "img": "mama_cat_v3",
   "start": 0.12,
   "end": 0.742,
   "vowelIdx": 1
  },
  "cot": {
   "ko": "아기 침대",
   "ipa": "/kɑt/",
   "vowel": "o",
   "start": 1.142,
   "end": 1.808,
   "vowelIdx": 1
  },
  "cap": {
   "ko": "야구 모자",
   "ipa": "/kæp/",
   "vowel": "a",
   "start": 2.208,
   "end": 2.905,
   "vowelIdx": 1
  },
  "cop": {
   "ko": "경찰관",
   "ipa": "/kɑp/",
   "vowel": "o",
   "start": 3.305,
   "end": 4.014,
   "vowelIdx": 1
  },
  "hat": {
   "ko": "챙 넓은 모자",
   "ipa": "/hæt/",
   "vowel": "a",
   "start": 4.414,
   "end": 5.071,
   "vowelIdx": 1
  },
  "hot": {
   "ko": "뜨거운",
   "ipa": "/hɑt/",
   "vowel": "o",
   "start": 5.471,
   "end": 6.104,
   "vowelIdx": 1
  },
  "bag": {
   "ko": "가방",
   "ipa": "/bæg/",
   "vowel": "a",
   "img": "school_bag_v4",
   "start": 6.504,
   "end": 7.167,
   "vowelIdx": 1
  },
  "bug": {
   "ko": "벌레",
   "ipa": "/bʌg/",
   "vowel": "u",
   "start": 7.567,
   "end": 8.149,
   "vowelIdx": 1
  },
  "pin": {
   "ko": "핀",
   "ipa": "/pɪn/",
   "vowel": "i",
   "start": 8.549,
   "end": 9.111,
   "vowelIdx": 1
  },
  "pen": {
   "ko": "펜",
   "ipa": "/pen/",
   "vowel": "e",
   "start": 9.511,
   "end": 10.062,
   "vowelIdx": 1
  },
  "sit": {
   "ko": "앉다",
   "ipa": "/sɪt/",
   "vowel": "i",
   "start": 10.462,
   "end": 11.206,
   "vowelIdx": 1
  },
  "set": {
   "ko": "놓다",
   "ipa": "/set/",
   "vowel": "e",
   "start": 11.606,
   "end": 12.304,
   "vowelIdx": 1
  },
  "big": {
   "ko": "큰",
   "ipa": "/bɪg/",
   "vowel": "i",
   "start": 12.704,
   "end": 13.259,
   "vowelIdx": 1
  },
  "bed": {
   "ko": "침대",
   "ipa": "/bed/",
   "vowel": "e",
   "start": 13.659,
   "end": 14.247,
   "vowelIdx": 1
  },
  "bad": {
   "ko": "나쁜",
   "ipa": "/bæd/",
   "vowel": "a",
   "start": 14.647,
   "end": 15.284,
   "vowelIdx": 1
  },
  "cup": {
   "ko": "컵",
   "ipa": "/kʌp/",
   "vowel": "u",
   "img": "tea_cup_v3",
   "start": 15.684,
   "end": 16.25,
   "vowelIdx": 1
  },
  "dog": {
   "ko": "개",
   "ipa": "/dɔg/",
   "vowel": "o",
   "start": 16.65,
   "end": 17.351,
   "vowelIdx": 1
  },
  "dig": {
   "ko": "파다",
   "ipa": "/dɪg/",
   "vowel": "i",
   "start": 17.751,
   "end": 18.308,
   "vowelIdx": 1
  },
  "pig": {
   "ko": "돼지",
   "ipa": "/pɪg/",
   "vowel": "i",
   "img": "pig",
   "start": 18.708,
   "end": 19.169,
   "vowelIdx": 1
  }
 },
 "pairs": [
  {
   "id": "p01",
   "a": "cat",
   "b": "cot",
   "diff": 1,
   "focus": "vowel",
   "skill": "a-o",
   "skillLabel": "a ↔ o",
   "preview": false,
   "rule": "가운데 모음이 달라요. cat의 a는 /æ/(애), cot의 o는 /ɑ/(아) — 귀 기울여 들어 봐요!"
  },
  {
   "id": "p02",
   "a": "cap",
   "b": "cop",
   "diff": 1,
   "focus": "vowel",
   "skill": "a-o",
   "skillLabel": "a ↔ o",
   "preview": false,
   "rule": "가운데 모음이 달라요. cap의 a는 /æ/(애), cop의 o는 /ɑ/(아)예요."
  },
  {
   "id": "p03",
   "a": "hat",
   "b": "hot",
   "diff": 1,
   "focus": "vowel",
   "skill": "a-o",
   "skillLabel": "a ↔ o",
   "preview": false,
   "rule": "가운데 모음이 달라요. hat의 a는 /æ/(애), hot의 o는 /ɑ/(아)예요."
  },
  {
   "id": "p04",
   "a": "bag",
   "b": "bug",
   "diff": 1,
   "focus": "vowel",
   "skill": "a-u",
   "skillLabel": "a ↔ u",
   "preview": true,
   "rule": "가운데 모음이 달라요. bag의 a는 /æ/(애), bug의 u는 /ʌ/(어)예요."
  },
  {
   "id": "p05",
   "a": "pin",
   "b": "pen",
   "diff": 1,
   "focus": "vowel",
   "skill": "i-e",
   "skillLabel": "i ↔ e",
   "preview": true,
   "rule": "가운데 모음이 달라요. pin의 i는 /ɪ/(이), pen의 e는 /e/(에) — 짧고 또렷하게 들어요."
  },
  {
   "id": "p06",
   "a": "sit",
   "b": "set",
   "diff": 1,
   "focus": "vowel",
   "skill": "i-e",
   "skillLabel": "i ↔ e",
   "preview": true,
   "rule": "가운데 모음이 달라요. sit의 i는 /ɪ/(이), set의 e는 /e/(에)예요."
  },
  {
   "id": "p07",
   "a": "big",
   "b": "bug",
   "diff": 1,
   "focus": "vowel",
   "skill": "i-u",
   "skillLabel": "i ↔ u",
   "preview": true,
   "rule": "가운데 모음이 달라요. big의 i는 /ɪ/(이), bug의 u는 /ʌ/(어)예요."
  },
  {
   "id": "p08",
   "a": "bed",
   "b": "bad",
   "diff": 1,
   "focus": "vowel",
   "skill": "e-a",
   "skillLabel": "e ↔ a",
   "preview": true,
   "rule": "가운데 모음이 달라요. bed의 e는 /e/(에), bad의 a는 /æ/(애)예요."
  },
  {
   "id": "p09",
   "a": "cup",
   "b": "cap",
   "diff": 1,
   "focus": "vowel",
   "skill": "u-a",
   "skillLabel": "u ↔ a",
   "preview": true,
   "rule": "가운데 모음이 달라요. cup의 u는 /ʌ/(어), cap의 a는 /æ/(애)예요."
  },
  {
   "id": "p10",
   "a": "dog",
   "b": "dig",
   "diff": 1,
   "focus": "vowel",
   "skill": "o-i",
   "skillLabel": "o ↔ i",
   "preview": false,
   "rule": "가운데 모음이 달라요. dog의 o는 /ɑ/(아), dig의 i는 /ɪ/(이)예요."
  },
  {
   "id": "p11",
   "a": "pig",
   "b": "big",
   "diff": 0,
   "focus": "consonant",
   "skill": "p-b",
   "skillLabel": "p ↔ b",
   "preview": true,
   "rule": "첫소리가 달라요. pig는 /p/(퍼), big은 /b/(브) — 가운데 i는 둘 다 /ɪ/(이)예요."
  }
 ],
 "questions": [
  {
   "id": "p01:cat",
   "pairId": "p01",
   "target": "cat",
   "other": "cot",
   "skill": "a-o",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p01:cot",
   "pairId": "p01",
   "target": "cot",
   "other": "cat",
   "skill": "a-o",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p02:cap",
   "pairId": "p02",
   "target": "cap",
   "other": "cop",
   "skill": "a-o",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p02:cop",
   "pairId": "p02",
   "target": "cop",
   "other": "cap",
   "skill": "a-o",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p03:hat",
   "pairId": "p03",
   "target": "hat",
   "other": "hot",
   "skill": "a-o",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p03:hot",
   "pairId": "p03",
   "target": "hot",
   "other": "hat",
   "skill": "a-o",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p04:bag",
   "pairId": "p04",
   "target": "bag",
   "other": "bug",
   "skill": "a-u",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p04:bug",
   "pairId": "p04",
   "target": "bug",
   "other": "bag",
   "skill": "a-u",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p05:pin",
   "pairId": "p05",
   "target": "pin",
   "other": "pen",
   "skill": "i-e",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p05:pen",
   "pairId": "p05",
   "target": "pen",
   "other": "pin",
   "skill": "i-e",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p06:sit",
   "pairId": "p06",
   "target": "sit",
   "other": "set",
   "skill": "i-e",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p06:set",
   "pairId": "p06",
   "target": "set",
   "other": "sit",
   "skill": "i-e",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p07:big",
   "pairId": "p07",
   "target": "big",
   "other": "bug",
   "skill": "i-u",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p07:bug",
   "pairId": "p07",
   "target": "bug",
   "other": "big",
   "skill": "i-u",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p08:bed",
   "pairId": "p08",
   "target": "bed",
   "other": "bad",
   "skill": "e-a",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p08:bad",
   "pairId": "p08",
   "target": "bad",
   "other": "bed",
   "skill": "e-a",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p09:cup",
   "pairId": "p09",
   "target": "cup",
   "other": "cap",
   "skill": "u-a",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p09:cap",
   "pairId": "p09",
   "target": "cap",
   "other": "cup",
   "skill": "u-a",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p10:dog",
   "pairId": "p10",
   "target": "dog",
   "other": "dig",
   "skill": "o-i",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p10:dig",
   "pairId": "p10",
   "target": "dig",
   "other": "dog",
   "skill": "o-i",
   "diff": 1,
   "focus": "vowel"
  },
  {
   "id": "p11:pig",
   "pairId": "p11",
   "target": "pig",
   "other": "big",
   "skill": "p-b",
   "diff": 0,
   "focus": "consonant"
  },
  {
   "id": "p11:big",
   "pairId": "p11",
   "target": "big",
   "other": "pig",
   "skill": "p-b",
   "diff": 0,
   "focus": "consonant"
  }
 ]
};

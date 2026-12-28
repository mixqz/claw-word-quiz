/* 말랑 낱말 퀴즈 — 오프라인 서비스 워커
   정적 데이터·오디오는 캐시 우선, 문서(index.html)는 최신 우선 + 캐시 폴백.
   글꼴 파일은 번들하지 않는다(앱이 Jua/Pretendard 를 이름으로 제공).
   자산이 바뀐 배포마다 CACHE 버전을 올려 옛 캐시를 비운다. */
var CACHE = 'mallang-word-quiz-v13';
var ASSETS = [
  './', './index.html', './manifest.webmanifest',
  './icons/icon-192.png', './icons/icon-512.png',
  './math-units.js', './math-engine.js',
  './ko-vocab.js', './ko-read.js', './ko-diag.js', './ko-dict-audio.js',
  './ko-audio-play.js', './ko-audio-dict.js', './ko-audio-extra.js',
  './en-audio-e0.js', './en-audio-e1.js', './en-audio-e2.js', './en-audio-e3.js',
  './en-audio-e4.js', './en-audio-e5.js', './en-audio-e6.js', './en-audio-hw.js',
  './en-imgdata-e1.js', './en-imgdata-e23.js', './en-imgdata-e456.js',
  './en-pic-data.js', './en-imgdata-pic-1.js', './en-imgdata-pic-2.js', './en-imgdata-pic-3.js', './en-imgdata-pic-4.js',
  './en-audio-pic-easy.js', './en-audio-pic-mid.js', './en-audio-pic-hard.js',
  './en-sprite-e0.mp3', './en-sprite-e1.mp3', './en-sprite-e2.mp3', './en-sprite-e3.mp3',
  './en-sprite-e4.mp3', './en-sprite-e5.mp3', './en-sprite-e6.mp3', './en-sprite-hw.mp3',
  './ko-sprite-dict.mp3', './ko-sprite-read.mp3',
  './play-games-data.js', './play-games.js',
  './toddler-play-data.js', './toddler-play.js',
  './clay-img-story.js', './clay-img-safety.js', './clay-img-size.js'
];
for (var i = 1; i <= 16; i++) ASSETS.push('./imgdata-' + i + '.js');

self.addEventListener('install', function(e){
  e.waitUntil(caches.open(CACHE).then(function(c){ return c.addAll(ASSETS); }).then(function(){ return self.skipWaiting(); }));
});

self.addEventListener('activate', function(e){
  e.waitUntil(caches.keys().then(function(keys){
    return Promise.all(keys.map(function(k){ return k === CACHE ? null : caches.delete(k); }));
  }).then(function(){ return self.clients.claim(); }));
});

self.addEventListener('fetch', function(e){
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  var isDoc = (req.mode === 'navigate' || url.pathname.endsWith('/index.html'));
  if (isDoc){
    e.respondWith(fetch(req).then(function(res){
      var copy = res.clone();
      caches.open(CACHE).then(function(c){ c.put('./index.html', copy); });
      return res;
    }).catch(function(){ return caches.match('./index.html') || caches.match('./'); }));
    return;
  }
  e.respondWith(caches.match(req).then(function(hit){
    return hit || fetch(req).then(function(res){
      if (res && res.ok){
        var copy = res.clone();
        caches.open(CACHE).then(function(c){ c.put(req, copy); });
      }
      return res;
    });
  }));
});

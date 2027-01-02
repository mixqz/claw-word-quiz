/* 말랑 낱말 퀴즈 — 오프라인 서비스 워커
   문서·정적 데이터·오디오는 같은 버전의 캐시에서 제공한다.
   새 버전은 설치를 마치고 기존 열린 퀴즈가 종료된 뒤 활성화된다.
   글꼴 파일은 번들하지 않는다(앱이 Jua/Pretendard 를 이름으로 제공).
   자산이 바뀐 배포마다 CACHE 버전을 올려 옛 캐시를 비운다. */
var CACHE = 'mallang-word-quiz-v24';
var ASSETS = [
  './', './index.html', './manifest.webmanifest',
  './icons/icon-192.png', './icons/icon-512.png',
  './math-units.js', './math-engine.js',
  './curriculum-data.js', './curriculum-engine.js', './curriculum-ui.js', './curriculum.css', './curriculum-art.js',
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

ASSETS.push(
  './assets/pickle-v22/en_bag.webp',
  './assets/pickle-v22/en_bed.webp',
  './assets/pickle-v22/en_box.webp',
  './assets/pickle-v22/en_cap.webp',
  './assets/pickle-v22/en_cat.webp',
  './assets/pickle-v22/en_cup.webp',
  './assets/pickle-v22/en_dog.webp',
  './assets/pickle-v22/en_fox.webp',
  './assets/pickle-v22/en_hat.webp',
  './assets/pickle-v22/en_map.webp',
  './assets/pickle-v22/en_mat.webp',
  './assets/pickle-v22/en_pen.webp',
  './assets/pickle-v22/en_pig.webp',
  './assets/pickle-v22/en_pot.webp',
  './assets/pickle-v22/math_unit_ball.webp',
  './assets/pickle-v22/math_unit_block.webp',
  './assets/pickle-v22/math_unit_button.webp',
  './assets/pickle-v22/math_unit_candy.webp',
  './assets/pickle-v22/math_unit_fish.webp',
  './assets/pickle-v22/math_unit_flower.webp',
  './assets/pickle-v22/math_unit_marble.webp',
  './assets/pickle-v22/math_unit_shell.webp',
  './assets/pickle-v22/math_unit_star.webp',
  './assets/pickle-v22/math_unit_teddy_bear.webp',
  './assets/pickle-v22/scene_flowerpot.webp',
  './assets/pickle-v22/scene_fridge.webp',
  './assets/pickle-v22/scene_handwash.webp',
  './assets/pickle-v22/scene_library.webp',
  './assets/pickle-v22/scene_park.webp',
  './assets/pickle-v22/scene_playground.webp',
  './assets/pickle-v22/scene_postbox.webp',
  './assets/pickle-v22/scene_rain_window.webp',
  './assets/pickle-v22/scene_school.webp',
  './assets/pickle-v22/scene_seed.webp',
  './assets/pickle-v22/scene_sprout.webp',
  './assets/pickle-v22/sort_animal_octopus.webp',
  './assets/pickle-v22/sort_animal_rabbit.webp',
  './assets/pickle-v22/sort_animal_sheep.webp',
  './assets/pickle-v22/sort_clothes_coat.webp',
  './assets/pickle-v22/sort_clothes_gloves.webp',
  './assets/pickle-v22/sort_clothes_scarf.webp',
  './assets/pickle-v22/sort_clothes_sneaker.webp',
  './assets/pickle-v22/sort_clothes_sock.webp',
  './assets/pickle-v22/sort_food_carrot.webp',
  './assets/pickle-v22/sort_fruit_apple.webp',
  './assets/pickle-v22/sort_fruit_grape.webp',
  './assets/pickle-v22/sort_fruit_pear.webp',
  './assets/pickle-v22/sort_fruit_strawberry.webp',
  './assets/pickle-v22/sort_life_bowl.webp',
  './assets/pickle-v22/sort_life_chair.webp',
  './assets/pickle-v22/sort_life_clock.webp',
  './assets/pickle-v22/sort_life_fork.webp',
  './assets/pickle-v22/sort_life_plate.webp',
  './assets/pickle-v22/sort_life_soap.webp',
  './assets/pickle-v22/sort_life_toothbrush.webp',
  './assets/pickle-v22/sort_life_umbrella.webp',
  './assets/pickle-v22/sort_school_book.webp',
  './assets/pickle-v22/sort_school_colored_pencil.webp',
  './assets/pickle-v22/sort_school_pencil.webp',
  './assets/pickle-v22/sort_toy_balloon.webp',
  './assets/pickle-v22/sort_toy_kite.webp',
  './assets/pickle-v22/sort_transport_bicycle.webp',
  './assets/pickle-v22/sort_transport_bus.webp',
  './assets/pickle-v22/sort_transport_car.webp',
  './assets/pickle-v22/sort_transport_train.webp'
);


ASSETS.push(
  './assets/pickle-v23/en_bat.webp',
  './assets/pickle-v23/en_fan.webp',
  './assets/pickle-v23/en_kid.webp',
  './assets/pickle-v23/en_log.webp',
  './assets/pickle-v23/en_mop.webp',
  './assets/pickle-v23/en_pan.webp',
  './assets/pickle-v23/en_rat.webp',
  './assets/pickle-v23/en_van.webp',
  './assets/pickle-v23/scene_event_hall.webp',
  './assets/pickle-v23/scene_plant_evidence.webp',
  './assets/pickle-v23/story_handwash_rinse.webp',
  './assets/pickle-v23/story_handwash_soap.webp',
  './assets/pickle-v23/story_handwash_wet.webp',
  './assets/pickle-v23/story_letter_envelope.webp',
  './assets/pickle-v23/story_letter_post.webp',
  './assets/pickle-v23/story_letter_write.webp'
);
ASSETS.push(
  './assets/pickle-v24/blocks_done.webp',
  './assets/pickle-v24/blocks_fetch.webp',
  './assets/pickle-v24/blocks_stack.webp',
  './assets/pickle-v24/draw_color.webp',
  './assets/pickle-v24/draw_outline.webp',
  './assets/pickle-v24/draw_paper.webp',
  './assets/pickle-v24/drawing_envelope.webp',
  './assets/pickle-v24/drawing_give.webp',
  './assets/pickle-v24/drawing_make.webp',
  './assets/pickle-v24/en_tin_cup.webp',
  './assets/pickle-v24/en_water.webp',
  './assets/pickle-v24/gift_box.webp',
  './assets/pickle-v24/gift_give.webp',
  './assets/pickle-v24/gift_wrap.webp',
  './assets/pickle-v24/juice_cup.webp',
  './assets/pickle-v24/juice_drink.webp',
  './assets/pickle-v24/juice_pour.webp',
  './assets/pickle-v24/library_borrow.webp',
  './assets/pickle-v24/library_read.webp',
  './assets/pickle-v24/library_return.webp',
  './assets/pickle-v24/milk_buy.webp',
  './assets/pickle-v24/milk_fridge.webp',
  './assets/pickle-v24/milk_home.webp',
  './assets/pickle-v24/rain_check.webp',
  './assets/pickle-v24/rain_umbrella.webp',
  './assets/pickle-v24/rain_walk.webp',
  './assets/pickle-v24/read_gift.webp',
  './assets/pickle-v24/read_ginkgo.webp',
  './assets/pickle-v24/read_pencil.webp',
  './assets/pickle-v24/safety_ballhelp.webp',
  './assets/pickle-v24/safety_crosswait.webp',
  './assets/pickle-v24/safety_friend.webp',
  './assets/pickle-v24/safety_glass_fixed.webp',
  './assets/pickle-v24/safety_helmet.webp',
  './assets/pickle-v24/safety_hot.webp',
  './assets/pickle-v24/safety_lostshop.webp',
  './assets/pickle-v24/safety_medicine.webp',
  './assets/pickle-v24/safety_outlet.webp',
  './assets/pickle-v24/safety_pool.webp',
  './assets/pickle-v24/safety_stranger.webp',
  './assets/pickle-v24/safety_wetstairs.webp',
  './assets/pickle-v24/seed_hole.webp',
  './assets/pickle-v24/seed_in.webp',
  './assets/pickle-v24/seed_water.webp',
  './assets/pickle-v24/shoes_exit.webp',
  './assets/pickle-v24/shoes_find.webp',
  './assets/pickle-v24/shoes_wear_fixed.webp'
);


var SCOPE = new URL(self.registration.scope);
var INDEX = new URL('./index.html', SCOPE).href;
var ROOT = SCOPE.href;
var ASSET_URLS = ASSETS.map(function(asset){ return new URL(asset, SCOPE).href; });

// Precache every revision atomically. Don't reuse older HTTP cache entries.

self.addEventListener('install', function(e){
  e.waitUntil(caches.open(CACHE).then(function(cache){
    return cache.addAll(ASSET_URLS.map(function(url){ return new Request(url, { cache: 'reload' }); }));
  }));
  // Let any running quiz keep its original worker until it closes.
});

self.addEventListener('activate', function(e){
  e.waitUntil(caches.keys().then(function(keys){
    return Promise.all(keys.filter(function(key){
      return key !== CACHE && /^mallang-word-quiz-v[0-9]+$/.test(key);
    }).map(function(key){ return caches.delete(key); }));
  }));
});

function isHtml(response){
  return response && response.ok && response.status === 200
    && /^text\/html(?:;|$)/i.test(response.headers.get('Content-Type') || '');
}

async function cacheResponse(cache, key, response){
  // Cache failures (e.g. device quota) must not break a valid network response.
  try { await cache.put(key, response.clone()); } catch (error) {}
}

async function appDocument(request, cache){
  var hit = await cache.match(INDEX);
  if (isHtml(hit)) return hit;
  hit = await cache.match(ROOT);
  if (isHtml(hit)) return hit;
  try {
    var response = await fetch(request);
    if (isHtml(response)) await cacheResponse(cache, INDEX, response);
    return response;
  } catch (error) {
    return new Response('아직 오프라인에서 열 수 없어요. 인터넷에 연결한 뒤 다시 열어 주세요.', {
      status: 503, headers: { 'Content-Type': 'text/plain; charset=utf-8' }
    });
  }
}

// Audio seeking uses single HTTP byte ranges. Cache only whole audio files;
// synthesize valid 206 responses from those files when online or offline.
async function audioRange(response, range){
  var match = /^bytes=(\d*)-(\d*)$/i.exec(range);
  var buffer = await response.arrayBuffer();
  var size = buffer.byteLength;
  var start = match && match[1] ? Number(match[1]) : 0;
  var end = match && match[2] ? Number(match[2]) : size - 1;
  if (match && !match[1] && match[2]){
    start = Math.max(0, size - Number(match[2]));
    end = size - 1;
  }
  end = Math.min(end, size - 1);
  if (!match || (!match[1] && !match[2]) || !size || !Number.isSafeInteger(start)
      || !Number.isSafeInteger(end) || start < 0 || start >= size || end < start){
    return new Response(null, { status: 416, headers: { 'Content-Range': 'bytes */' + size } });
  }
  var headers = new Headers();
  headers.set('Content-Type', response.headers.get('Content-Type') || 'audio/mpeg');
  headers.set('Accept-Ranges', 'bytes');
  headers.set('Content-Range', 'bytes ' + start + '-' + end + '/' + size);
  headers.set('Content-Length', String(end - start + 1));
  return new Response(buffer.slice(start, end + 1), { status: 206, headers: headers });
}

async function appAsset(request, cache, url){
  var hit = await cache.match(url.href);
  var range = request.headers.get('Range');
  if (hit && hit.ok && hit.status === 200){
    if (range && /\.mp3$/i.test(url.pathname)) return audioRange(hit, range);
    return hit;
  }
  try {
    var response = await fetch(request);
    if (response.ok && response.status === 200 && !range) await cacheResponse(cache, url.href, response);
    return response;
  } catch (error) {
    return new Response(null, { status: 503 });
  }
}

self.addEventListener('fetch', function(e){
  var request = e.request;
  if (request.method !== 'GET') return;
  var url = new URL(request.url);
  if (url.origin !== SCOPE.origin || !url.pathname.startsWith(SCOPE.pathname)) return;
  var shell = url.pathname === SCOPE.pathname || url.pathname === new URL(INDEX).pathname;
  if (shell && (request.mode === 'navigate' || url.pathname === new URL(INDEX).pathname)){
    e.respondWith(caches.open(CACHE).then(function(cache){ return appDocument(request, cache); }));
    return;
  }
  // Never add arbitrary URLs (including sibling apps on GitHub Pages) to this cache.
  if (ASSET_URLS.indexOf(url.href) < 0) return;
  e.respondWith(caches.open(CACHE).then(function(cache){ return appAsset(request, cache, url); }));
});

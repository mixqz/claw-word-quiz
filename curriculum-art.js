/* v22 Pickle-generated clay artwork. Illustrations are presentation only:
 * never change curriculum IDs, answers, scoring, storage or review evidence. */
(function(root,factory){const art=factory();if(typeof module==='object'&&module.exports)module.exports=art;else root.CWQCurriculumArt=art;})(typeof window!=='undefined'?window:globalThis,function(){
  'use strict';
  // Exact, reviewed labels only. Never guess from a substring in a sentence.
  const labels=Object.freeze({
    '🌀 선풍기':'en_fan','🦇 박쥐':'en_bat','🐀 쥐':'en_rat','🚐 승합차':'en_van','🍳 프라이팬':'en_pan','🧹 대걸레':'en_mop','🪵 통나무':'en_log','🧒 아이':'en_kid',
    '🎒 가방':'en_bag','🛏️ 침대':'en_bed','📦 상자':'en_box','🧢 야구 모자':'en_cap','🧢 모자':'en_cap','🐈 고양이':'en_cat','☕ 컵':'en_cup','🐕 개':'en_dog','🦊 여우':'en_fox','👒 챙 모자':'en_hat','👒 모자':'en_hat','🗺️ 지도':'en_map','▧ 매트':'en_mat','🖊️ 펜':'en_pen','🐖 돼지':'en_pig','🍲 냄비':'en_pot',
    '🍎 사과':'sort_fruit_apple','🚗 자동차':'sort_transport_car','🧦 양말':'sort_clothes_sock','✏️ 연필':'sort_school_pencil','🧸 인형':'math_unit_teddy_bear','🚌 버스':'sort_transport_bus','🥕 당근':'sort_food_carrot','👟 운동화':'sort_clothes_sneaker','🧥 외투':'sort_clothes_coat','🍐 배':'sort_fruit_pear','📗 책':'sort_school_book','📚 책':'sort_school_book','🍇 포도':'sort_fruit_grape','🪥 칫솔':'sort_life_toothbrush','🍓 딸기':'sort_fruit_strawberry','🚲 자전거':'sort_transport_bicycle','🥣 그릇':'sort_life_bowl','🖍️ 색연필':'sort_school_colored_pencil','🧼 비누':'sort_life_soap','🍽️ 접시':'sort_life_plate','🚂 기차':'sort_transport_train','☂️ 우산':'sort_life_umbrella','🪑 의자':'sort_life_chair','🧤 장갑':'sort_clothes_gloves','🧣 목도리':'sort_clothes_scarf','🎈 풍선':'sort_toy_balloon','🍴 포크':'sort_life_fork','🐙 문어':'sort_animal_octopus','🐑 양':'sort_animal_sheep','🐇 토끼':'sort_animal_rabbit','🕰️ 시계':'sort_life_clock','🪁 연':'sort_toy_kite',
    '가방':'en_bag','침대':'en_bed','상자':'en_box','고양이':'en_cat','컵':'en_cup','개':'en_dog','강아지':'en_dog','여우':'en_fox','모자':'en_hat','지도':'en_map','펜':'en_pen','돼지':'en_pig','냄비':'en_pot','사과':'sort_fruit_apple','자동차':'sort_transport_car','기차':'sort_transport_train','연필':'sort_school_pencil'
  });
  const counters=Object.freeze({'사과':'sort_fruit_apple','별':'math_unit_star','물고기':'math_unit_fish','공':'math_unit_ball','색연필':'sort_school_colored_pencil','배':'sort_fruit_pear','꽃':'math_unit_flower','딸기':'sort_fruit_strawberry','조개':'math_unit_shell','곰 인형':'math_unit_teddy_bear','단추':'math_unit_button','당근':'sort_food_carrot','블록':'math_unit_block','구슬':'math_unit_marble'});
  // Related scenes only after feedback or worked examples. They are not
  // literal depictions of every detail of the passage and cannot leak answers.
  const scenes=Object.freeze({'read-0':['scene_rain_window'],'read-1':['scene_seed','scene_sprout'],'read-2':['scene_library'],'read-3':['scene_park'],'read-4':['scene_fridge'],'read-6':['scene_playground','scene_park'],'read-11':['scene_school'],'story-0':['scene_handwash'],'story-1':['scene_postbox'],'story-2':['scene_seed','scene_flowerpot','scene_sprout'],'story-5':['scene_library'],'story-8':['scene_rain_window'],'story-9':['scene_fridge'],'safe-4':['scene_playground'],'evidence-v23-growth':['scene_plant_evidence','scene_flowerpot','scene_sprout'],'evidence-v23-hall':['scene_event_hall'],'evidence-3':['scene_library']});
  const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k)?o[k]:null;
  const storyTiles=Object.freeze({
    'story-0':{'물을 묻혀요':'story_handwash_wet','비누로 손을 문질러요':'story_handwash_soap','물로 깨끗이 헹궈요':'story_handwash_rinse'},
    'story-1':{'편지를 써요':'story_letter_write','봉투에 넣어요':'story_letter_envelope','우체통에 넣어요':'story_letter_post'}
  });
  const newer=new Set(['en_fan','en_bat','en_rat','en_van','en_pan','en_mop','en_log','en_kid',
    'story_handwash_wet','story_handwash_soap','story_handwash_rinse','scene_event_hall',
    'story_letter_write','story_letter_envelope','story_letter_post','scene_plant_evidence']);
  const path=id=>'assets/pickle-'+(newer.has(id)?'v23':'v22')+'/'+id+'.webp';
  function tiles(lesson,item){
    if(lesson!=='play-story'||!item||item.kind!=='tiles')return null;
    const map=own(storyTiles,item.id);if(!map)return null;
    const a=item.options.map(x=>own(map,x));
    return a.every(Boolean)&&new Set(a).size===a.length?a:null;
  }
  function choices(lesson,item){
    // An entire option set uses illustrations or none; never single out a
    // correct choice. Position/composition questions retain their text.
    if(!item||item.kind!=='choice'||!['play-sort','en-listen','en-word-read','en-text-read','en-sentence'].includes(lesson))return null;
    const a=item.options.map(x=>lesson==='en-sentence'&&item.id==='sentence-s4'&&x==='모자'?'en_cap':own(labels,x));
    return a.every(Boolean)&&new Set(a).size===a.length?a:null;
  }
  function counter(item){return item&&['count','split'].includes(item.kind)?own(counters,item.objectLabel):null;}
  function display(lesson,item){return item&&['en-cvc','ko-syllable'].includes(lesson)?own(labels,item.display):null;}
  function feedback(lesson,item){
    if(!item)return [];
    if(['ko-reading','ko-evidence','play-story','play-safety'].includes(lesson))return own(scenes,item.id)||[];
    // Candy describes a single object, not a group or the resulting quotient.
    if(lesson==='ma-divide'&&item.id.startsWith('divide-')&&Number(item.id.slice(7))>=4)return ['math_unit_candy'];
    return [];
  }
  return Object.freeze({choices,counter,display,feedback,tiles,path});
});

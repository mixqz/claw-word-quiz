/* 말랑 낱말 퀴즈 v1.1 — mock DOM & localStorage 하네스 (quickjs용)
   실제 index.html 의 인라인 스크립트를 고치지 않고 그대로 돌려서 검증한다. */
var __SEED__ = (typeof __SEED__ !== 'undefined' && __SEED__) ? __SEED__ : {};
var __WRITES__ = [];
var STORAGE = {};
(function(){
  for (var k in __SEED__) if (Object.prototype.hasOwnProperty.call(__SEED__, k)) STORAGE[k] = String(__SEED__[k]);
})();

var localStorage = {
  get length(){ return Object.keys(STORAGE).length; },
  key: function(i){ var ks = Object.keys(STORAGE); return i < ks.length ? ks[i] : null; },
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(STORAGE, k) ? STORAGE[k] : null; },
  setItem: function(k, v){ __WRITES__.push(['set', k]); STORAGE[k] = String(v); },
  removeItem: function(k){ __WRITES__.push(['remove', k]); delete STORAGE[k]; },
  clear: function(){ for (var k in STORAGE) delete STORAGE[k]; }
};
function __snapshotStorage(){ return JSON.stringify(STORAGE); }
function __writeLog(){ return JSON.stringify(__WRITES__); }
function __clearWriteLog(){ __WRITES__.length = 0; }

var setTimeout = function(fn, ms){ return 1; };
var clearTimeout = function(id){};

function decodeEntities(s){
  return String(s).replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&');
}
function encodeAttr(s){
  return String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

var VOID_TAGS = { img: 1, br: 1, hr: 1, input: 1, meta: 1, link: 1, path: 0 };

function Element(tagName){
  this.tagName = String(tagName).toUpperCase();
  this._attrs = {};
  this._nodes = [];
  this._listeners = {};
  this._style = {};
  this.parentNode = null;
  this.onclick = null;
  this.offsetWidth = 0;
}
Object.defineProperty(Element.prototype, 'classList', {
  get: function(){
    var el = this;
    return {
      contains: function(c){ return (' ' + (el.className || '') + ' ').indexOf(' ' + c + ' ') !== -1; },
      add: function(c){
        if (!this.contains(c)) el.className = (el.className ? el.className + ' ' : '') + c;
      },
      remove: function(c){
        var parts = (el.className || '').split(/\s+/).filter(function(x){ return x && x !== c; });
        el.className = parts.join(' ');
      },
      toggle: function(c, force){
        var on = (force === undefined) ? !this.contains(c) : !!force;
        if (on) this.add(c); else this.remove(c);
        return on;
      }
    };
  }
});
(function(){
  Object.defineProperty(Element.prototype, 'className', {
    get: function(){ return this._attrs['class'] || ''; },
    set: function(v){ this._attrs['class'] = String(v); }
  });
  Object.defineProperty(Element.prototype, 'id', {
    get: function(){ return this._attrs['id'] || ''; },
    set: function(v){ this._attrs['id'] = String(v); }
  });
  Object.defineProperty(Element.prototype, 'hidden', {
    get: function(){ return Object.prototype.hasOwnProperty.call(this._attrs, 'hidden'); },
    set: function(v){ if (v) this._attrs['hidden'] = ''; else delete this._attrs['hidden']; }
  });
  Object.defineProperty(Element.prototype, 'disabled', {
    get: function(){ return Object.prototype.hasOwnProperty.call(this._attrs, 'disabled'); },
    set: function(v){ if (v) this._attrs['disabled'] = ''; else delete this._attrs['disabled']; }
  });
  Object.defineProperty(Element.prototype, 'style', {
    get: function(){ return this._style; },
    set: function(v){ parseStyleInto(this._style, String(v)); }
  });
  Object.defineProperty(Element.prototype, 'children', {
    get: function(){
      var out = [];
      for (var i = 0; i < this._nodes.length; i++) if (typeof this._nodes[i] !== 'string') out.push(this._nodes[i]);
      return out;
    }
  });
  Object.defineProperty(Element.prototype, 'textContent', {
    get: function(){
      var out = '';
      for (var i = 0; i < this._nodes.length; i++){
        var n = this._nodes[i];
        out += (typeof n === 'string') ? n : n.textContent;
      }
      return out;
    },
    set: function(v){ this._nodes = [String(v)]; }
  });
  Object.defineProperty(Element.prototype, 'innerHTML', {
    get: function(){
      var out = '';
      for (var i = 0; i < this._nodes.length; i++){
        var n = this._nodes[i];
        if (typeof n === 'string') out += n;
        else out += serializeEl(n);
      }
      return out;
    },
    set: function(v){ setInnerHTML(this, String(v)); }
  });
})();

function parseStyleInto(obj, str){
  var parts = str.split(';');
  for (var i = 0; i < parts.length; i++){
    var p = parts[i];
    var idx = p.indexOf(':');
    if (idx === -1) continue;
    var k = p.slice(0, idx).trim();
    var v = p.slice(idx + 1).trim();
    if (k) obj[k] = v;
  }
}
function serializeEl(el){
  var tag = el.tagName.toLowerCase();
  var s = '<' + tag;
  for (var k in el._attrs) if (Object.prototype.hasOwnProperty.call(el._attrs, k)) s += ' ' + k + '="' + encodeAttr(el._attrs[k]) + '"';
  s += '>';
  if (el._nodes.length){
    for (var i = 0; i < el._nodes.length; i++){
      var n = el._nodes[i];
      s += (typeof n === 'string') ? n : serializeEl(n);
    }
  }
  s += '</' + tag + '>';
  return s;
}

function setInnerHTML(el, html){
  var frag = parseHTML(html);
  el._nodes = [];
  for (var i = 0; i < frag._nodes.length; i++){
    var n = frag._nodes[i];
    if (typeof n === 'string') el._nodes.push(n);
    else { n.parentNode = el; el._nodes.push(n); }
  }
}

function parseHTML(html){
  var root = new Element('#fragment');
  var stack = [root];
  var i = 0, n = html.length;
  function addText(t){
    if (!t) return;
    stack[stack.length - 1]._nodes.push(decodeEntities(t));
  }
  while (i < n){
    var lt = html.indexOf('<', i);
    if (lt === -1){ addText(html.slice(i)); break; }
    if (lt > i) addText(html.slice(i, lt));
    if (html.slice(lt, lt + 4) === '<!--'){ var ce = html.indexOf('-->', lt); i = (ce === -1) ? n : ce + 3; continue; }
    var gt = html.indexOf('>', lt);
    if (gt === -1){ addText(html.slice(lt)); break; }
    var tag = html.slice(lt + 1, gt);
    i = gt + 1;
    if (tag[0] === '/'){
      var name = tag.slice(1).trim().toLowerCase();
      for (var s = stack.length - 1; s >= 1; s--){
        if (stack[s].tagName.toLowerCase() === name){ stack.length = s; break; }
      }
      continue;
    }
    var selfClose = /\/\s*$/.test(tag);
    if (selfClose) tag = tag.replace(/\/\s*$/, '');
    var m = /^\s*([a-zA-Z0-9-]+)/.exec(tag);
    if (!m) continue;
    var tagName = m[1].toLowerCase();
    var el = new Element(tagName);
    var rest = tag.slice(m[0].length);
    var attrRe = /([a-zA-Z_:][-a-zA-Z0-9_:.]*)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?/g;
    var am;
    while ((am = attrRe.exec(rest))){
      var an = am[1].toLowerCase();
      var av = (am[2] !== undefined) ? am[2] : ((am[3] !== undefined) ? am[3] : ((am[4] !== undefined) ? am[4] : ''));
      el.setAttribute(an, decodeEntities(av));
    }
    stack[stack.length - 1]._nodes.push(el);
    el.parentNode = stack[stack.length - 1];
    if (!VOID_TAGS[tagName] && !selfClose) stack.push(el);
  }
  return root;
}

Element.prototype.setAttribute = function(name, value){
  name = String(name).toLowerCase();
  this._attrs[name] = String(value);
  if (name === 'style') parseStyleInto(this._style, String(value));
};
Element.prototype.getAttribute = function(name){
  name = String(name).toLowerCase();
  return Object.prototype.hasOwnProperty.call(this._attrs, name) ? this._attrs[name] : null;
};
Element.prototype.removeAttribute = function(name){
  delete this._attrs[String(name).toLowerCase()];
};
Element.prototype.appendChild = function(child){
  if (typeof child === 'string'){ this._nodes.push(child); return child; }
  child.parentNode = this;
  this._nodes.push(child);
  return child;
};
Element.prototype.removeChild = function(child){
  var idx = this._nodes.indexOf(child);
  if (idx !== -1) this._nodes.splice(idx, 1);
  child.parentNode = null;
  return child;
};
Element.prototype.addEventListener = function(type, fn){
  if (!this._listeners[type]) this._listeners[type] = [];
  this._listeners[type].push(fn);
};
Element.prototype.getBoundingClientRect = function(){
  return { left: 0, top: 0, width: 300, height: 300, right: 300, bottom: 300 };
};
Element.prototype.focus = function(){};
Element.prototype.click = function(){
  var evt = { target: this, currentTarget: null, stopPropagation: function(){ evt._stopped = true; }, preventDefault: function(){} };
  var el = this;
  while (el){
    evt.currentTarget = el;
    if (typeof el.onclick === 'function') el.onclick.call(el, evt);
    var ls = el._listeners && el._listeners['click'];
    if (ls){
      for (var i = 0; i < ls.length; i++) ls[i].call(el, evt);
    }
    if (evt._stopped) break;
    el = el.parentNode;
  }
};
Element.prototype.matches = function(sel){ return matchSelector(this, sel); };
Element.prototype.querySelectorAll = function(sel){
  var out = [];
  collect(this, sel, out);
  return out;
};
Element.prototype.querySelector = function(sel){
  var out = this.querySelectorAll(sel);
  return out.length ? out[0] : null;
};

function collect(root, sel, out){
  for (var i = 0; i < root._nodes.length; i++){
    var n = root._nodes[i];
    if (typeof n === 'string') continue;
    if (matchSelector(n, sel)) out.push(n);
    collect(n, sel, out);
  }
}

function matchSelector(el, sel){
  var parts = sel.trim().split(/\s+/);
  if (!matchSimple(el, parts[parts.length - 1])) return false;
  var cur = el.parentNode;
  var idx = parts.length - 2;
  while (idx >= 0 && cur){
    if (cur.tagName && matchSimple(cur, parts[idx])) idx--;
    cur = cur.parentNode;
  }
  return idx < 0;
}

function matchSimple(el, sel){
  sel = sel.trim();
  var m = /^([a-zA-Z0-9-]+|#[a-zA-Z0-9_-]+)?((?:\.[a-zA-Z0-9_-]+)*)((?:\[[a-zA-Z0-9_-]+(?:="[^"]*")?\])*)$/.exec(sel);
  if (!m) return false;
  var tag = m[1], clsPart = m[2], attrPart = m[3];
  if (tag){
    if (tag.charAt(0) === '#'){
      if (el._attrs['id'] !== tag.slice(1)) return false;
    } else if (el.tagName.toLowerCase() !== tag.toLowerCase()) return false;
  }
  if (clsPart){
    var cls = clsPart.split('.');
    for (var i = 0; i < cls.length; i++){
      if (cls[i] && !el.classList.contains(cls[i])) return false;
    }
  }
  if (attrPart){
    var re = /\[([a-zA-Z0-9_-]+)(?:="([^"]*)")?\]/g, am;
    while ((am = re.exec(attrPart))){
      var name = am[1].toLowerCase();
      if (!Object.prototype.hasOwnProperty.call(el._attrs, name)) return false;
      if (am[2] !== undefined && el._attrs[name] !== am[2]) return false;
    }
  }
  return true;
}

var document = {
  readyState: 'complete',
  body: new Element('body'),
  createElement: function(tag){ return new Element(tag); },
  getElementById: function(id){
    return findById(document.body, id);
  },
  querySelector: function(sel){ return document.body.querySelector(sel); },
  querySelectorAll: function(sel){ return document.body.querySelectorAll(sel); },
  addEventListener: function(){}
};
function findById(root, id){
  for (var i = 0; i < root._nodes.length; i++){
    var n = root._nodes[i];
    if (typeof n === 'string') continue;
    if (n._attrs['id'] === id) return n;
    var found = findById(n, id);
    if (found) return found;
  }
  return null;
}

var window = globalThis;
window.innerHeight = 800;
window.scrollTo = function(){};
window.matchMedia = function(){ return { matches: false }; };
window.CWQ_IMG = {};

function __loadBody(html){
  document.body = parseHTML(html);
}

"""Animated original pixel-art traffic scene with opt-in chiptune audio.

The animation is illustrative; it does not represent per-vehicle traffic state.
All music and sound effects are synthesized in-browser from original note patterns.
"""
import streamlit.components.v1 as components


SCENE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
@import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Inter:wght@400;600;700&display=swap');
* { box-sizing: border-box; }
html,body { margin:0; width:100%; overflow:hidden; background:transparent; }
.frame { position:relative; height:300px; width:100%; overflow:hidden; background:linear-gradient(180deg,#926be1 0%,#d48ab9 54%,#efa0ab 100%); border:4px solid #dda4e5; box-shadow:inset 0 0 0 4px rgba(255,255,255,.14); }
.sun { position:absolute;right:11%;top:22px;width:72px;height:72px;background:#ffe885;box-shadow:0 0 0 6px rgba(255,234,154,.06);border-radius:50%;animation:sunpulse 4s ease-in-out infinite; }
@keyframes sunpulse {50%{transform:translateY(3px);filter:brightness(1.09)}}
.star { position:absolute;width:7px;height:7px;background:#fff3ac;animation:twinkle 2s steps(2,end) infinite; }
.star:nth-child(1){left:28%;top:20px;animation-delay:-.2s}.star:nth-child(2){left:40%;top:48px;animation-delay:-1.3s}.star:nth-child(3){left:59%;top:17px;animation-delay:-.9s}.star:nth-child(4){left:72%;top:28px;animation-delay:-1.1s}.star:nth-child(5){left:86%;top:13px;animation-delay:-.4s}
@keyframes twinkle {50%{opacity:.28}}
.city { position:absolute;right:4%;bottom:77px;width:190px;height:63px;opacity:.83;clip-path:polygon(0 100%,0 63%,12% 63%,12% 48%,23% 48%,23% 25%,33% 25%,33% 68%,44% 68%,44% 40%,58% 40%,58% 12%,72% 12%,72% 59%,84% 59%,84% 73%,100% 73%,100% 100%);background:#8963b9; }
.land {position:absolute;bottom:77px;height:9px;width:100%;background:#74d9a3;}
.road {position:absolute;bottom:0;left:0;right:0;height:77px;background:repeating-linear-gradient(90deg,#415866 0 35px,#3a5360 35px 70px);border-top:7px solid #76dba4;}
.road:after {content:"";position:absolute;top:33px;left:-100%;width:300%;height:7px;background:repeating-linear-gradient(90deg,#ffe781 0 35px,transparent 35px 66px);animation:laneScroll 2s linear infinite;}
@keyframes laneScroll {to{transform:translateX(-66px)}}
.car {position:absolute;z-index:3;bottom:12px;width:74px;height:34px;image-rendering:pixelated;filter:drop-shadow(4px 4px 0 rgba(12,19,30,.32));}
.car .roof {position:absolute;left:18px;top:2px;width:41px;height:10px;background:#fff2fb;}
.car .window {position:absolute;left:26px;top:5px;width:22px;height:6px;background:#85c9df;}
.car .body {position:absolute;left:4px;top:11px;width:65px;height:16px;}
.car .front {position:absolute;right:0;top:16px;width:7px;height:7px;background:#fff5b6;}
.car .wheel {position:absolute;bottom:0;width:13px;height:11px;background:#1b2430;}
.car .wheel.one{left:10px}.car .wheel.two{right:10px}
.car.pink .body{background:#ff608f}.car.mint .body{background:#69efd0}.car.gold .body{background:#ffd86c}
.car.pink{animation:drivePink 9s linear infinite;bottom:12px}.car.mint{animation:driveMint 7s linear infinite;bottom:12px;animation-delay:-2s}.car.gold{animation:driveGold 12s linear infinite;bottom:12px;animation-delay:-8s}
@keyframes drivePink {from{left:-100px}to{left:calc(100% + 100px)}}
@keyframes driveMint {from{left:-140px}to{left:calc(100% + 100px)}}
@keyframes driveGold {from{left:-140px}to{left:calc(100% + 100px)}}
.content {position:relative;z-index:4;padding-top:24px;margin-left:18px;width:72%;pointer-events:none;}
.label {display:inline-block;background:#503475;border:3px solid #6e519a;color:#ffe581;font:8px 'Press Start 2P',monospace;padding:8px 9px;line-height:1.6;}
h1 {font:clamp(14px,2vw,24px)/1.55 'Press Start 2P',monospace;color:#ffeb7f;text-shadow:3px 3px 0 #6b4c95;margin:12px 0 8px;white-space:normal;}
p {font:700 13px/1.55 'Inter',sans-serif;color:#332649;margin:0;max-width:660px;}
.controls {position:absolute;z-index:10;bottom:90px;left:18px;right:auto;display:flex;gap:9px;}
.controls button {background:#402c68;color:#fff3d7;border:3px solid #ffe58b;padding:8px 10px;cursor:pointer;font:8px 'Press Start 2P',monospace;line-height:1.7;min-width:92px;box-shadow:3px 3px 0 #6a4b9a;}
.controls button:hover,.controls button:focus-visible {background:#6d4a98;outline:2px solid white;outline-offset:1px;}
.controls button[aria-pressed="true"]{background:#246b70;border-color:#83f8d0;}
@media (max-width:820px){.frame{height:335px}.content{width:92%;margin-left:12px;padding-top:24px}h1{font-size:13px}.label{font-size:7px}p{font-size:11px;max-width:90%}.controls{left:12px;right:auto;bottom:88px}.controls button{font-size:7px;padding:7px 7px;min-width:80px}.sun{right:4%;top:13px;width:48px;height:48px}}
@media (prefers-reduced-motion:reduce){.car,.star,.sun,.road:after{animation:none!important}.car.pink{left:70%}.car.mint{left:82%}.car.gold{left:50%}}
</style></head><body>
<div class="frame" role="region" aria-label="Animated pixel-art traffic road with moving cars and sound controls">
  <div class="star"></div><div class="star"></div><div class="star"></div><div class="star"></div><div class="star"></div>
  <div class="sun"></div><div class="city"></div>
  <div class="content"><div class="label">STOCHASTIC MODEL OF TRAFFIC</div><h1>PIXEL TRAFFIC SIMULATOR</h1><p>Compare local streets and highway routes. Experiment with random delays, view results, and explore the statistics behind each trip.</p></div>
  <div class="land"></div><div class="road"></div>
  <div class="car gold" aria-hidden="true"><div class="roof"></div><div class="window"></div><div class="body"></div><div class="front"></div><div class="wheel one"></div><div class="wheel two"></div></div>
  <div class="car pink" aria-hidden="true"><div class="roof"></div><div class="window"></div><div class="body"></div><div class="front"></div><div class="wheel one"></div><div class="wheel two"></div></div>
  <div class="car mint" aria-hidden="true"><div class="roof"></div><div class="window"></div><div class="body"></div><div class="front"></div><div class="wheel one"></div><div class="wheel two"></div></div>
  <div class="controls"><button id="music" type="button" aria-pressed="false" title="Play or pause original chiptune">MUSIC OFF</button><button id="sfx" type="button" aria-pressed="true" title="Enable or disable button-click sounds">SFX ON</button></div>
</div>
<script>
(() => {
  'use strict';
  const musicButton = document.getElementById('music');
  const sfxButton = document.getElementById('sfx');
  let host = window;
  try { if (window.parent && window.parent.document) host = window.parent; } catch (_) { host = window; }
  // Store the synthesizer on the parent when iframe access is allowed. It can then
  // survive Streamlit reruns without starting overlapping loops.
  const key = '__trafficlabSynthV2';
  let synth;
  try { synth = host[key]; } catch (_) { synth = null; }
  if (!synth) {
    const AudioContext = host.AudioContext || host.webkitAudioContext || window.AudioContext || window.webkitAudioContext;
    let ctx = null, timer = null, step = 0;
    // Original eight-bar loop; no external or copyrighted audio assets.
    const melody = [
      440,523.25,659.25,523.25,392,523.25,587.33,523.25,
      349.23,440,523.25,440,329.63,392,493.88,392,
      440,523.25,659.25,783.99,698.46,659.25,523.25,440,
      392,493.88,587.33,493.88,349.23,440,523.25,392
    ];
    function audio() {
      if (!AudioContext) return null;
      if (!ctx) ctx = new AudioContext();
      if (ctx.state === 'suspended') ctx.resume().catch(() => {});
      return ctx;
    }
    function beep(frequency, duration, volume, type='square', delay=0) {
      const a=audio(); if (!a) return;
      const t=a.currentTime+delay;
      const osc=a.createOscillator(), gain=a.createGain();
      osc.type=type; osc.frequency.setValueAtTime(frequency,t);
      gain.gain.setValueAtTime(.0001,t);
      gain.gain.exponentialRampToValueAtTime(volume,t+.012);
      gain.gain.exponentialRampToValueAtTime(.0001,t+duration);
      osc.connect(gain).connect(a.destination); osc.start(t); osc.stop(t+duration+.02);
    }
    synth = {
      music:false, sfx:true,
      click() { if (this.sfx) { beep(660,.055,.023,'square'); beep(880,.07,.014,'triangle',.05); } },
      setMusic(on) {
        this.music=on;
        if (on && !timer) {
          audio();
          // ~132 BPM, one eighth note every 227 milliseconds.
          timer = setInterval(() => {
            if (!this.music) return;
            const note=melody[step % melody.length];
            beep(note,.17,.014,'triangle');
            if (step%4===0) beep(note/2,.32,.011,'square');
            step++;
          },227);
        } else if (!on && timer) { clearInterval(timer); timer=null; }
      }
    };
    try { host[key]=synth; } catch (_) {}
  }
  const refresh=() => {
    musicButton.textContent=synth.music?'MUSIC ON':'MUSIC OFF';
    sfxButton.textContent=synth.sfx?'SFX ON':'SFX OFF';
    musicButton.setAttribute('aria-pressed',String(synth.music));
    sfxButton.setAttribute('aria-pressed',String(synth.sfx));
  };
  musicButton.addEventListener('click', () => { synth.setMusic(!synth.music); synth.click(); refresh(); });
  sfxButton.addEventListener('click', () => { synth.sfx=!synth.sfx; if(synth.sfx) synth.click(); refresh(); });
  // Click feedback for regular Streamlit widgets when the iframe is same-origin.
  // Browsers that isolate iframe access still allow sounds on the two scene buttons.
  try {
    const doc=host.document;
    if (host.__trafficlabClickListener) doc.removeEventListener('pointerdown',host.__trafficlabClickListener,true);
    const listener = e => {
      const target=e.target.closest('button,[role="tab"],[role="slider"],input[type="number"],summary,[data-testid="stFileUploader"]');
      if (target) synth.click();
    };
    doc.addEventListener('pointerdown',listener,true);
    host.__trafficlabClickListener=listener;
  } catch (_) {}
  refresh();
})();
</script></body></html>'''


def show():
    """Render animated road and in-browser original chiptune toggle."""
    components.html(SCENE, height=350, scrolling=False)

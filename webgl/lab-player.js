import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {PlayerClock} from './player-clock.js';
import {circuitScene,waveScene,disposeScene} from './lab-scenes.js';

const byId=id=>document.getElementById(id);
const host=byId('canvas-host'),status=byId('status');
function init(){
  const renderer=new THREE.WebGLRenderer({antialias:true});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
  host.appendChild(renderer.domElement);
  const scene=new THREE.Scene();scene.background=new THREE.Color('#0a1322');
  const camera=new THREE.PerspectiveCamera(42,1,.05,60);
  const controls=new OrbitControls(camera,renderer.domElement);
  controls.enablePan=false;controls.minDistance=4;controls.maxDistance=24;
  const clock=new PlayerClock();
  let active,last=null,raf=0,stopped=false;
  function resetCamera(){
    camera.position.copy(active.camera);controls.target.set(0,0,0);controls.update();
  }
  function draw(){
    if(!active)return;
    active.update(clock.phase,{closed:byId('closed').checked});
    byId('phase').value=String(clock.phase);
    byId('phase-value').textContent=Math.round(100*clock.phase)+'%';
    byId('play').disabled=clock.playing;byId('pause').disabled=!clock.playing;
    if(host.clientWidth&&host.clientHeight)renderer.render(scene,camera);
  }
  function select(){
    if(active){scene.remove(active.group);disposeScene(active.group);}
    const name=byId('scene').value;
    active=name==='wave'?waveScene():circuitScene();
    scene.add(active.group);clock.reset();resetCamera();
    byId('model-kind').textContent=active.kind;
    byId('explanation').innerHTML=active.explanation; // fixed local strings only
    byId('circuit-controls').hidden=name!=='circuit';
    draw();
  }
  function resize(){
    const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return;
    camera.aspect=w/h;camera.updateProjectionMatrix();renderer.setSize(w,h,false);draw();
  }
  const observer=new ResizeObserver(resize);observer.observe(host);
  controls.addEventListener('change',draw);
  byId('scene').addEventListener('change',select);
  byId('camera-reset').addEventListener('click',()=>{resetCamera();draw();});
  byId('play').addEventListener('click',()=>{clock.play();draw();});
  byId('pause').addEventListener('click',()=>{clock.pause();draw();});
  byId('reset').addEventListener('click',()=>{clock.reset();draw();});
  byId('phase').addEventListener('input',()=>{clock.pause();clock.seek(Number(byId('phase').value));draw();});
  byId('speed').addEventListener('change',()=>clock.setSpeed(Number(byId('speed').value)));
  byId('closed').addEventListener('change',draw);
  function frame(now){
    if(stopped)return;
    const dt=last===null?0:(now-last)/1000;last=now;
    // Hidden iframe: do not advance display time or render.
    if(clock.playing&&host.clientWidth&&host.clientHeight){clock.tick(dt);draw();}
    raf=requestAnimationFrame(frame);
  }
  select();resize();status.hidden=true;host.dataset.ready='true';
  raf=requestAnimationFrame(frame);
  window.addEventListener('pagehide',()=>{
    stopped=true;cancelAnimationFrame(raf);observer.disconnect();controls.dispose();
    if(active)disposeScene(active.group);renderer.dispose();
  },{once:true});
}
try{init();}catch(error){status.textContent='Animated player unavailable: '+error.message+' — use the existing Plotly laboratory.';}

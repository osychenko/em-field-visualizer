import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {ATMOSPHERE_LAYERS, buildAtmosphericIllustration, buildMagneticIllustration, buildAxis, cameraPosition} from './environment.js';

const host = document.querySelector('#canvas-host');
const status = document.querySelector('#status');
const byId = id => document.getElementById(id);
async function init() {
  const renderer = new THREE.WebGLRenderer({antialias:true});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  host.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#0a1322');
  const camera = new THREE.PerspectiveCamera(42,1,.05,30);
  camera.position.set(2.2,1.15,2.1);
  const controls = new OrbitControls(camera,renderer.domElement);
  controls.enablePan = false; controls.minDistance=1.35; controls.maxDistance=10;
  controls.saveState();
  const response = await fetch('/globe-vendor/world-atlas/countries-110m.json');
  if (!response.ok) throw new Error('Geographical data unavailable');
  const topology = await response.json();
  const land = globalThis.topojson.feature(topology,topology.objects.land);
  const borders = globalThis.topojson.mesh(topology,topology.objects.countries,(a,b)=>a!==b);
  const canvas = document.createElement('canvas');
  canvas.width=2048; canvas.height=1024;
  const ctx=canvas.getContext('2d');
  const projection=globalThis.d3.geoEquirectangular().scale(canvas.width/(2*Math.PI))
     .translate([canvas.width/2,canvas.height/2]);
  const path=globalThis.d3.geoPath(projection,ctx);
  const texture=new THREE.CanvasTexture(canvas);
  texture.colorSpace=THREE.SRGBColorSpace;
  function paint() {
    ctx.fillStyle='#17456d';ctx.fillRect(0,0,canvas.width,canvas.height);
    if(byId('land').checked) {ctx.beginPath();path(land);ctx.fillStyle='#588979';ctx.fill();ctx.strokeStyle='#a1c2a8';ctx.lineWidth=1;ctx.stroke();}
    if(byId('borders').checked) {ctx.beginPath();path(borders);ctx.strokeStyle='#d4dfca';ctx.lineWidth=1;ctx.stroke();}
    if(byId('grid').checked) {ctx.beginPath();path(globalThis.d3.geoGraticule10());ctx.strokeStyle='rgba(195,222,238,.18)';ctx.lineWidth=.8;ctx.stroke();}
    texture.needsUpdate=true;
    render();
  }
  const earth=new THREE.Mesh(new THREE.SphereGeometry(1,96,64),new THREE.MeshStandardMaterial({map:texture,roughness:1}));
  scene.add(earth);
  scene.add(new THREE.HemisphereLight('#d4eaff','#4e6380',2.2));
  const light=new THREE.DirectionalLight('#fff3dc',1.8);light.position.set(4,3,5);scene.add(light);
  const atmosphere=new THREE.Mesh(new THREE.SphereGeometry(1.025,64,48),
      new THREE.MeshBasicMaterial({color:'#62b5f2',transparent:true,opacity:.09,depthWrite:false,side:THREE.BackSide}));
  scene.add(atmosphere);
  const shells=buildAtmosphericIllustration();
  const magnetic=buildMagneticIllustration();
  const axis=buildAxis();
  scene.add(shells,magnetic,axis);
  function syncLayers(){
    for(const layer of ATMOSPHERE_LAYERS)
      shells.getObjectByName(layer.id).visible=byId(layer.id).checked;
    magnetic.visible=byId('magnetic').checked;
    axis.visible=byId('axis').checked;
    render();
  }
  for(const id of [...ATMOSPHERE_LAYERS.map(l=>l.id),'magnetic','axis'])
    byId(id).addEventListener('change',syncLayers);
  for(const button of document.querySelectorAll('[data-camera]'))
    button.addEventListener('click',()=>{
      camera.position.copy(cameraPosition(button.dataset.camera));
      controls.target.set(0,0,0);controls.update();render();
    });
  syncLayers();
  function render(){if(host.clientWidth>0 && host.clientHeight>0)renderer.render(scene,camera);}
  function resize(){const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return;camera.aspect=w/h;camera.updateProjectionMatrix();renderer.setSize(w,h,false);render();}
  const observer=new ResizeObserver(resize);observer.observe(host);
  controls.addEventListener('change',render);
  for(const id of ['land','borders','grid'])byId(id).addEventListener('change',paint);
  byId('atmosphere').addEventListener('change',()=>{atmosphere.visible=byId('atmosphere').checked;render();});
  byId('reset').addEventListener('click',()=>{controls.reset();render();});
  paint();resize();status.hidden=true;
  host.dataset.ready='true';
  window.addEventListener('pagehide',()=>{observer.disconnect();controls.dispose();renderer.dispose();},{once:true});
}
init().catch(error=>{status.textContent='Globe unavailable: '+error.message+' — use the Plotly Earth experiment as a fallback.';});

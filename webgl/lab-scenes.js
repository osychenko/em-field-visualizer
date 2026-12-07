// Independent classroom drawings. All lengths and phases are display units.
import * as THREE from 'three';
const BLUE=0x38bdf8, GOLD=0xfbbf24, RED=0xf87171, WIRE=0xa9bacc;
const point=(x,y,z=0)=>new THREE.Vector3(x,y,z);

function line(group,points,color=WIRE){
  const item=new THREE.Line(new THREE.BufferGeometry().setFromPoints(points),
    new THREE.LineBasicMaterial({color}));
  group.add(item);return item;
}
function dot(group,color,r=.075){
  const item=new THREE.Mesh(new THREE.SphereGeometry(r,16,12),
    new THREE.MeshBasicMaterial({color}));
  group.add(item);return item;
}
function arrow(group,position,direction,color,length=.45){
  const item=new THREE.ArrowHelper(direction,position,length,color,.13,.09);
  group.add(item);return item;
}
function label(group,text,position,color='#dce8f6'){
  const canvas=document.createElement('canvas');canvas.width=512;canvas.height=96;
  const ctx=canvas.getContext('2d');ctx.font='bold 34px system-ui';
  ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle=color;
  ctx.fillText(text,256,48);
  const texture=new THREE.CanvasTexture(canvas);texture.colorSpace=THREE.SRGBColorSpace;
  const item=new THREE.Sprite(new THREE.SpriteMaterial({map:texture,depthTest:false}));
  item.position.copy(position);item.scale.set(2.4,.45,1);group.add(item);
  return item;
}

export function circuitScene(){
  const group=new THREE.Group();
  line(group,[point(-.19,-1.05),point(-2,-1.05),point(-2,1.05),point(-.25,1.05)]);
  line(group,[point(.25,1.05),point(2,1.05),point(2,.4)]);
  line(group,[point(2,-.4),point(2,-1.05),point(.19,-1.05)]);
  line(group,[point(2,.4),point(1.86,.31),point(2.14,.2),point(1.86,.1),
    point(2.14,0),point(1.86,-.1),point(2.14,-.2),point(1.86,-.31),point(2,-.4)]);
  line(group,[point(-.19,-1.18),point(-.19,-.92)]);
  line(group,[point(.19,-1.32),point(.19,-.78)]);
  label(group,'−      +',point(0,-1.58));
  label(group,'DC source',point(0,-1.89));
  label(group,'Resistor',point(2.68,0));
  label(group,'Switch',point(0,1.6));
  const contactA=dot(group,GOLD,.06);contactA.position.set(-.25,1.05,0);
  const contactB=dot(group,GOLD,.06);contactB.position.set(.25,1.05,0);
  const blade=line(group,[point(-.25,1.05),point(.25,1.05)],GOLD);
  // Markers on the straight upper conductor only, not a model of electrons crossing the source.
  const markers=Array.from({length:6},()=>dot(group,BLUE));
  const drift=arrow(group,point(-1.6,1.35),point(1,0),BLUE,.7);
  const current=arrow(group,point(1.6,.72),point(-1,0),GOLD,.7);
  const driftLabel=label(group,'Electron drift',point(-1.3,1.72),'#38bdf8');
  const currentLabel=label(group,'Conventional current',point(1.25,.44),'#fbbf24');
  function update(phase,{closed}){
    blade.geometry.attributes.position.setXYZ(1,.25,closed?1.05:1.43,0);
    blade.geometry.attributes.position.needsUpdate=true;
    blade.geometry.computeBoundingSphere();
    markers.forEach((marker,i)=>{
      const x=closed?-1.8+((i*.6+phase*3.6)%3.6):[-1.65,-1.05,-.55,.55,1.05,1.65][i];
      marker.position.set(x,1.05,.05);
    });
    for(const obj of [drift,current,driftLabel,currentLabel])obj.visible=closed;
  }
  return {group,update,camera:point(0,0,9),kind:'Schematic',
    explanation:'<span class="legend-blue">Blue: electron markers and drift.</span> <span class="legend-gold">Gold: conventional current and switch.</span> An open switch interrupts steady current; markers remain present. Display motion is illustrative, not a measured current or timescale.'};
}

export function waveScene(){
  const group=new THREE.Group();
  arrow(group,point(-3.2,0),point(1,0),WIRE,6.6);
  label(group,'Propagation →',point(2.1,-.8));
  label(group,'Electric field',point(-2.2,1.5),'#f87171');
  label(group,'Magnetic field',point(2.1,1.5),'#38bdf8');
  const samples=121;
  const positions=()=>Array.from({length:samples},(_,i)=>point(-3+6*i/(samples-1),0));
  const electric=line(group,positions(),RED);
  const magnetic=line(group,positions(),BLUE);
  function update(phase){
    // Fixed normalized transverse-wave illustration, matching the existing classroom scene.
    for(let i=0;i<samples;i++){
      const x=-3+6*i/(samples-1);
      const h=Math.sin(4*Math.PI*i/(samples-1)-2*Math.PI*phase);
      electric.geometry.attributes.position.setXYZ(i,x,h,0);
      magnetic.geometry.attributes.position.setXYZ(i,x,0,h);
    }
    for(const obj of [electric,magnetic]){
      obj.geometry.attributes.position.needsUpdate=true;obj.geometry.computeBoundingSphere();
    }
  }
  return {group,update,camera:point(7,4,8),kind:'Normalized analytical illustration',
    explanation:'<span class="legend-red">Red: electric field.</span> <span class="legend-blue">Blue: magnetic field.</span> A transverse plane-wave diagram, with independently normalized amplitudes and a fixed propagation axis. The curves are field values, not trajectories.'};
}

export function disposeScene(group){
  const geometries=new Set(),materials=new Set(),textures=new Set();
  group.traverse(object=>{
    if(object.geometry)geometries.add(object.geometry);
    for(const material of (Array.isArray(object.material)?object.material:[object.material])){
      if(!material)continue;materials.add(material);if(material.map)textures.add(material.map);
    }
  });
  for(const item of textures)item.dispose();
  for(const item of materials)item.dispose();
  for(const item of geometries)item.dispose();
}

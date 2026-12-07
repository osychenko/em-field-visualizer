// Fixed educational geometry, not a geomagnetic or atmospheric data model.
import * as THREE from 'three';

export const ATMOSPHERE_LAYERS = Object.freeze([
  {id:'lower-air', label:'Lower atmosphere', radius:1.04, color:'#60a5fa'},
  {id:'middle-air', label:'Middle atmosphere', radius:1.10, color:'#a78bfa'},
  {id:'upper-air', label:'Upper atmosphere', radius:1.19, color:'#fbbf24'}
]);

export function buildAtmosphericIllustration() {
  const group = new THREE.Group();
  for (const layer of ATMOSPHERE_LAYERS) {
    // Wire-like latitude rings avoid covering the geography with opaque shells.
    const shell = new THREE.Group();
    shell.name = layer.id;
    const material = new THREE.LineBasicMaterial({color:layer.color,transparent:true,opacity:.48});
    for (const latitude of [-60,-30,0,30,60]) {
      const a = THREE.MathUtils.degToRad(latitude);
      const points = Array.from({length:121},(_,i)=>{
        const t=i*2*Math.PI/120;
        return new THREE.Vector3(layer.radius*Math.cos(a)*Math.cos(t),
          layer.radius*Math.sin(a),layer.radius*Math.cos(a)*Math.sin(t));
      });
      shell.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(points),material));
    }
    group.add(shell);
  }
  return group;
}

export function buildMagneticIllustration() {
  const group = new THREE.Group();
  const material = new THREE.LineBasicMaterial({color:'#e4b66d',transparent:true,opacity:.65});
  // Fixed curved strokes convey the appearance of an aligned magnetic dipole.
  // They are illustrative paths, not evaluated field lines or a field solver.
  for (const spread of [1.35,2.0,2.65]) {
    for (let j=0;j<8;j++) {
      const phi=j*Math.PI/4;
      const points = Array.from({length:101},(_,i)=>{
        const t=i/100;
        const radial=.26*Math.cos(Math.PI*t)**2 + spread*Math.sin(Math.PI*t)**2;
        const y=.97*Math.cos(Math.PI*t);
        return new THREE.Vector3(radial*Math.cos(phi),y,radial*Math.sin(phi));
      });
      group.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(points),material));
    }
  }
  return group;
}

export function buildAxis() {
  const points=[new THREE.Vector3(0,-1.38,0),new THREE.Vector3(0,1.38,0)];
  const line=new THREE.Line(new THREE.BufferGeometry().setFromPoints(points),
    new THREE.LineDashedMaterial({color:'#cbd5e1',dashSize:.07,gapSize:.04}));
  line.computeLineDistances();
  return line;
}

export function cameraPosition(preset) {
  // View presets only; no geographic input or environmental parameters.
  switch(preset) {
    case 'north': return new THREE.Vector3(0,3.8,.001);
    case 'south': return new THREE.Vector3(0,-3.8,.001);
    case 'equator': return new THREE.Vector3(0,0,4.2);
    case 'overview': return new THREE.Vector3(3.2,1.8,4.2);
    default: throw new Error('Unknown camera preset');
  }
}

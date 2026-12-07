import test from 'node:test';
import assert from 'node:assert/strict';
import {ATMOSPHERE_LAYERS,buildAtmosphericIllustration,buildMagneticIllustration,buildAxis,cameraPosition} from '../webgl/environment.js';

test('illustrative shell groups have unique IDs and finite geometry',()=>{
  const group=buildAtmosphericIllustration();
  assert.equal(group.children.length,3);
  assert.equal(new Set(ATMOSPHERE_LAYERS.map(x=>x.id)).size,3);
  for(const layer of ATMOSPHERE_LAYERS){
    const shell=group.getObjectByName(layer.id);
    assert.ok(shell);
    assert.equal(shell.children.length,5);
    for(const line of shell.children){
      const p=line.geometry.attributes.position;
      assert.equal(p.count,121);
      for(let i=0;i<p.count;i++)assert.ok(Number.isFinite(p.getX(i)+p.getY(i)+p.getZ(i)));
    }
  }
});
test('fixed magnetic illustration contains finite symmetric strokes',()=>{
  const group=buildMagneticIllustration();
  assert.equal(group.children.length,24);
  for(const line of group.children){
    const p=line.geometry.attributes.position;
    assert.equal(p.count,101);
    for(let i=0;i<p.count;i++){
      assert.ok(Number.isFinite(p.getX(i)+p.getY(i)+p.getZ(i)));
      assert.ok(Math.abs(p.getY(i)+p.getY(p.count-1-i))<1e-6);
    }
  }
});
test('aligned axis has two vertices',()=>{
  assert.equal(buildAxis().geometry.attributes.position.count,2);
});
test('camera presets are finite and point from intended hemispheres',()=>{
  for(const name of ['north','south','equator','overview']){
    const p=cameraPosition(name);
    assert.ok(Number.isFinite(p.length()));
    assert.ok(p.length()>1);
  }
  assert.ok(cameraPosition('north').y>0);
  assert.ok(cameraPosition('south').y<0);
  assert.equal(cameraPosition('equator').y,0);
  assert.throws(()=>cameraPosition('unknown'));
});

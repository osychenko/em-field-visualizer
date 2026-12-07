import test from 'node:test';
import assert from 'node:assert/strict';
import {PlayerClock} from '../webgl/player-clock.js';

test('initial phase is stationary',()=>{
  const c=new PlayerClock();assert.equal(c.tick(.1),0);assert.equal(c.playing,false);
});
test('play and pause advance only display phase',()=>{
  const c=new PlayerClock();c.play();assert.ok(c.tick(.1)>0);
  c.pause();const p=c.phase;assert.equal(c.tick(.1),p);
});
test('speed selection scales display advance',()=>{
  const a=new PlayerClock(),b=new PlayerClock();
  a.play();b.play();b.setSpeed(2);a.tick(.1);b.tick(.1);
  assert.ok(Math.abs(b.phase-2*a.phase)<1e-12);
  assert.throws(()=>b.setSpeed(3));
});
test('seek clamps and reset pauses',()=>{
  const c=new PlayerClock();c.seek(2);assert.equal(c.phase,1);
  c.seek(-1);assert.equal(c.phase,0);
  c.seek(.5);c.play();c.reset();assert.equal(c.phase,0);assert.equal(c.playing,false);
  assert.throws(()=>c.seek(NaN));
});
test('display cycle wraps and long intervals are bounded',()=>{
  const c=new PlayerClock();c.seek(.99);c.play();c.tick(100);
  assert.ok(c.phase>=0&&c.phase<.02);
  assert.throws(()=>c.tick(-1));
});

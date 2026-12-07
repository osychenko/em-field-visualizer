// Display-time controller; no physical units or simulation time.
export class PlayerClock {
  constructor(){this.phase=0;this.speed=1;this.playing=false;}
  play(){this.playing=true;}
  pause(){this.playing=false;}
  reset(){this.pause();this.phase=0;}
  seek(value){if(!Number.isFinite(value))throw new Error('Invalid phase');this.phase=Math.max(0,Math.min(1,value));}
  setSpeed(value){if(![0.5,1,2].includes(value))throw new Error('Invalid playback speed');this.speed=value;}
  tick(seconds){
    if(!Number.isFinite(seconds)||seconds<0)throw new Error('Invalid display interval');
    if(this.playing)this.phase=(this.phase+Math.min(seconds,.1)*this.speed/6)%1;
    return this.phase;
  }
}

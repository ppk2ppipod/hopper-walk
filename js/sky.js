import * as THREE from 'three';

// 호퍼의 하늘: 붓자국도 구름의 소용돌이도 없다. 넓고 고르게 칠한 색이 위에서 아래로 차분히 옅어질 뿐이다.
// 낮은 맑고 서늘한 파랑, 밤은 초록빛이 도는 검정, 해 질 녘은 수평으로 층층이 쌓인 띠(붉음 → 주황 → 노랑 → 연두 → 청록 → 남색).
export function makeSky() {
  const stars = []; for (let i = 0; i < 14; i++) stars.push(new THREE.Vector4(0, 1, 0, 1));
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: {
      uTime: { value: 0 }, uNight: { value: 0 }, uDusk: { value: 0 }, uBand: { value: 0 },
      uSun: { value: new THREE.Vector3(0, 1, 0) }, uMoon: { value: new THREE.Vector3(0.6, 0.55, -0.6).normalize() },
      uHorizon: { value: new THREE.Color() }, uStars: { value: stars },
    },
    vertexShader: `varying vec3 vDir; void main(){ vDir = position; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `
      uniform float uTime, uNight, uDusk, uBand; uniform vec3 uSun, uHorizon;
      varying vec3 vDir;
      float h2(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
      float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
      vec3 ramp(float t, vec3 a, vec3 b, vec3 c, vec3 d, vec3 e, vec3 f){
        t=clamp(t,0.0,0.999)*5.0; float i=floor(t), u=smoothstep(0.15,0.85,fract(t));
        if(i<1.0) return mix(a,b,u); if(i<2.0) return mix(b,c,u); if(i<3.0) return mix(c,d,u); if(i<4.0) return mix(d,e,u); return mix(e,f,u);
      }
      void main(){
        vec3 d=normalize(vDir); float el=max(d.y,0.0);
        // 낮: 위는 깊고 맑은 파랑, 지평선으로 갈수록 옅은 청록빛 흰색
        vec3 day=mix(vec3(0.74,0.84,0.86), vec3(0.24,0.46,0.72), pow(el,0.55));
        // 해 질 녘 (옅게): 누런 초록빛이 남은 서늘한 하늘
        vec3 dusk=mix(vec3(0.86,0.74,0.46), mix(vec3(0.42,0.60,0.56), vec3(0.14,0.25,0.36), smoothstep(0.12,0.6,el)), smoothstep(0.0,0.2,el));
        // 밤: 초록빛이 도는 검정
        vec3 night=mix(vec3(0.045,0.075,0.085), vec3(0.012,0.022,0.032), pow(el,0.5));
        vec3 col=mix(mix(day,dusk,uDusk),night,uNight*(1.0-uBand*0.6));
        // 층층이 쌓인 노을 띠: 해가 진 쪽에서 가장 붉고, 가장자리가 살짝 울퉁불퉁하다
        float side=mix(0.5, 0.5+0.5*dot(normalize(d.xz+vec2(1e-4)), normalize(uSun.xz+vec2(1e-4))), smoothstep(0.05,0.6,length(d.xz)));   // 꼭대기에서는 방향을 따지지 않는다
        float w=vn(vec2(atan(d.x,d.z)*5.0, 3.0))*0.03+vn(vec2(atan(d.x,d.z)*14.0, 9.0))*0.012;
        vec3 band=ramp(min((el+w)/0.62, 1.0), vec3(0.80,0.20,0.10), vec3(0.93,0.45,0.13), vec3(0.95,0.76,0.30), vec3(0.62,0.74,0.48), vec3(0.36,0.58,0.62), vec3(0.20,0.40,0.66));
        vec3 away=mix(vec3(0.30,0.34,0.40), vec3(0.16,0.30,0.52), smoothstep(0.0,0.5,el));
        col=mix(col, mix(away,band,smoothstep(0.05,0.7,side)), uBand);
        col=mix(uHorizon, col, smoothstep(-0.03,0.02,d.y));
        gl_FragColor=vec4(pow(col,vec3(2.2)),1.0);
      }`,
  });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(500, 48, 24), mat);
  mesh.frustumCulled = false; mesh.renderOrder = -1;
  return { mesh, mat };
}
// 하늘에 붓 터치는 얹지 않는다
export function makeSkyStrokes() { return new THREE.Object3D(); }

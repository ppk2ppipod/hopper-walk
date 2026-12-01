import * as THREE from 'three';

// 화면 전체를 고흐 유화처럼.
// 붓결은 "화면"이 아니라 3D 표면(월드 좌표)에 붙어 있다 → 카메라가 움직여도 막처럼 떠 보이지 않는다.
// 시간에 따라 떨리는 효과, 화면 고정 캔버스 무늬는 쓰지 않는다.
export function makePost(opt = {}) {
  const mat = new THREE.ShaderMaterial({
    defines: opt.lite ? { LITE: 1 } : {},
    depthTest: false, depthWrite: false,
    uniforms: {
      tColor: { value: null }, tDepth: { value: null }, uRes: { value: new THREE.Vector2(1, 1) },
      uTime: { value: 0 }, uNear: { value: 0.1 }, uFar: { value: 900 }, uNight: { value: 0 }, uStroke: { value: 7 }, uKuwa: { value: 1.3 },
      uCanvas: { value: 1 }, uPr: { value: 1 }, tOld: { value: null }, uPaint: { value: 1 }, uPaintMode: { value: 0 }, uPaintSeed: { value: 0 }, uScan: { value: 0 },
      uInk: { value: 1 }, uSoft: { value: 1 }, uFade: { value: 1 }, uOil: { value: 0 }, uSat: { value: 0.92 }, uGain: { value: 1 }, uLift: { value: new THREE.Vector3(0.012, 0.016, 0.02) },
      uInvProj: { value: new THREE.Matrix4() }, uCamW: { value: new THREE.Matrix4() }, uCamPos: { value: new THREE.Vector3() },
    },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.0,1.0); }`,
    fragmentShader: `
      uniform sampler2D tColor, tDepth; uniform vec2 uRes; uniform float uTime,uNear,uFar,uNight,uStroke,uKuwa;
      uniform mat4 uInvProj, uCamW; uniform vec3 uCamPos; uniform float uCanvas, uPr, uScan, uOil, uSat, uGain, uFade, uInk, uSoft; uniform vec3 uLift;
      float h2(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
      float vn2(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
      varying vec2 vUv;
      float h3(vec3 p){ p=fract(p*0.3183099+0.1); p*=17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
      float n3(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.0-2.0*f);
        return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),
                   mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
      vec3 aces(vec3 x){ return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14),0.0,1.0); }
      uniform sampler2D tOld; uniform float uPaint;
      // 그림 전환: 이전 그림 위에 새 그림을 굵은 붓으로 한 줄씩 칠해 나간다 (1 = 새 그림이 다 칠해짐)
      uniform float uPaintMode, uPaintSeed;
      // 그림 전환 (모두 붓으로 덧칠하는 방식, 매번 무작위로 하나)
      float paintMask(vec2 uv){
        if(uPaint>=1.0) return 1.0;
        return smoothstep(0.0,1.0,uPaint);   // 호퍼: 그림 전환은 조용한 디졸브 하나로
        float asp=uRes.x/uRes.y, sd=uPaintSeed;
        vec2 p=vec2(uv.x*asp, 1.0-uv.y);
        if(uPaintMode<0.5){
          // 0) 굵은 붓으로 한 줄씩, 좌우 번갈아
          float a=mix(-0.3,0.3,fract(sd*7.3)); vec2 q=vec2(p.x*cos(a)+p.y*sin(a), -p.x*sin(a)+p.y*cos(a));
          float rows=4.0+floor(fract(sd*3.1)*3.0);
          float ry=(q.y+0.35)*rows+sin(q.x*3.3+sd*9.0)*0.16+vn2(vec2(q.x*2.0,q.y*7.0)+sd)*0.3;
          float row=floor(ry);
          float x=clamp((q.x+0.3)/(asp+0.6),0.0,1.0);
          if(mod(row,2.0)>0.5) x=1.0-x;
          float start=(row+1.0)/(rows*1.6+3.0)*0.9+h2(vec2(row,3.7+sd))*0.05;
          float rag=vn2(vec2(q.x*2.2,ry*46.0))*0.16+vn2(vec2(q.x*8.0,ry*17.0))*0.06;
          return step(x+rag,(uPaint*1.75-start)*1.5);
        } else if(uPaintMode<1.5){
          // 1) 소용돌이: 한 점에서 나선으로 감아 나가며 칠한다
          vec2 c=vec2(asp*mix(0.3,0.7,fract(sd*5.7)), mix(0.35,0.65,fract(sd*9.1)));
          vec2 dd=p-c; float r=length(dd), an=atan(dd.y,dd.x)/6.2832+0.5;
          float turns=r*2.6+an; float arm=floor(turns), fa=fract(turns);
          float s=(arm+fa)/ (2.6*1.3+1.0);
          float rag=vn2(vec2(turns*30.0, r*3.0)+sd)*0.07+vn2(vec2(an*40.0,r*20.0))*0.03;
          return step(s+rag, uPaint*1.25);
        } else if(uPaintMode<2.5){
          // 2) 점점이 찍는 터치: 물감 덩이가 여기저기 찍히며 번져 화면을 메운다
          float m=0.0;
          for(int L=0;L<2;L++){
            float sc=L==0?5.0:8.0; vec2 g=p*sc+float(L)*3.7+sd; vec2 gi=floor(g), gf=fract(g);
            for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){
              vec2 o=vec2(float(i),float(j)); vec2 id=gi+o;
              vec2 ctr=o+vec2(h2(id),h2(id+7.7))-gf;
              float st=h2(id+13.1)*0.62;
              float an=atan(ctr.y,ctr.x);
              float rad=(uPaint-st)*2.6*(1.0+0.25*sin(an*5.0+h2(id)*6.0)+0.35*vn2(vec2(an*3.0,h2(id)*9.0)+gf*4.0));
              m=max(m, step(length(ctr), rad));
            }
          }
          return m;
        } else if(uPaintMode<3.5){
          // 3) 위에서 아래로 긋는 세로 붓질 (줄마다 속도가 다르다)
          float cols=11.0+floor(fract(sd*4.3)*8.0);
          float cx=p.x/asp*cols+vn2(vec2(p.y*3.0,sd))*0.5; float col=floor(cx);
          float st=h2(vec2(col,sd+1.3))*0.5, sp=0.9+h2(vec2(col,sd+5.1))*0.9;
          float rag=vn2(vec2(cx*40.0,p.y*2.5))*0.14+vn2(vec2(cx*13.0,p.y*9.0))*0.05;
          return step(p.y+rag, (uPaint*1.55-st)*sp*1.5);
        }
        // 4) 엇갈린 대각선: 한쪽 대각선 붓질이 먼저 지나가고, 반대쪽이 남은 자리를 메운다
        float a=0.75; vec2 qa=vec2(p.x*cos(a)+p.y*sin(a), -p.x*sin(a)+p.y*cos(a)), qb=vec2(p.x*cos(-a)+p.y*sin(-a), -p.x*sin(-a)+p.y*cos(-a));
        float ba=floor(qa.y*7.0+vn2(qa*vec2(2.5,6.0)+sd)*1.1+sin(qa.x*4.0)*0.2), bb=floor(qb.y*7.0+vn2(qb*vec2(2.5,6.0)+sd+4.0)*1.1+sin(qb.x*4.0)*0.2);
        float ra=vn2(vec2(qa.x*2.5,qa.y*70.0))*0.2+vn2(vec2(qa.x*9.0,qa.y*25.0))*0.07, rb2=vn2(vec2(qb.x*2.5,qb.y*70.0))*0.2+vn2(vec2(qb.x*9.0,qb.y*25.0))*0.07;
        float xa=clamp((qa.x+0.2)/(asp+0.9),0.0,1.0), xb=clamp((qb.x+0.9)/(asp+1.1),0.0,1.0);
        float ma=step(0.42,h2(vec2(ba,sd)))*step(xa+ra,(uPaint*2.3-h2(vec2(ba,sd+2.0))*0.35)*1.2);
        float mb=step(xb+rb2,((uPaint-0.42)*2.4-h2(vec2(bb,sd+6.0))*0.3)*1.2);
        return max(ma,mb);
      }
      vec3 S(vec2 uv){ vec3 c=texture2D(tColor,uv).rgb; if(uPaint<1.0) c=mix(texture2D(tOld,uv).rgb, c, paintMask(uv)); return pow(aces(c*0.86), vec3(1.0/2.2)); }
      float lum(vec3 c){ return dot(c,vec3(0.299,0.587,0.114)); }
      float lin(vec2 uv){ float d=texture2D(tDepth,uv).x; float z=d*2.0-1.0; return (2.0*uNear*uFar)/(uFar+uNear-z*(uFar-uNear)); }
      const int R=3;
      vec3 kuwahara(vec2 uv, vec2 st){
        vec3 m0=vec3(0),m1=vec3(0),m2=vec3(0),m3=vec3(0),s0=vec3(0),s1=vec3(0),s2=vec3(0),s3=vec3(0);
        for(int j=0;j<=R;j++) for(int i=0;i<=R;i++){
          vec2 o=vec2(float(i),float(j))*st; vec3 c;
          c=S(uv+vec2(-o.x,-o.y)); m0+=c; s0+=c*c;
          c=S(uv+vec2( o.x,-o.y)); m1+=c; s1+=c*c;
          c=S(uv+vec2( o.x, o.y)); m2+=c; s2+=c*c;
          c=S(uv+vec2(-o.x, o.y)); m3+=c; s3+=c*c;
        }
        float n=float((R+1)*(R+1));
        m0/=n; m1/=n; m2/=n; m3/=n;
        vec3 v0=abs(s0/n-m0*m0), v1=abs(s1/n-m1*m1), v2=abs(s2/n-m2*m2), v3=abs(s3/n-m3*m3);
        float w0=1.0/(1e-5+pow(v0.r+v0.g+v0.b,2.0)), w1=1.0/(1e-5+pow(v1.r+v1.g+v1.b,2.0));
        float w2=1.0/(1e-5+pow(v2.r+v2.g+v2.b,2.0)), w3=1.0/(1e-5+pow(v3.r+v3.g+v3.b,2.0));
        return (m0*w0+m1*w1+m2*w2+m3*w3)/(w0+w1+w2+w3);
      }
      // 월드에 고정된 붓결: 정해진 몇 방향으로 길쭉한 3D 노이즈를 섞는다 (위치에 따라 좌표를 회전시키지 않음 → 동심원 무늬 없음)
      float an(vec3 p, vec3 st){ vec3 q=p*st; return n3(q)*0.8+n3(q*1.9+3.1)*0.2; }
      float strokeN(vec3 P, float s, vec3 N){
        vec3 p=P/s;
        float w=smoothstep(0.35,0.65,n3(P*0.05+11.0));
        float g=mix(an(p,vec3(0.28,0.7,1.0)), an(p+7.3,vec3(1.0,0.7,0.28)), w);          // 바닥: 두 방향의 붓결이 번갈아
        float v=mix(an(p,vec3(1.0,0.28,1.0)), an(p+3.1,vec3(0.28,1.0,0.28)), w*0.6);     // 벽: 세로 붓결 위주
        return mix(v,g,smoothstep(0.45,0.8,abs(N.y)));
      }
      void main(){
        // 수채화: 물에 번진 가장자리, 가장자리에 고여 마른 물감, 고르지 않은 물 자국, 종이의 결.
        // 얼룩은 화면이 아니라 세계에 붙어 있어, 시점이 움직여도 막처럼 떠다니거나 떨리지 않는다.
        vec2 px=1.0/uRes; vec2 uv=vUv;
        float d0=texture2D(tDepth,uv).x;
        vec4 v0=uInvProj*vec4(uv*2.0-1.0, d0*2.0-1.0, 1.0); v0/=v0.w;
        vec3 wp=(uCamW*v0).xyz; float dist=-v0.z;
        vec3 col=S(uv);
        vec2 o=px*1.7*uPr;
        vec3 ca=S(uv+vec2(o.x,0.0)), cb=S(uv-vec2(o.x,0.0)), cc=S(uv+vec2(0.0,o.y)), cd=S(uv-vec2(0.0,o.y));
        col=mix(col,(ca+cb+cc+cd)*0.25,mix(0.5,0.42,uOil)*uSoft);                                   // 마르기 전에 옆 색과 섞인다
        #ifndef LITE
        vec2 o2=px*4.5*uPr; vec3 wide=(S(uv+o2)+S(uv-o2)+S(uv+vec2(o2.x,-o2.y))+S(uv+vec2(-o2.x,o2.y)))*0.25;
        col=mix(col,wide,mix(0.25,0.18,uOil)*uSoft);
        #endif
        float edge=length(ca-cb)+length(cc-cd);
        col*=1.0-smoothstep(0.05,0.45,edge)*0.20*(1.0-uOil*0.3);
        // 툰: 형태의 경계에 가는 먹선 (깊이가 끊기는 자리). 가까운 것일수록 또렷하고 멀어지면 사라진다
        { float dC=lin(uv); vec2 q=px*1.4*uPr;
          float ex=lin(uv+vec2(q.x,0.0))+lin(uv-vec2(q.x,0.0))-2.0*dC, ey=lin(uv+vec2(0.0,q.y))+lin(uv-vec2(0.0,q.y))-2.0*dC;
          float ln=smoothstep(0.035,0.11,(abs(ex)+abs(ey))/dC)*(1.0-smoothstep(40.0,140.0,dC));
          col=mix(col, col*0.28+vec3(0.012,0.022,0.024), ln*0.8*uOil*uInk); }                              // 색면의 가장자리에 고인 물감
        float wash=0.5, gran=0.5;
        if(dist<420.0){ wash=n3(wp*0.33)*0.55+n3(wp*1.05+7.0)*0.45; gran=n3(wp*8.0)*0.6+n3(wp*21.0+3.0)*0.4; }
        else { vec3 dir=normalize(wp-uCamPos); wash=n3(dir*5.0)*0.6+n3(dir*13.0+2.0)*0.4; gran=n3(dir*70.0); }
        float L=lum(col);
        col*=1.0+(wash-0.5)*mix(0.26,0.2,uOil);
        // 유화: 넓은 붓으로 한 방향씩 눌러 바른 결 (세계에 고정, 아주 옅게)
        if(dist<420.0){ float br=mix(an(wp*2.4,vec3(0.22,1.0,0.5)), an(wp*2.4+5.0,vec3(1.0,0.26,0.5)), smoothstep(0.35,0.65,n3(wp*0.19+3.0))); col*=1.0+(br-0.5)*0.05*uOil; }                                              // 물이 많았던 곳과 적었던 곳
        col*=1.0-(gran-0.5)*0.14*(1.0-L)*(1.0-uOil*0.2);                                      // 가라앉은 안료 알갱이 (짙은 색에서 더 보인다)
        // 눈이 편한 색: 채도를 낮추고, 검정은 남빛 회색으로 띄우고, 흰빛은 종이 색으로 가라앉힌다
        L=lum(col); col=mix(vec3(L),col,mix(0.80,uSat,uOil));
        col=mix(col*0.84+vec3(0.034,0.040,0.054), col*uGain+uLift, uOil);     // 유화 쪽은 작품마다 정한 값으로 (일괄 색 필터 없음)
        col=mix(col, vec3(0.84,0.80,0.70), smoothstep(0.62,1.0,L)*0.45*(1.0-uOil*0.5));
        // 종이의 결
        vec2 fc=vUv*uRes/uPr; float k=clamp(uCanvas,0.0,1.5);
        float pg=vn2(fc*0.9)*0.5+vn2(fc*0.33+4.0)*0.3+vn2(fc*0.11+9.0)*0.2;
        col*=1.0+(pg-0.5)*mix(0.18,0.14,uOil)*k;
        col*=1.0-uScan*(0.16*(0.5+0.5*sin(fc.y*2.094))+0.03*sin(fc.y*0.05));
        vec2 vv=vUv-0.5; col*=1.0-dot(vv,vv)*mix(0.5,0.32,uOil);
        col=mix(vec3(0.016,0.024,0.030), col, uFade);
        gl_FragColor=vec4(clamp(col,0.0,1.0),1.0);
      }`,
  });
  const scene = new THREE.Scene();
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat); quad.frustumCulled = false;
  scene.add(quad);
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  return { scene, cam, mat };
}

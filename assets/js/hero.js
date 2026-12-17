/* Topo: página de mangá rasgada por dois raios. As calhas entre os quadros são os raios; a descarga sai deles
   e troca a arte. Tempo contínuo, laço de 15 s sem emenda (f de 0 a 180, 12 por segundo), o mesmo do MP4. */
(function () {
  var VS = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
  var FS = [
    'precision highp float;',
    'uniform vec2 uR,uL,uZ;uniform float uPag,uK,uO,uIn;uniform vec3 uW;',
    'uniform sampler2D uA0,uB0,uA1,uB1,uA2,uB2;',
    'const vec3 PAPEL=vec3(.933,.941,.961);const vec3 NEGRO=vec3(.012,.014,.026);const vec3 AZUL=vec3(.114,.169,1.);const vec3 CLARO=vec3(.80,.86,1.);',
    'float h2(vec2 v){return fract(sin(dot(v,vec2(127.1,311.7)))*43758.5453);}',
    'float n2(vec2 v){vec2 i=floor(v),f=fract(v);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}',
    'float seg(vec2 p,vec2 a,vec2 b){vec2 q=p-a,d=b-a;return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.));}',
    /* x do raio em função de y, entre dois nós */
    'float li(float t,vec2 a,vec2 b){return mix(a.x,b.x,clamp((a.y-t)/(a.y-b.y),0.,1.));}',
    /* frente elétrica: ruído em crista, quebrada como galho de raio */
    'float galho(vec2 q,float s){float a=abs(n2(q*4.2+s)-.5)*2.;float b=abs(n2(q*10.+s*3.)-.5)*2.;float c=abs(n2(q*23.+s*7.)-.5)*2.;return a*.6+b*.28+c*.12;}',
    'vec3 arte(sampler2D T,vec2 c,vec2 m,vec2 uv,float z){vec2 q=(uv-c)/m;float b=m.x/m.y,t=.74;',
    ' vec2 v=b<t?vec2(q.x*b/t,q.y):vec2(q.x,q.y*t/b+(1.-t/b)*.62);v*=z;return texture2D(T,vec2(v.x*.5+.5,.5-v.y*.5)).rgb;}',
    /* painel: arte velha, queima, arco e arte nova. dn = distância ao raio, 0..1 */
    'vec3 painel(sampler2D A,sampler2D B,vec2 c,vec2 m,vec2 uv,float dn,float w,float s){',
    ' vec3 a=mix(NEGRO,arte(A,c,m,uv,uZ.x),step(.999,uIn));vec3 b=arte(B,c,m,uv,uZ.y);',
    ' if(w<=0.)return a;if(w>=1.)return b;',
    ' float e=w*1.62-.12-dn-galho(uv,s)*.42;',
    ' vec3 r=mix(a,NEGRO,smoothstep(-.20,-.02,e));r=mix(r,b,smoothstep(0.,.012,e));',
    ' float l=abs(e);r=mix(r,AZUL,exp(-l*17.)*.85);r=mix(r,CLARO,smoothstep(.026,.006,l));return r;}',
    'void main(){',
    ' vec2 uv=(gl_FragCoord.xy*2.-uR)/uR.y;float px=2./uR.y;float k=uK;',
    /* o raio respira: tremor curto que anda com o laço */
    ' vec2 tr=vec2((n2(vec2(uv.y*13.,2.)+uL*.8)-.5)*.010+(n2(vec2(uv.y*41.,9.)+uL*1.3)-.5)*.005,(n2(vec2(uv.x*15.,5.)+uL*.8)-.5)*.010);',
    ' vec2 p=vec2(abs(uv.x)+tr.x,uv.y+tr.y*uPag);',
    ' float dB,lado,dF,queda;vec2 c0,m0,c1,m1;float nC,nL;',
    ' float g=uPag>.5?.0165:.0150;',
    ' if(uPag<.5){',
    '  vec2 a=vec2(.665*k,1.12),b=vec2(.475*k,.20),c=vec2(.615*k,.125),d=vec2(.425*k,-.46),e=vec2(.535*k,-.52),f=vec2(.37*k,-1.12);',
    '  dB=min(min(seg(p,a,b),seg(p,b,c)),min(min(seg(p,c,d),seg(p,d,e)),seg(p,e,f)));',
    '  float y=uv.y;float x=y>b.y?li(y,a,b):y>c.y?li(y,b,c):y>d.y?li(y,c,d):y>e.y?li(y,d,e):li(y,e,f);',
    '  lado=p.x-x;',
    '  float topo=.80-(p.x/uO)*.05;dF=min(topo-uv.y,uO-.05*(.8-uv.y)*k-p.x);',
    '  c0=vec2(0.,-.1);m0=vec2(.64*k,.9);c1=vec2((.40*k+uO)*.5,-.1);m1=vec2((uO-.40*k)*.5,.9);',
    '  nC=dB/(.50*k);nL=dB/(uO-.45*k);queda=(1.-uv.y)*.5;',
    ' }else{',
    '  float B=uO;vec2 a=vec2(0.,-.335),b=vec2(B*.42,-.235),c=vec2(B*.50,-.345),d=vec2(B*1.06,-.245);',
    '  vec2 q=vec2(uv.x+tr.x,uv.y);vec2 e=vec2(.045,-.63),f=vec2(-.04,-.675),h=vec2(0.,-1.02);',
    '  float dH=min(min(seg(p,a,b),seg(p,b,c)),seg(p,c,d));',
    '  float dV=min(min(seg(q,a,e),seg(q,e,f)),seg(q,f,h));',
    '  dB=min(dH,dV);float x=p.x;float y=x<b.x?mix(a.y,b.y,x/b.x):x<c.x?mix(b.y,c.y,(x-b.x)/(c.x-b.x)):mix(c.y,d.y,clamp((x-c.x)/(d.x-c.x),0.,1.));',
    '  lado=y-uv.y;',
    '  dF=min(min(.965-(p.x/B)*.02-uv.y,uv.y+.965-(p.x/B)*.02),B-p.x);',
    '  c0=vec2(0.,.32);m0=vec2(B,.66);c1=vec2(B*.5,-.63);m1=vec2(B*.52,.36);',
    '  nC=dH/1.2;nL=dB/.42;queda=(1.-uv.y)*.5;',
    ' }',
    ' float lx=uv.x;if(uPag>.5){float y=uv.y;vec2 a=vec2(0.,-.335),e=vec2(.045,-.63),f=vec2(-.04,-.675),h=vec2(0.,-1.02);lx=uv.x-(y>e.y?li(y,a,e):y>f.y?li(y,e,f):li(y,f,h));}',
    ' vec3 d;',
    ' if(lado<0.)d=painel(uA1,uB1,c0,m0,uv,nC,uW.y,1.7);',
    ' else if(lx<0.)d=painel(uA0,uB0,vec2(-c1.x,c1.y),m1,uv,nL,uW.x,3.1);',
    ' else d=painel(uA2,uB2,c1,m1,uv,nL,uW.z,5.3);',
    ' float dentro=min(dB-g,dF);',
    ' vec3 cor=mix(NEGRO,d,smoothstep(0.,px*1.4,dentro));',
    ' cor=mix(cor,PAPEL,(1.-smoothstep(px*.8,px*2.,abs(dentro)))*.92);',
    /* o raio: miolo branco, corpo azul, luz que vaza nos quadros; mais forte na descarga */
    ' float desc=0.;vec3 ww=uW*(1.-uW)*4.;desc=max(ww.y,max(ww.x,ww.z));',
    ' float viva=.80+.20*n2(uL*2.+3.)+desc*.9;',
    ' float cai=smoothstep(0.,.06,uIn*3.2-queda);',
    ' float apaga=uPag>.5?step(0.,dF+.03):1.;viva*=cai*apaga;',
    ' float gl=exp(-dB*26.)*.62+exp(-dB*7.)*.16*desc;cor=mix(cor,AZUL,clamp(gl*viva,0.,1.));',
    ' float esp=.0052+.0036*n2(vec2(uv.y*9.+uv.x*7.,1.)+uL)+.003*desc;',
    ' cor=mix(cor,AZUL*1.15,smoothstep(esp+.006,esp+.001,dB)*cai*apaga);cor=mix(cor,vec3(.95,.97,1.),smoothstep(esp*.62+px,esp*.62-px,dB)*cai*apaga);',
    ' cor+=AZUL*.16*desc*(1.-step(.001,-dentro))*exp(-dB*3.);',
    ' if(uPag<.5){',
    '  float fade=smoothstep(-1.,-.42,uv.y);cor=mix(NEGRO,cor,mix(fade,1.,.10));',
    '  vec2 lq=(uv-vec2(0.,-.50))/vec2(1.15,.40);cor=mix(cor,NEGRO,(1.-smoothstep(.30,1.2,length(lq)))*.86);',
    '  cor=mix(cor,NEGRO,smoothstep(.80,.99,uv.y)*.55);',
    ' }',
    ' gl_FragColor=vec4(cor,1.);}'
  ].join('\n');

  function compila(gl, tipo, src) {
    var s = gl.createShader(tipo); gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    return s;
  }
  function medidas(A) {
    if (A >= 1.05) { var k = Math.min(A / 1.6, 1.22); return { pag: 0, k: k, o: Math.min(1.50 * k, A - .06) }; }
    return { pag: 1, k: 1, o: A * .955 };
  }

  window.heroGL = function (canvas, urls, op) {
    op = op || {};
    var gl = canvas.getContext('webgl', { antialias: false, alpha: false, preserveDrawingBuffer: !!op.preserveDrawingBuffer, powerPreference: 'high-performance' });
    if (!gl) return null;
    var pr = gl.createProgram();
    gl.attachShader(pr, compila(gl, gl.VERTEX_SHADER, VS));
    gl.attachShader(pr, compila(gl, gl.FRAGMENT_SHADER, FS));
    gl.linkProgram(pr); gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    var lp = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(lp); gl.vertexAttribPointer(lp, 2, gl.FLOAT, false, 0, 0);
    var U = {}; ['uR', 'uL', 'uZ', 'uPag', 'uK', 'uO', 'uIn', 'uW', 'uA0', 'uB0', 'uA1', 'uB1', 'uA2', 'uB2'].forEach(function (n) { U[n] = gl.getUniformLocation(pr, n); });
    ['uA0', 'uB0', 'uA1', 'uB1', 'uA2', 'uB2'].forEach(function (n, i) { gl.uniform1i(U[n], i); });
    var tex = [[null, null, null], [null, null, null], [null, null, null]]; /* [painel][arte] */
    function carrega(painel, arte, img) {
      var t = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, t);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img);
      tex[painel][arte] = t;
    }
    function clamp(x) { return Math.max(0, Math.min(1, x)); }
    function suave(x) { x = clamp(x); return x * x * (3 - 2 * x); }
    /* a arte só aproxima, nunca volta */
    function zoom(idade) { return 1 - .06 * idade; }
    function desenhar(f, intro) {
      gl.viewport(0, 0, canvas.width, canvas.height);
      var m = medidas(canvas.width / canvas.height), abre = intro !== undefined && intro < 1;
      gl.uniform2f(U.uR, canvas.width, canvas.height);
      gl.uniform1f(U.uPag, m.pag); gl.uniform1f(U.uK, m.k); gl.uniform1f(U.uO, m.o);
      var ang = f / 180 * Math.PI * 2;
      gl.uniform2f(U.uL, Math.cos(ang) * 5, Math.sin(ang) * 5);
      gl.uniform1f(U.uIn, abre ? intro : 1);
      var c = Math.floor(f / 60) % 3, l = f % 60, w;
      if (abre) {
        gl.uniform2f(U.uZ, 1, zoom(.5));
        w = [.36, .26, .36].map(function (a) { return clamp((intro - a) / .62); });
      } else {
        gl.uniform2f(U.uZ, zoom((l / 60 + 1) / 2), zoom(l / 120));
        w = [7, 0, 7].map(function (a) { return suave((l - 38 - a) / 14); });
      }
      gl.uniform3f(U.uW, w[0], w[1], w[2]);
      for (var p = 0; p < 3; p++) {
        var a = c, b = abre ? c : (c + 1) % 3;
        var ta = tex[p][a] || tex[p][0], tb = tex[p][b] || tex[p][0];
        gl.activeTexture(gl.TEXTURE0 + p * 2); gl.bindTexture(gl.TEXTURE_2D, ta);
        gl.activeTexture(gl.TEXTURE0 + p * 2 + 1); gl.bindTexture(gl.TEXTURE_2D, tb);
      }
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    return { desenhar: desenhar, carrega: carrega, gl: gl };
  };
})();

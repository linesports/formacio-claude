/* ==========================================================================
   Fons viu: boira càlida generada amb un shader, lligada a la càmera.
   Si no hi ha WebGL, l'escenari es queda en negre (fallback net).
   ========================================================================== */
(function () {
  'use strict';
  const canvas = document.getElementById('bg');
  if (!canvas) return;
  const RW = 1280, RH = 720;
  canvas.width = RW; canvas.height = RH;
  let gl = null;
  try { gl = canvas.getContext('webgl', { antialias: false, alpha: false, powerPreference: 'low-power' }); } catch (e) { gl = null; }

  const state = { x: 960, y: 540, w: 1920, amt: 1, amtTarget: 1 };
  window.BG = {
    cam(x, y, w) { state.x = x; state.y = y; state.w = w; },
    amount(a) { state.amtTarget = a; }
  };
  if (!gl) { canvas.style.display = 'none'; return; }

  const VS = 'attribute vec2 p; void main(){ gl_Position = vec4(p, 0., 1.); }';
  const FS = [
    'precision highp float;',
    'uniform vec2 uRes; uniform float uT; uniform vec3 uCam; uniform float uAmt;',
    'float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }',
    'float noise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);',
    '  return mix(mix(hash(i), hash(i + vec2(1., 0.)), f.x), mix(hash(i + vec2(0., 1.)), hash(i + vec2(1., 1.)), f.x), f.y); }',
    'float fbm(vec2 p){ float a = .5, s = 0.; for (int i = 0; i < 5; i++){ s += a * noise(p); p = p * 2.03 + vec2(17.1, 9.2); a *= .5; } return s; }',
    'void main(){',
    '  vec2 uv = gl_FragCoord.xy / uRes;',
    '  vec2 p = (uv - .5) * vec2(uRes.x / uRes.y, 1.);',
    '  vec2 q = p * (1.05 + .14 * uCam.z) + uCam.xy * vec2(.00024, -.00024);',
    '  float t = uT * .028;',
    '  float n = fbm(q * 1.25 + vec2(t, -t * .6));',
    '  float m = fbm(q * 2.05 - vec2(t * .7, t * .4) + n * 1.25);',
    '  float k = fbm(q * .85 + 7.3 + vec2(-t * .4, t * .5));',
    '  vec3 coral = vec3(.85, .47, .34), amber = vec3(.96, .72, .45), plum = vec3(.36, .22, .52);',
    '  vec3 col = coral * smoothstep(.44, .92, m) * .23',
    '           + amber * smoothstep(.34, .62, n * m * 1.9) * .10',
    '           + plum * smoothstep(.48, .92, k) * .09;',
    '  col *= uAmt;',
    '  col *= smoothstep(1.2, .15, length(p * vec2(.82, 1.)));',
    '  col += (hash(gl_FragCoord.xy + fract(uT) * 91.7) - .5) * .016;',
    '  gl_FragColor = vec4(max(col, 0.), 1.);',
    '}'
  ].join('\n');

  function sh(type, src) {
    const s = gl.createShader(type);
    gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) { console.warn('[bg]', gl.getShaderInfoLog(s)); return null; }
    return s;
  }
  const vs = sh(gl.VERTEX_SHADER, VS), fs = sh(gl.FRAGMENT_SHADER, FS);
  if (!vs || !fs) { canvas.style.display = 'none'; return; }
  const prog = gl.createProgram();
  gl.attachShader(prog, vs); gl.attachShader(prog, fs); gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { canvas.style.display = 'none'; return; }
  gl.useProgram(prog);
  const buf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(prog, 'p');
  gl.enableVertexAttribArray(loc);
  gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const uRes = gl.getUniformLocation(prog, 'uRes'), uT = gl.getUniformLocation(prog, 'uT'),
        uCam = gl.getUniformLocation(prog, 'uCam'), uAmt = gl.getUniformLocation(prog, 'uAmt');
  gl.viewport(0, 0, RW, RH);
  gl.uniform2f(uRes, RW, RH);

  const t0 = performance.now();
  function frame(now) {
    state.amt += (state.amtTarget - state.amt) * 0.04;
    gl.uniform1f(uT, (now - t0) / 1000);
    gl.uniform3f(uCam, state.x, state.y, Math.log2(state.w / 1920));
    gl.uniform1f(uAmt, state.amt);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();

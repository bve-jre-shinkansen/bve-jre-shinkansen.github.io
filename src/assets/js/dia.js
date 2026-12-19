/* Diagram-select style 3D train (three.js, loaded only when the section is near the viewport).
   Scroll inside the section drives the train sliding in and the camera turning to a 3/4 front view.
   prefers-reduced-motion: the final pose is shown without scroll motion.
   Without WebGL the static fallback image stays. */
const stage = document.querySelector('[data-dia]');
if (stage) {
  const canvas = stage.querySelector('canvas');
  const stick = stage.querySelector('.dia-stick');
  const model = new URL('../models/e2-n.glb', import.meta.url).href;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let started = false;

  const start = async () => {
    if (started) return; started = true;
    let THREE, GLTFLoader;
    try {
      THREE = await import('three');
      ({ GLTFLoader } = await import('three/addons/loaders/GLTFLoader.js'));
    } catch (e) { return; }
    let renderer;
    try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true }); } catch (e) { return; }
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.05;
    renderer.shadowMap.enabled = true;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));

    const scene = new THREE.Scene();
    const cam = new THREE.PerspectiveCamera(24, 2, 0.5, 400);
    scene.add(new THREE.HemisphereLight(0xffffff, 0x3a3f47, 1.5));
    const sun = new THREE.DirectionalLight(0xffffff, 2.4);
    sun.position.set(-12, 18, -10); sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    Object.assign(sun.shadow.camera, { left: -45, right: 45, top: 12, bottom: -12, near: 1, far: 80 });
    scene.add(sun);
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.ShadowMaterial({ opacity: 0.35 }));
    floor.rotation.x = -Math.PI / 2; floor.position.y = -0.15; floor.receiveShadow = true; scene.add(floor);

    const train = new THREE.Group(); scene.add(train);
    try {
      const g = await new GLTFLoader().loadAsync(model);
      g.scene.traverse((o) => { if (o.isMesh) { o.castShadow = true; } });
      train.add(g.scene);
    } catch (e) { return; }

    const size = () => {
      const w = canvas.clientWidth, h = canvas.clientHeight;
      renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix();
    };
    const ease = (t) => 1 - Math.pow(1 - t, 3);
    const progress = () => {
      if (reduce) return 1;
      if (getComputedStyle(stick).position !== 'sticky') {
        // narrow screens: no pinning; the train runs in while the view crosses the lower part of the screen
        const v = canvas.getBoundingClientRect();
        return Math.min(1, Math.max(0, (innerHeight - v.top) / (innerHeight * 0.75)));
      }
      const r = stage.getBoundingClientRect();
      const total = r.height - window.innerHeight;
      return total > 0 ? Math.min(1, Math.max(0, -r.top / (total * 0.7))) : 1;
    };
    const draw = () => {
      const p = ease(progress());
      // train glides forward (nose points to +z): starts 70 m back, stops at 0
      train.position.z = -70 * (1 - p);
      // camera swings from a side view to a 3/4 front view
      const yaw = (78 - 50 * p) * Math.PI / 180;
      const R = 34 - 8 * p;
      const target = new THREE.Vector3(0, 1.7, 4);
      cam.position.set(Math.sin(yaw) * R, 2.2 + 1.4 * p, target.z + Math.cos(yaw) * R);
      cam.lookAt(target);
      renderer.render(scene, cam);
    };
    size(); draw();
    stage.classList.add('is-3d');
    let raf = 0;
    const req = () => { if (!raf) raf = requestAnimationFrame(() => { raf = 0; draw(); }); };
    if (!reduce) addEventListener('scroll', req, { passive: true });
    new ResizeObserver(() => { size(); req(); }).observe(canvas);
  };

  const io = new IntersectionObserver((es) => {
    if (es.some((e) => e.isIntersecting)) { io.disconnect(); start(); }
  }, { rootMargin: '600px 0px' });
  io.observe(stage);
}

// Gộp Three.js và phần mở rộng hay dùng thành một file thường (window.THREE), để phim chạy cả khi mở thẳng từ đĩa.
export * from 'three';
export { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
export { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
export { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
export { SVGLoader } from 'three/addons/loaders/SVGLoader.js';
export { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
export { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
export { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
export { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
export { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
export * as BufferGeometryUtils from 'three/addons/utils/BufferGeometryUtils.js';

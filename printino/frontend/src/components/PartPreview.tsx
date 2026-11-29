import { OrbitControls } from '@react-three/drei'
import { Canvas, useLoader, useThree } from '@react-three/fiber'
import { Component, Suspense, useEffect, useMemo, useState, type ReactNode } from 'react'
import { Vector3, type BufferGeometry } from 'three'
import { STLLoader } from 'three/addons/loaders/STLLoader.js'
import './PartPreview.css'

interface Props {
  url: string
}

type Size = [number, number, number]

/** Loaded lazily: three.js only ships once there is a part to show. */
export default function PartPreview({ url }: Props) {
  const [size, setSize] = useState<Size | null>(null)
  const maxDim = size ? Math.max(...size) : 50
  // 10 mm cells, always a few cells wider than the part: the grid is a real ruler.
  const gridSize = Math.max(60, Math.ceil((maxDim * 3) / 10) * 10)

  return (
    <PreviewBoundary>
      <div className="preview__canvas">
        <Canvas camera={{ position: [60, 50, 70], fov: 35, near: 0.1, far: 5000 }} dpr={[1, 2]}>
          <color attach="background" args={['#1c2127']} />
          <hemisphereLight args={['#ffffff', '#3a4350', 1.6]} />
          <directionalLight position={[40, 80, 50]} intensity={1.8} />
          <gridHelper args={[gridSize, gridSize / 10, '#4a5360', '#2c333c']} position={[0, -0.01, 0]} />
          <Suspense fallback={null}>
            <Model url={url} onSize={setSize} />
          </Suspense>
          {size && <CameraRig size={size} />}
        </Canvas>
        {size ? (
          <p className="preview__size figure">
            {size.map((v) => Number(v.toFixed(1))).join(' × ')} mm · grid 10 mm
          </p>
        ) : (
          <p className="preview__overlay">Loading the model…</p>
        )}
      </div>
    </PreviewBoundary>
  )
}

/** STL is Z-up in millimetres; stand it on the grid, centred, Y-up for three.js. */
function useStandingGeometry(raw: BufferGeometry): { geometry: BufferGeometry; size: Size } {
  return useMemo(() => {
    const geometry = raw.clone()
    geometry.rotateX(-Math.PI / 2)
    geometry.computeBoundingBox()
    const box = geometry.boundingBox!
    const centre = box.getCenter(new Vector3())
    geometry.translate(-centre.x, -box.min.y, -centre.z)
    geometry.computeVertexNormals()
    const dims = box.getSize(new Vector3())
    // Report in the STL's own axes: x, y (depth), z (height).
    return { geometry, size: [dims.x, dims.z, dims.y] }
  }, [raw])
}

function Model({ url, onSize }: { url: string; onSize: (s: Size) => void }) {
  const raw = useLoader(STLLoader, url)
  const { geometry, size } = useStandingGeometry(raw)
  useEffect(() => onSize(size), [size, onSize])
  return (
    <mesh geometry={geometry}>
      <meshStandardMaterial color="#c9ced6" roughness={0.55} metalness={0.05} />
    </mesh>
  )
}

/** Frames the part from a fixed three-quarter view above the grid. */
function CameraRig({ size }: { size: Size }) {
  const camera = useThree((s) => s.camera)
  const height = size[2]
  const target = useMemo(() => new Vector3(0, height / 2, 0), [height])
  const distance = Math.max(...size) * 3.2

  useEffect(() => {
    const dir = new Vector3(1, 0.75, 1.15).normalize()
    camera.position.copy(target.clone().add(dir.multiplyScalar(distance)))
    camera.lookAt(target)
    camera.updateProjectionMatrix()
  }, [camera, target, distance])

  return (
    <OrbitControls
      makeDefault
      target={target}
      enablePan={false}
      minDistance={distance * 0.4}
      maxDistance={distance * 3}
      maxPolarAngle={Math.PI / 2 - 0.05}
    />
  )
}

class PreviewBoundary extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false }
  static getDerivedStateFromError() {
    return { failed: true }
  }
  render() {
    if (this.state.failed) {
      return (
        <p className="preview__overlay" role="alert">
          The preview couldn't load. The STL file is still fine to download.
        </p>
      )
    }
    return this.props.children
  }
}

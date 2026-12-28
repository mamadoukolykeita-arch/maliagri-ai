import React, { useState, useRef, useEffect } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Text, Float } from '@react-three/drei';
import { Box, Sun, Moon, CloudRain, Play, Pause, RotateCcw } from 'lucide-react';
import * as THREE from 'three';

// 3D Plant Model component
function Plant3D({ position, cropType, scale }) {
  const meshRef = useRef();

  useFrame(({ clock }) => {
    if (meshRef.current) {
      meshRef.current.rotation.y = Math.sin(clock.getElapsedTime() * 0.8 + position[0]) * 0.1;
    }
  });

  const getCropColor = () => {
    switch (cropType) {
      case 'Coton': return '#F3F4F6';
      case 'Maïs': return '#FBBF24';
      case 'Riz': return '#34D399';
      default: return '#10B981';
    }
  };

  return (
    <group position={position} scale={[scale, scale, scale]}>
      {/* Stem */}
      <mesh position={[0, 0.4, 0]}>
        <cylinderGeometry args={[0.04, 0.06, 0.8, 8]} />
        <meshStandardMaterial color="#059669" roughness={0.6} />
      </mesh>
      
      {/* Leaves */}
      <mesh position={[0.15, 0.5, 0]} rotation={[0, 0, -0.4]}>
        <boxGeometry args={[0.4, 0.05, 0.15]} />
        <meshStandardMaterial color="#10B981" />
      </mesh>
      <mesh position={[-0.15, 0.6, 0]} rotation={[0, 0, 0.4]}>
        <boxGeometry args={[0.4, 0.05, 0.15]} />
        <meshStandardMaterial color="#047857" />
      </mesh>

      {/* Fruit / Flower / Ear */}
      <mesh ref={meshRef} position={[0, 0.85, 0]}>
        <sphereGeometry args={[0.18, 12, 12]} />
        <meshStandardMaterial color={getCropColor()} roughness={0.3} />
      </mesh>
    </group>
  );
}

// 3D Ground & Field
function Field3D({ cropType, growthProgress }) {
  const plants = [];
  const count = 7;
  const spacing = 1.2;

  for (let x = -count / 2; x <= count / 2; x++) {
    for (let z = -count / 2; z <= count / 2; z++) {
      const px = x * spacing + (Math.random() * 0.2 - 0.1);
      const pz = z * spacing + (Math.random() * 0.2 - 0.1);
      const plantScale = 0.5 + (growthProgress / 100) * 0.8;
      plants.push(
        <Plant3D
          key={`${x}-${z}`}
          position={[px, 0, pz]}
          cropType={cropType}
          scale={plantScale}
        />
      );
    }
  }

  return (
    <group>
      {/* Earth Soil Base */}
      <mesh position={[0, -0.2, 0]} receiveShadow>
        <boxGeometry args={[12, 0.4, 12]} />
        <meshStandardMaterial color="#3B2615" roughness={0.9} />
      </mesh>
      {/* Grass Top */}
      <mesh position={[0, 0.01, 0]} receiveShadow>
        <planeGeometry args={[11.8, 11.8]} rotation={[-Math.PI / 2, 0, 0]} />
        <meshStandardMaterial color="#1E3E2B" roughness={0.8} />
      </mesh>

      {/* Render Plant Rows */}
      {plants}
    </group>
  );
}

export default function Farm3DViewer() {
  const [selectedCrop, setSelectedCrop] = useState('Maïs');
  const [isNight, setIsNight] = useState(false);
  const [isRaining, setIsRaining] = useState(false);
  const [growth, setGrowth] = useState(65);
  const [isGrowing, setIsGrowing] = useState(false);

  useEffect(() => {
    let interval;
    if (isGrowing) {
      interval = setInterval(() => {
        setGrowth((prev) => (prev >= 100 ? 10 : prev + 2));
      }, 200);
    }
    return () => clearInterval(interval);
  }, [isGrowing]);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="glass-panel rounded-3xl p-6 border border-emerald-300/40 flex flex-col md:flex-row items-center justify-between gap-4">
        <div className="flex items-center space-x-3">
          <div className="p-3 rounded-2xl bg-emerald-100 text-emerald-700">
            <Box className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-[#10241a]">Visualiseur 3D de la Ferme 🌾</h2>
            <p className="text-xs text-[#3f5648]">Simulation 3D de la croissance des cultures et du climat de la parcelle</p>
          </div>
        </div>

        {/* 3D Controls toolbar */}
        <div className="flex flex-wrap items-center gap-2">
          {['Maïs', 'Coton', 'Riz', 'Sorgho'].map((crop) => (
            <button
              key={crop}
              onClick={() => setSelectedCrop(crop)}
              className={`px-3 py-1.5 rounded-xl text-xs font-bold transition-all ${
                selectedCrop === crop
                  ? 'bg-emerald-600 text-[#10241a] shadow-md glow-emerald'
                  : 'bg-[#0c1c14] text-[#3f5648] border border-[#d9e5da]/60 hover:border-emerald-400'
              }`}
            >
              {crop}
            </button>
          ))}

          <button
            onClick={() => setIsNight(!isNight)}
            className="p-2 rounded-xl bg-[#0c1c14] border border-[#d9e5da]/60 text-amber-300 hover:border-emerald-400"
            title="Basculer Jour/Nuit"
          >
            {isNight ? <Moon className="w-4 h-4 text-indigo-400" /> : <Sun className="w-4 h-4 text-amber-400" />}
          </button>

          <button
            onClick={() => setIsRaining(!isRaining)}
            className={`p-2 rounded-xl border ${
              isRaining ? 'bg-sky-900/60 border-sky-500 text-sky-300' : 'bg-[#0c1c14] border-[#d9e5da]/60 text-sky-400'
            }`}
            title="Basculer la pluie"
          >
            <CloudRain className="w-4 h-4" />
          </button>

          <button
            onClick={() => setIsGrowing(!isGrowing)}
            className="flex items-center space-x-1 px-3 py-1.5 rounded-xl bg-emerald-100/80 border border-emerald-600 text-emerald-800 text-xs font-bold"
          >
            {isGrowing ? <Pause className="w-3.5 h-3.5" /> : <Play className="w-3.5 h-3.5" />}
            <span>{isGrowing ? 'Pause' : 'Simuler Croissance'}</span>
          </button>
        </div>
      </div>

      {/* 3D Canvas Container */}
      <div className="relative h-[480px] w-full rounded-3xl overflow-hidden glass-panel border border-emerald-300/40 shadow-2xl">
        
        {/* Overlay Stats */}
        <div className="absolute top-4 left-4 z-10 space-y-2 pointer-events-none">
          <div className="bg-[#09150e]/90 backdrop-blur-md px-3.5 py-2 rounded-xl border border-emerald-300/60 text-xs text-[#10241a]">
            <span className="text-[#63786a]">Culture 3D: </span>
            <span className="font-bold text-emerald-700">{selectedCrop}</span>
          </div>
          <div className="bg-[#09150e]/90 backdrop-blur-md px-3.5 py-2 rounded-xl border border-emerald-300/60 text-xs text-[#10241a]">
            <span className="text-[#63786a]">Stade de Croissance: </span>
            <span className="font-bold text-amber-300">{growth}%</span>
          </div>
        </div>

        <Canvas camera={{ position: [8, 6, 8], fov: 45 }}>
          <ambientLight intensity={isNight ? 0.2 : 0.7} />
          <directionalLight
            position={[10, 15, 10]}
            intensity={isNight ? 0.3 : 1.2}
            color={isNight ? '#818cf8' : '#fff7ed'}
            castShadow
          />
          <Field3D cropType={selectedCrop} growthProgress={growth} />
          <OrbitControls enableZoom={true} maxPolarAngle={Math.PI / 2.1} minDistance={4} maxDistance={18} />
        </Canvas>

        {/* Bottom Bar Info */}
        <div className="absolute bottom-4 left-4 right-4 z-10 bg-[#09150e]/90 backdrop-blur-md px-4 py-3 rounded-2xl border border-emerald-300/60 flex items-center justify-between text-xs text-[#3f5648]">
          <span>💡 <strong>Conseil 3D:</strong> Utilisez la souris pour faire pivoter, zoomer et observer la ferme.</span>
          <div className="flex items-center space-x-2">
            <span>Progression:</span>
            <input
              type="range"
              min="10"
              max="100"
              value={growth}
              onChange={(e) => setGrowth(parseInt(e.target.value))}
              className="accent-emerald-500 w-32 cursor-pointer"
            />
          </div>
        </div>

      </div>
    </div>
  );
}

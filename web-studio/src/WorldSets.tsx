import React from "react";

export type TimeMood = "day" | "noon" | "sunset" | "night";
export type WorldKind = "town_square" | "mansion_row" | "school" | "interior";

const MOOD_PRESETS: Record<
  TimeMood,
  { sky: string; fog: string; sunColor: string; sunIntensity: number; sunPos: [number, number, number]; ambient: number }
> = {
  day:    { sky: "#57a6ff", fog: "#9fd8ff", sunColor: "#ffe4b8", sunIntensity: 2.2, sunPos: [22, 26, 18], ambient: 0.75 },
  noon:   { sky: "#3394ff", fog: "#d6f0ff", sunColor: "#ffffff", sunIntensity: 2.8, sunPos: [6, 42, 8],   ambient: 0.90 },
  sunset: { sky: "#d96b43", fog: "#ff9b54", sunColor: "#ff9044", sunIntensity: 1.9, sunPos: [36, 9, 12],  ambient: 0.50 },
  night:  { sky: "#070e24", fog: "#0b1530", sunColor: "#7aa7ff", sunIntensity: 0.65, sunPos: [-16, 24, 14], ambient: 0.22 },
};

export const WorldSets: React.FC<{ mood: TimeMood; world: WorldKind }> = ({ mood, world }) => {
  const m = MOOD_PRESETS[mood] || MOOD_PRESETS.day;
  const isNight = mood === "night";

  return (
    <>
      <color attach="background" args={[m.sky]} />
      <fog attach="fog" args={[m.fog, 38, 120]} />
      <ambientLight intensity={m.ambient} color={isNight ? "#6d88cc" : "#ffffff"} />
      <directionalLight position={m.sunPos} intensity={m.sunIntensity} color={m.sunColor} castShadow />

      {/* Ground */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} receiveShadow>
        <planeGeometry args={[180, 180]} />
        <meshStandardMaterial color={world === "interior" ? "#8b5a36" : "#4b9e47"} roughness={0.85} />
      </mesh>

      {world === "mansion_row" && (
        <group>
          {/* Wide road + sidewalk */}
          <mesh position={[0, 0.03, 5]} receiveShadow>
            <boxGeometry args={[120, 0.06, 9]} />
            <meshStandardMaterial color="#3c4048" roughness={0.85} />
          </mesh>
          <mesh position={[0, 0.06, -0.4]} receiveShadow>
            <boxGeometry args={[120, 0.12, 2.2]} />
            <meshStandardMaterial color="#d9dde4" roughness={0.75} />
          </mesh>
          {/* Modern Glass & Pool Cantilever Mansion */}
          <mesh position={[0, 3.2, -10]} castShadow receiveShadow>
            <boxGeometry args={[14, 6.4, 8]} />
            <meshStandardMaterial color="#f2f4f7" roughness={0.45} />
          </mesh>
          <mesh position={[-1, 8.8, -11]} castShadow receiveShadow>
            <boxGeometry args={[16, 5.2, 10]} />
            <meshStandardMaterial color="#e8ecf2" roughness={0.45} />
          </mesh>
          <mesh position={[1.5, 3.2, -5.9]}>
            <boxGeometry args={[8.5, 5.2, 0.2]} />
            <meshStandardMaterial color={isNight ? "#ffe599" : "#7ec4f2"} emissive={isNight ? "#ffb84d" : "#000000"} emissiveIntensity={isNight ? 0.9 : 0} />
          </mesh>
          <mesh position={[3, 0.08, -3.5]}>
            <boxGeometry args={[6.5, 0.12, 3.2]} />
            <meshStandardMaterial color="#25b4f0" roughness={0.15} />
          </mesh>
        </group>
      )}

      {world === "town_square" && (
        <group>
          <mesh position={[0, 0.04, 0]} receiveShadow>
            <boxGeometry args={[36, 0.08, 30]} />
            <meshStandardMaterial color="#b9b6ad" roughness={0.85} />
          </mesh>
          {/* Clocktower Town Hall */}
          <mesh position={[0, 4.5, -14]} castShadow>
            <boxGeometry args={[14, 9, 8]} />
            <meshStandardMaterial color="#ede6d5" roughness={0.65} />
          </mesh>
          <mesh position={[0, 12.2, -14]} castShadow>
            <boxGeometry args={[4.4, 7, 4.4]} />
            <meshStandardMaterial color="#ede6d5" roughness={0.65} />
          </mesh>
          <mesh position={[0, 13.0, -11.75]}>
            <boxGeometry args={[2.4, 2.4, 0.15]} />
            <meshStandardMaterial color="#fff9e6" emissive={isNight ? "#ffe082" : "#000000"} emissiveIntensity={isNight ? 0.8 : 0} />
          </mesh>
          {/* Central fountain */}
          <mesh position={[0, 0.5, -2]} castShadow>
            <boxGeometry args={[4.5, 1.0, 4.5]} />
            <meshStandardMaterial color="#c8c5bc" roughness={0.7} />
          </mesh>
          <mesh position={[0, 0.95, -2]}>
            <boxGeometry args={[3.7, 0.25, 3.7]} />
            <meshStandardMaterial color="#28a9e0" roughness={0.15} />
          </mesh>
        </group>
      )}

      {world === "school" && (
        <group>
          <mesh position={[0, 4.5, -6]} receiveShadow>
            <boxGeometry args={[34, 9, 0.4]} />
            <meshStandardMaterial color="#e6e9ef" roughness={0.7} />
          </mesh>
          {[-9, -6, -3, 0, 3, 6, 9].map((lx) => (
            <mesh key={lx} position={[lx, 2.2, -5.2]} castShadow>
              <boxGeometry args={[1.6, 4.4, 1.1]} />
              <meshStandardMaterial color="#3b6fd8" roughness={0.45} />
            </mesh>
          ))}
        </group>
      )}

      {world === "interior" && (
        <group>
          <mesh position={[0, 4.5, -8]} receiveShadow>
            <boxGeometry args={[20, 9, 0.4]} />
            <meshStandardMaterial color="#f2eadc" roughness={0.75} />
          </mesh>
          <mesh position={[0, 1.4, -1.5]} castShadow>
            <boxGeometry args={[5.5, 0.25, 3.2]} />
            <meshStandardMaterial color="#5c3921" roughness={0.6} />
          </mesh>
        </group>
      )}
    </>
  );
};

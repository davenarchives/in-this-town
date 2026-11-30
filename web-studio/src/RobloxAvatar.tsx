import React, { useMemo } from "react";
import * as THREE from "three";

export interface AvatarSpec {
  id: string;
  skin: string;
  shirt: string;
  pants: string;
  hair?: string;
  scale?: number;
}

export interface AvatarPose {
  x: number;
  y?: number;
  z: number;
  headingDeg?: number;
  walking?: boolean;
  walkPhase?: number;
  emotion?: string;
  armRaise?: number;
}

const EMOTION_EMOJI_FALLBACK: Record<string, [string, string]> = {
  neutral: ["•  •", "—"],
  happy: ["^  ^", "◡"],
  laugh: [">  <", "D"],
  shock: ["O  O", "O"],
  angry: ["\\  /", "⌒"],
  sad: ["•  •", "︵"],
  cry: ["T  T", "︵"],
  scared: ["O  O", "﹏"],
  smug: ["-  -", "︶"],
  think: ["•  •", "～"],
};

function makeFaceTexture(skin: string, emotion: string): THREE.CanvasTexture {
  const canvas = document.createElement("canvas");
  canvas.width = 256;
  canvas.height = 256;
  const ctx = canvas.getContext("2d")!;
  ctx.fillStyle = skin;
  ctx.fillRect(0, 0, 256, 256);

  const [eyes, mouth] = EMOTION_EMOJI_FALLBACK[emotion] || EMOTION_EMOJI_FALLBACK.neutral;
  ctx.fillStyle = "#111318";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.font = "bold 56px sans-serif";
  ctx.fillText(eyes, 128, 102);
  ctx.font = "bold 48px sans-serif";
  ctx.fillText(mouth, 128, 174);

  if (emotion === "cry") {
    ctx.fillStyle = "#38bdf8";
    ctx.fillRect(72, 124, 14, 48);
    ctx.fillRect(170, 124, 14, 48);
  }
  const tex = new THREE.CanvasTexture(canvas);
  tex.needsUpdate = true;
  return tex;
}

export const RobloxAvatar: React.FC<{ spec: AvatarSpec; pose: AvatarPose }> = ({ spec, pose }) => {
  const s = spec.scale ?? 1;
  const phase = pose.walkPhase ?? 0;
  const swing = pose.walking ? Math.sin(phase) * 0.65 : 0;
  const bob = pose.walking ? Math.abs(Math.sin(phase)) * 0.12 : 0;
  const armRaise = pose.armRaise ?? 0;
  const emotion = pose.emotion || "neutral";

  const faceTex = useMemo(() => makeFaceTexture(spec.skin, emotion), [spec.skin, emotion]);

  return (
    <group
      position={[pose.x, (pose.y ?? 0) + bob, pose.z]}
      rotation={[0, ((pose.headingDeg ?? 0) * Math.PI) / 180, 0]}
      scale={[s, s, s]}
    >
      {/* Left & Right Legs (pivot at hip) */}
      <group position={[-0.36, 1.5, 0]} rotation={[swing, 0, 0]}>
        <mesh position={[0, -0.75, 0]} castShadow>
          <boxGeometry args={[0.68, 1.5, 0.72]} />
          <meshStandardMaterial color={spec.pants} roughness={0.6} />
        </mesh>
      </group>
      <group position={[0.36, 1.5, 0]} rotation={[-swing, 0, 0]}>
        <mesh position={[0, -0.75, 0]} castShadow>
          <boxGeometry args={[0.68, 1.5, 0.72]} />
          <meshStandardMaterial color={spec.pants} roughness={0.6} />
        </mesh>
      </group>

      {/* Torso */}
      <mesh position={[0, 2.35, 0]} castShadow>
        <boxGeometry args={[1.45, 1.7, 0.78]} />
        <meshStandardMaterial color={spec.shirt} roughness={0.55} />
      </mesh>

      {/* Left & Right Arms (opposite leg swing + gesture raise) */}
      <group position={[-1.08, 3.05, 0]} rotation={[-swing * 0.85 - armRaise, 0, 0.08]}>
        <mesh position={[0, -0.68, 0]} castShadow>
          <boxGeometry args={[0.64, 1.55, 0.68]} />
          <meshStandardMaterial color={spec.shirt} roughness={0.55} />
        </mesh>
        <mesh position={[0, -1.42, 0]} castShadow>
          <boxGeometry args={[0.64, 0.36, 0.68]} />
          <meshStandardMaterial color={spec.skin} roughness={0.5} />
        </mesh>
      </group>
      <group position={[1.08, 3.05, 0]} rotation={[swing * 0.85 - armRaise, 0, -0.08]}>
        <mesh position={[0, -0.68, 0]} castShadow>
          <boxGeometry args={[0.64, 1.55, 0.68]} />
          <meshStandardMaterial color={spec.shirt} roughness={0.55} />
        </mesh>
        <mesh position={[0, -1.42, 0]} castShadow>
          <boxGeometry args={[0.64, 0.36, 0.68]} />
          <meshStandardMaterial color={spec.skin} roughness={0.5} />
        </mesh>
      </group>

      {/* Head with live emotion face */}
      <group position={[0, 3.82, 0]}>
        <mesh castShadow>
          <boxGeometry args={[1.15, 1.15, 1.15]} />
          <meshStandardMaterial attach="material-0" color={spec.skin} roughness={0.48} />
          <meshStandardMaterial attach="material-1" color={spec.skin} roughness={0.48} />
          <meshStandardMaterial attach="material-2" color={spec.skin} roughness={0.48} />
          <meshStandardMaterial attach="material-3" color={spec.skin} roughness={0.48} />
          <meshStandardMaterial attach="material-4" map={faceTex} roughness={0.45} />
          <meshStandardMaterial attach="material-5" color={spec.skin} roughness={0.48} />
        </mesh>
        {spec.hair && (
          <mesh position={[0, 0.42, -0.08]} castShadow>
            <boxGeometry args={[1.26, 0.46, 1.24]} />
            <meshStandardMaterial color={spec.hair} roughness={0.7} />
          </mesh>
        )}
      </group>
    </group>
  );
};

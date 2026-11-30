import React from "react";
import { AbsoluteFill, Audio, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { AvatarSpec, RobloxAvatar } from "./RobloxAvatar";
import { TimeMood, WorldKind, WorldSets } from "./WorldSets";

export interface ShotSpec {
  startSec: number;
  endSec: number;
  mood: TimeMood;
  world: WorldKind;
  camPos: [number, number, number];
  camLookAt: [number, number, number];
  actors: Record<
    string,
    {
      from: [number, number];
      to: [number, number];
      headingDeg?: number;
      emotion?: string;
      armRaise?: number;
    }
  >;
}

export interface CaptionWord {
  word: string;
  startSec: number;
  endSec: number;
}

export interface StoryData {
  title: string;
  fps?: number;
  durationSec: number;
  audioSrc?: string;
  cast: AvatarSpec[];
  shots: ShotSpec[];
  captions?: CaptionWord[];
}

export const StoryComposition: React.FC<{ story: StoryData }> = ({ story }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / fps;

  const shot =
    story.shots.find((s) => t >= s.startSec && t < s.endSec) ||
    story.shots[story.shots.length - 1];

  const shotProgress = Math.min(
    1,
    Math.max(0, (t - shot.startSec) / Math.max(0.001, shot.endSec - shot.startSec))
  );

  const activeWord = (story.captions || []).find((c) => t >= c.startSec && t <= c.endSec);
  const popScale = activeWord
    ? interpolate(t - activeWord.startSec, [0, 0.06], [0.75, 1.05], { extrapolateRight: "clamp" })
    : 1;

  return (
    <AbsoluteFill style={{ backgroundColor: "#0b0b0f" }}>
      {story.audioSrc && <Audio src={story.audioSrc} />}

      <ThreeCanvas
        width={width}
        height={height}
        shadows
        camera={{ position: shot.camPos, fov: 42, near: 0.1, far: 250 }}
        onCreated={({ camera }) => camera.lookAt(...shot.camLookAt)}
      >
        <WorldSets mood={shot.mood} world={shot.world} />
        {story.cast.map((spec) => {
          const a = shot.actors[spec.id];
          if (!a) return null;
          const x = a.from[0] + (a.to[0] - a.from[0]) * shotProgress;
          const z = a.from[1] + (a.to[1] - a.from[1]) * shotProgress;
          const dist = Math.hypot(a.to[0] - a.from[0], a.to[1] - a.from[1]);
          const walking = dist > 0.25 && shotProgress < 0.98;
          return (
            <RobloxAvatar
              key={spec.id}
              spec={spec}
              pose={{
                x,
                z,
                headingDeg: a.headingDeg ?? 0,
                walking,
                walkPhase: t * 8.5,
                emotion: a.emotion || "neutral",
                armRaise: a.armRaise || 0,
              }}
            />
          );
        })}
      </ThreeCanvas>

      {/* 1-Word Pop Captions */}
      {activeWord && (
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            bottom: 340,
            display: "flex",
            justifyContent: "center",
            pointerEvents: "none",
          }}
        >
          <span
            style={{
              fontFamily: "Arial Black, Impact, sans-serif",
              fontSize: 92,
              fontWeight: 900,
              color: "#ffffff",
              textTransform: "uppercase",
              WebkitTextStroke: "10px #000000",
              paintOrder: "stroke fill",
              textShadow: "0 8px 22px rgba(0,0,0,0.65)",
              transform: `scale(${popScale})`,
            }}
          >
            {activeWord.word}
          </span>
        </div>
      )}
    </AbsoluteFill>
  );
};

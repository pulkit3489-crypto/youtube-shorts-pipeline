type ScriptedSceneDetailsProps = {
  t: number;
  background?: {
    description?: string;
    style?: string;
    architecture_and_landmarks?: string[];
    depth_layers_and_details?: string[];
    environmental_motion?: string[];
    dominant_colors?: string[];
  };
  objects?: Array<{ name?: string; asset_type?: string; shape_and_details?: string; scale_and_position?: string }>;
  characters?: Array<{ name_or_role?: string; appearance_and_proportions?: string; clothing_and_colors?: string; pose_and_expression?: string }>;
};

/** Additive, script-triggered scene dressing. Every animation is deterministic by video time. */
export const ScriptedSceneDetails: React.FC<ScriptedSceneDetailsProps> = ({ t, background, objects = [], characters = [] }) => {
  const text = [
    background?.description, background?.style,
    ...(background?.architecture_and_landmarks ?? []),
    ...(background?.depth_layers_and_details ?? []),
    ...(background?.environmental_motion ?? []),
    ...objects.flatMap((o) => [o.name, o.asset_type, o.shape_and_details]),
    ...characters.flatMap((c) => [c.name_or_role, c.appearance_and_proportions, c.clothing_and_colors]),
  ].filter(Boolean).join(' ').toLowerCase();
  const colors = (background?.dominant_colors ?? []).filter((c) => /^#[0-9a-f]{6}$/i.test(c));
  const winter = /snow|snowy|snowfall|snowflake|arctic|winter|ice-covered|frost/.test(text);
  const park = /park|garden|green space|public square|playground/.test(text);
  const bench = /bench|park bench/.test(text) || (park && /sitting|resting|waiting/.test(text));
  const nurse = /nurse|medic|medical staff|paramedic/.test(text);
  const snowColor = colors.find((c) => /snow|ice|winter|arctic/.test(text)) ?? '#EAF4FA';
  return (
    <group>
      {winter ? (
        <group>
          {/* Snow banks frame the set without covering the main action. */}
          {[-1, 1].map((side) => (
            <mesh key={'snowbank-' + side} position={[side * 4.1, 0.11, -4.8]} scale={[1.8, 0.22, 1.0]} receiveShadow>
              <sphereGeometry args={[1, 18, 10]} />
              <meshStandardMaterial color={snowColor} roughness={0.96} />
            </mesh>
          ))}
          {Array.from({ length: 54 }, (_, i) => {
            const x = Math.sin(i * 17.13) * 6.2;
            const z = -10 + ((i * 7) % 15);
            const y = 1.1 + ((i * 13) % 42) / 10;
            const fall = (t * (0.55 + (i % 5) * 0.08) + i * 0.37) % 5.4;
            return (
              <mesh key={'snowfall-' + i} position={[x + Math.sin(t * 0.35 + i) * 0.12, Math.max(0.18, y - fall), z]}>
                <sphereGeometry args={[0.018 + (i % 3) * 0.008, 6, 5]} />
                <meshBasicMaterial color="#FFFFFF" transparent opacity={0.72} depthWrite={false} />
              </mesh>
            );
          })}
          {[-1, 1].map((side) => (
            <mesh key={'snow-cap-' + side} position={[side * 4.1, 0.27, -4.8]} scale={[1.78, 0.13, 0.98]}>
              <sphereGeometry args={[1, 18, 10]} />
              <meshStandardMaterial color="#FFFFFF" roughness={0.9} />
            </mesh>
          ))}
        </group>
      ) : null}
      {bench ? (
        <group position={[-2.0, 0, -2.8]} rotation={[0, 0.16, 0]}>
          {/* Recognisable wooden park bench with backrest, seat slats and metal legs. */}
          {[-0.28, -0.12, 0.04, 0.20].map((y, i) => (
            <mesh key={'bench-back-' + i} position={[0, 0.92 + y, -0.25]} castShadow>
              <boxGeometry args={[1.85, 0.11, 0.075]} />
              <meshStandardMaterial color={i % 2 ? '#805331' : '#A16B3D'} roughness={0.82} />
            </mesh>
          ))}
          {[-0.25, -0.08, 0.09, 0.26].map((z, i) => (
            <mesh key={'bench-seat-' + i} position={[0, 0.52, z]} castShadow receiveShadow>
              <boxGeometry args={[1.85, 0.09, 0.13]} />
              <meshStandardMaterial color={i % 2 ? '#8A5A34' : '#B17A48'} roughness={0.82} />
            </mesh>
          ))}
          {[-0.72, 0.72].map((x) => (
            <group key={'bench-leg-' + x} position={[x, 0.28, 0]}>
              <mesh position={[0, 0.16, 0]} castShadow><boxGeometry args={[0.09, 0.55, 0.62]} /><meshStandardMaterial color="#424B55" metalness={0.58} roughness={0.5} /></mesh>
              <mesh position={[0, 0.63, -0.25]} castShadow><boxGeometry args={[0.09, 0.94, 0.08]} /><meshStandardMaterial color="#424B55" metalness={0.58} roughness={0.5} /></mesh>
            </group>
          ))}
        </group>
      ) : null}
      {nurse ? (
        <group position={[2.65, 0, -6.1]} scale={0.82}>
          {/* Small background medic silhouette; deliberately kept behind the hero. */}
          <mesh position={[0, 1.05, 0]} castShadow><capsuleGeometry args={[0.25, 0.78, 5, 10]} /><meshStandardMaterial color="#F2F4F5" roughness={0.82} /></mesh>
          <mesh position={[0, 1.12, 0.255]}><boxGeometry args={[0.09, 0.12, 0.018]} /><meshBasicMaterial color="#D94343" /></mesh>
          <mesh position={[0, 1.12, 0.268]}><boxGeometry args={[0.22, 0.045, 0.018]} /><meshBasicMaterial color="#D94343" /></mesh>
          <mesh position={[0, 1.83, 0]} castShadow><sphereGeometry args={[0.27, 18, 14]} /><meshStandardMaterial color="#C98F70" roughness={0.8} /></mesh>
          <mesh position={[0, 2.08, 0]} castShadow><cylinderGeometry args={[0.29, 0.29, 0.12, 18]} /><meshStandardMaterial color="#F6F7F8" roughness={0.72} /></mesh>
          <mesh position={[0, 2.16, 0]}><boxGeometry args={[0.13, 0.035, 0.035]} /><meshBasicMaterial color="#D94343" /></mesh>
          <mesh position={[0, 0.38, 0]}><capsuleGeometry args={[0.075, 0.55, 4, 8]} /><meshStandardMaterial color="#283B50" roughness={0.9} /></mesh>
          {[-0.12, 0.12].map((x) => <mesh key={x} position={[x, 0.12, 0]}><boxGeometry args={[0.11, 0.12, 0.2]} /><meshStandardMaterial color="#202832" roughness={0.9} /></mesh>)}
        </group>
      ) : null}
    </group>
  );
};


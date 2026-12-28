import { getInputProps } from 'remotion';
import { camAt, shotNo, type V3 } from './cues';

export type AssetSpecifications = {
  background?: {
    description?: string;
    dominant_colors?: string[];
    style?: string;
    materials_and_textures?: string[];
    lighting?: string;
    depth_layers_and_details?: string[];
    architecture_and_landmarks?: string[];
    environmental_motion?: string[];
  };
  characters?: Array<{
    asset_id?: string;
    name_or_role?: string;
    appearance_and_proportions?: string;
    clothing_and_colors?: string;
    style?: string;
    surface_texture?: string;
    pose_and_expression?: string;
    screen_position?: string;
    rig_and_animation?: string;
  }>;
  objects?: Array<{
    asset_id?: string;
    name?: string;
    asset_type?: string;
    shape_and_details?: string;
    geometry_and_construction?: string;
    colors?: string[];
    style?: string;
    materials_and_textures?: string[];
    surface_microdetail?: string;
    wear_and_damage?: string;
    optics_and_reflections?: string;
    interaction_mechanics?: string;
    scale_and_position?: string;
    condition_or_motion?: string;
    animation?: string;
  }>;
};

export type ShotAnimation = {
  beats?: Array<{
    time?: string;
    subject_asset_id?: string;
    start_pose?: string;
    end_pose?: string;
    movement?: string;
    duration_and_easing?: string;
    secondary_motion?: string;
    physics_and_contact?: string;
    camera_sync?: string;
    sound_cue?: string;
  }>;
};

type EpisodeInput = { shots?: Array<{ camera?: string; asset_specifications?: AssetSpecifications; animation?: ShotAnimation; asset_count?: number }> };

export const getShotAnimation = (t: number): ShotAnimation | undefined => {
  const props = getInputProps() as EpisodeInput;
  const shots = Array.isArray(props.shots) ? props.shots : [];
  const index = shotNo(t) - 1;
  return index >= 0 && index < shots.length ? shots[index]?.animation : undefined;
};

export const getShotAssetSpecifications = (t: number): AssetSpecifications | undefined => {
  const props = getInputProps() as EpisodeInput;
  const shots = Array.isArray(props.shots) ? props.shots : [];
  const index = shotNo(t) - 1;
  return index >= 0 && index < shots.length ? shots[index]?.asset_specifications : undefined;
};

const assetText = (spec?: AssetSpecifications) =>
  (spec?.objects ?? []).flatMap((o) => [o.name, o.shape_and_details, ...(o.materials_and_textures ?? [])])
    .filter(Boolean).join(' ').toLowerCase();

export const inferHeroPropFromAssets = (spec?: AssetSpecifications): string | undefined => {
  const text = assetText(spec);
  const rules: Array<[RegExp, string]> = [
    [/golf.?ball|dimpled ball/, 'dented_golf_ball'],
    [/f1|formula.?1|skid plank|wooden plank/, 'wooden_f1_plank'],
    [/anchor|chain|mooring/, 'heavy_anchor_chain'],
    [/aircraft window|plane window|round window/, 'round_plane_window'],
    [/damper|counterweight|pendulum/, 'tuned_mass_damper'],
    [/pocket watch|clockwork|watch face/, 'brass_pocket_watch'],
    [/rumble strip/, 'rumble_strip_block'],
    [/wing rib|winglet|airfoil/, 'aircraft_wing_rib'],
    [/lighthouse|spiral paint/, 'striped_lighthouse_model'],
    [/spiral stair|stair wedge/, 'stone_stair_wedge'],
    [/ground pin|earth pin|electrical plug/, 'earth_pin_plug'],
    [/ship bow|bulbous bow|hull/, 'ship_bulbous_bow'],
    [/train wheel|coned wheel|rail wheel/, 'train_coned_wheel'],
    [/bridge gap|expansion joint|bridge comb/, 'bridge_expansion_comb'],
    [/crinkle.?crankle|wavy brick wall/, 'wavy_brick_wall'],
    [/beam|girder|pipeline|pipe/, 'generic_beam'],
    [/wheel|bearing|rotor/, 'generic_wheel'],
    [/tower|skyscraper|chimney/, 'generic_tower'],
  ];
  return rules.find(([pattern]) => pattern.test(text))?.[1];
};

export const inferGroundStyleFromAssets = (spec?: AssetSpecifications): string | undefined => {
  const text = [
    spec?.background?.description,
    spec?.background?.style,
    ...(spec?.background?.materials_and_textures ?? []),
  ].filter(Boolean).join(' ').toLowerCase();
  if (/runway|airport|tarmac/.test(text)) return 'runway';
  if (/harbor|dock|pier|shipyard/.test(text)) return 'dock';
  if (/race track|highway|asphalt|road/.test(text)) return 'asphalt';
  if (/cobble|castle|stone street/.test(text)) return 'cobble';
  if (/plaza|concrete square|city square/.test(text)) return 'plaza';
  if (/brick street|town street|village street/.test(text)) return 'street';
  if (/grass|fairway|field|lawn/.test(text)) return 'fairway';
  return undefined;
};

export const getBackdropGradientColors = (spec?: AssetSpecifications): [string, string, string] | undefined => {
  const colors = (spec?.background?.dominant_colors ?? [])
    .map((value) => value.trim())
    .filter((value) => /^#[0-9a-f]{6}$/i.test(value));
  if (colors.length === 0) return undefined;
  return [colors[0], colors[1] ?? colors[0], colors[2] ?? colors[1] ?? colors[0]];
};


export const inferBackdropModeFromAssets = (
  spec?: AssetSpecifications,
  fallback = 'town',
): string => {
  const text = [
    spec?.background?.description,
    spec?.background?.style,
    ...(spec?.background?.architecture_and_landmarks ?? []),
    ...(spec?.background?.depth_layers_and_details ?? []),
  ].filter(Boolean).join(' ').toLowerCase();
  const rules: Array<[RegExp, string]> = [
    [/harbor|harbour|dock|pier|shipyard|coast|marina/, 'harbor'],
    [/forest|woodland|dense trees|pine grove|jungle|orchard|parkland/, 'forest'],
    [/airport|airfield|runway|hangar|terminal|aircraft/, 'airport'],
    [/castle|medieval|fortress|stone keep/, 'castle'],
    [/race track|racetrack|circuit|grand prix|pit lane/, 'track'],
    [/highway|motorway|expressway|overpass|road bridge/, 'highway'],
    [/school|classroom|office|shop|store|restaurant|cafe|library|theater|theatre|cinema|station|factory|warehouse|building|street|market|hospital|hallway|platform|skyscraper|city centre|city center|downtown|urban skyline|tower district/, 'city'],
    [/village|town square|suburban street|residential street|market street/, 'town'],
  ];
  return rules.find(([pattern]) => pattern.test(text))?.[1] ?? fallback;
};


export const getShotCameraDirective = (t: number): string => {
  const props = getInputProps() as EpisodeInput;
  const shots = Array.isArray(props.shots) ? props.shots : [];
  const index = shotNo(t) - 1;
  return index >= 0 && index < shots.length ? String(shots[index]?.camera ?? '').toLowerCase() : '';
};

export const cameraAt = (t: number) => {
  const base = camAt(t);
  const directive = getShotCameraDirective(t);
  if (!directive) return base;
  const p: V3 = [...base.p];
  const l: V3 = [...base.l];
  const dx = p[0] - l[0];
  const dy = p[1] - l[1];
  const dz = p[2] - l[2];
  const distance = Math.max(1.2, Math.hypot(dx, dy, dz));
  let f = base.f;
  let r = base.r;

  // Camera language from the generated shot is now translated into an actual camera rig.
  // Keep overhead shots oblique enough to retain character faces and environmental depth.
  if (/bird.?s.?eye|overhead|top.?down/.test(directive)) {
    p[0] = l[0] + dx * 0.45;
    p[1] = l[1] + distance * 0.82;
    p[2] = l[2] + dz * 0.38;
    f = Math.max(f, 48);
  } else if (/worm.?s.?eye|low.?angle|floor.?level/.test(directive)) {
    p[0] = l[0] + dx * 0.82;
    p[1] = Math.max(0.28, l[1] + 0.48);
    p[2] = l[2] + dz * 0.96;
    f = Math.min(f, 43);
  } else if (/left profile|left side|camera.?left|profile|side.?on/.test(directive)) {
    const side = /left/.test(directive) ? -1 : 1;
    p[0] = l[0] + side * distance * 0.82;
    p[1] = l[1] + distance * 0.2;
    p[2] = l[2] + distance * 0.25;
  } else if (/rear|behind the character|three.?quarter rear|over.?the.?shoulder/.test(directive)) {
    p[0] = l[0] + dx * 0.22;
    p[1] = l[1] + Math.max(1.25, distance * 0.24);
    p[2] = l[2] + distance * 0.88;
  } else if (/macro|extreme close.?up|close.?up|insert|detail shot/.test(directive)) {
    p[0] = l[0] + dx * 0.48;
    p[1] = l[1] + dy * 0.48;
    p[2] = l[2] + dz * 0.48;
    f = Math.max(27, f * 0.82);
  } else if (/extreme wide|establishing|wide shot/.test(directive)) {
    p[0] = l[0] + dx * 1.22;
    p[1] = l[1] + dy * 1.14;
    p[2] = l[2] + dz * 1.22;
    f = Math.min(58, f + 6);
  }
  if (/dutch|tilt(ed)? angle/.test(directive)) {
    r += /tilt left|dutch left/.test(directive) ? -0.075 : 0.075;
  }
  return { ...base, p, l, f, r };
};

import { getInputProps } from 'remotion';
import { shotNo } from './cues';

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

const toStringList = (v: unknown): string[] =>
  Array.isArray(v)
    ? v.map((x) => (typeof x === 'string' ? x : String(x ?? ''))).filter(Boolean)
    : typeof v === 'string' && v.trim()
      ? [v.trim()]
      : [];

const assetText = (spec?: AssetSpecifications) =>
  (Array.isArray(spec?.objects) ? spec.objects : []).flatMap((o) => [o?.name, o?.shape_and_details, ...toStringList(o?.materials_and_textures)])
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
    ...toStringList(spec?.background?.materials_and_textures),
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
  const colors = toStringList(spec?.background?.dominant_colors)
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
    ...toStringList(spec?.background?.architecture_and_landmarks),
    ...toStringList(spec?.background?.depth_layers_and_details),
  ].filter(Boolean).join(' ').toLowerCase();
  const rules: Array<[RegExp, string]> = [
    [/harbor|harbour|dock|pier|shipyard|coast|marina/, 'harbor'],
    [/\\bpark\\b|public garden|botanical garden|playground|green space/, 'park'],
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



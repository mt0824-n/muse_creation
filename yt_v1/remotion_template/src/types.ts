export type WordCue = {
  line_id: string;
  scene: string;
  role: string;
  word: string;
  start_s: number;
  end_s: number;
};

export type LineTiming = {
  id: string;
  scene: string;
  role: string;
  text: string;
  lead_s: number;
  gap_after_s: number;
  start_s: number;
  speech_start_s: number;
  speech_end_s: number;
  end_s: number;
  duration_s: number;
};

export type SceneRange = {
  start_s: number;
  end_s: number;
};

export type ShowcaseManifest = {
  fps: number;
  width: number;
  height: number;
  total_s: number;
  total_frames: number;
  product_slam_s: number;
  google_type_start_s: number;
  google_type_step_s: number;
  google_search_click_s: number;
  google_ai_card_s: number;
  scenes: Record<"hook" | "mcnibble" | "google" | "huss" | "punch", SceneRange>;
  lines: LineTiming[];
  words: WordCue[];
  mute_windows: { start_s: number; end_s: number }[];
};

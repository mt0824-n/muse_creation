export type FullWord = {
  segment_id: string;
  part_index: number;
  sentence_index: number;
  role: string;
  word: string;
  start_s: number;
  end_s: number;
};

export type FullSentence = {
  part_index: number;
  sentence_index: number;
  role: string;
  text: string;
  start_s: number;
  end_s: number;
};

export type FullPart = {
  part_index: number;
  start_s: number;
  end_s: number;
  duration_s: number;
};

export type FullSegment = {
  id: string;
  chapter: string;
  rank_label: string;
  title: string;
  subtitle: string;
  date_tag: string;
  accent: string;
  accent_alt: string;
  mood: string;
  start_s: number;
  end_s: number;
  duration_s: number;
  parts: FullPart[];
  sentences: FullSentence[];
  finale?: {
    cut_f: number;
    cut_s: number;
    total_outro_frames: number;
    total_outro_s: number;
    new_total_frames: number;
    new_total_s: number;
    p1_end_s: number;
    score_start_s: number;
    t_b1_s: number;
    t_b1_end_s: number;
    t_b2_s: number;
    t_b2_end_s: number;
    t_b3_s: number;
    t_b3_end_s: number;
  };
};

export type FullManifest = {
  fps: number;
  width: number;
  height: number;
  total_s: number;
  total_frames: number;
  segments: FullSegment[];
  words: FullWord[];
  mute_windows: { start_s: number; end_s: number }[];
  chapters: string[];
};

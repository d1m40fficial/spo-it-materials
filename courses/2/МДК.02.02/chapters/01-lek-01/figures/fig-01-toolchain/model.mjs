// Truth model for fig-01-toolchain (МДК.02.02, Лекция 1, Fig 1).
//
// A changeset rides the development line through four gates: правка, версия,
// сборка, проверка. A positive check sends it to the release tray; a failed
// check sends it to the rework chute. The wheel and pointer show the stage,
// the counter shows how many changes reached the check, and the readout also
// counts the released changes.
//
// Three changes make one batch: release, rework, release. Every number the
// figure and the chapter show is computed here.

export const STAGES = ["правка", "версия", "сборка", "проверка", "выпуск"];

export const BEATS_PER_APPLICATION = 6;
export const BEAT_NAMES = ["загрузка", "правка", "версия", "сборка", "проверка", "выпуск"];

export const APPLICATIONS = [
  { id: "И-1", decision: "выпуск", slot: 0 },
  { id: "И-2", decision: "доработка", slot: 0 },
  { id: "И-3", decision: "выпуск", slot: 1 },
];

export const LAST = APPLICATIONS.length * BEATS_PER_APPLICATION - 1;

export function appAt(beat) {
  return Math.max(0, Math.min(APPLICATIONS.length - 1, Math.floor(beat / BEATS_PER_APPLICATION)));
}

export function beatInApp(beat) {
  return beat - appAt(beat) * BEATS_PER_APPLICATION;
}

// The tile's progress along its five stops: 0 is the first gate, 3 is the
// check, 4 is the release tray or the rework chute.
export function docProgress(app, beat) {
  return Math.max(0, Math.min(4, beat - app * BEATS_PER_APPLICATION - 1));
}

export function stageAt(beat) {
  const b = beatInApp(beat);
  if (b <= 1) return "правка";
  if (b === 2) return "версия";
  if (b === 3) return "сборка";
  if (b === 4) return "проверка";
  return APPLICATIONS[appAt(beat)].decision === "выпуск" ? "выпуск" : "доработка";
}

// A change counts as checked once its tile has reached the check gate.
export function testedAt(beat) {
  let count = 0;
  for (let i = 0; i < APPLICATIONS.length; i++) {
    if (beat - i * BEATS_PER_APPLICATION - 1 >= 4) count += 1;
  }
  return count;
}

// A change is released only when the check passed and the tile left the line.
export function releasedAt(beat) {
  let count = 0;
  for (let i = 0; i < APPLICATIONS.length; i++) {
    if (APPLICATIONS[i].decision !== "выпуск") continue;
    if (beat - i * BEATS_PER_APPLICATION - 1 >= 5) count += 1;
  }
  return count;
}

export function readout(beat) {
  return `этап: ${stageAt(beat)} · проверено ${testedAt(beat)} · выпущено ${releasedAt(beat)}`;
}

export const initial = {
  beat: 0,
  text: readout(0),
};

export const summary = {
  changes: APPLICATIONS.length,
  released: APPLICATIONS.filter((a) => a.decision === "выпуск").length,
  rework: APPLICATIONS.filter((a) => a.decision === "доработка").length,
};

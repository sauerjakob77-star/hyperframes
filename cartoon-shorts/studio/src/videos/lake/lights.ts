// Light presets: day and golden from the skill, plus a lamp-lit look for the salt mine.
import { LIGHTS as BASE, LOOK as BASE_LOOK, LightPreset, WorldLook } from "../bridge/lights";

export type Light = "day" | "golden" | "mine";
export const LIGHTS: Record<Light, LightPreset> = {
  ...BASE,
  mine: {
    ...BASE.day,
    az: 150,
    el: 35,
    lit: [1.25, 1.02, 0.78],
    shade: [0.62, 0.52, 0.62],
    lift: [0.03, 0.03, 0.07],
    charTint: [1, 0.9, 0.78],
    fog: "#3a3560",
    fogNear: 22,
    fogFar: 110,
  },
};
export const LOOK: Record<Light, WorldLook> = {
  ...BASE_LOOK,
  mine: {
    ...BASE_LOOK.day,
    water: { ...BASE_LOOK.day.water, near: "#1f8fa8", mid: "#176a92", far: "#184a78" },
  },
};

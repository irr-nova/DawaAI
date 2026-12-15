
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { describe, it, expect } from "vitest";

import { createVisualPlan } from "../services/visualMapper.js";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const projectRoot = path.resolve(__dirname, "../..");

const prescription = {
  prescription_id: "rx_001",
  verification_status: "approved",
  medicines: [
    {
      medicine_id: "med_001",
      time_slots: ["morning", "night"],
      food_instruction: "after_food",
    },
  ],
};

describe("Visual Mapper", () => {
  const plan = createVisualPlan(prescription);

  it("generates a visual plan for an approved prescription", () => {
    expect(plan.verification_status).toBe("approved");
    expect(plan.prescription_id).toBe("rx_001");
    expect(plan.medicines).toHaveLength(1);
  });

  it("maps morning and night to the correct icons", () => {
    expect(plan.medicines[0].time_slots[0].icon)
      .toBe("assets/icons/time/sunrise.svg");

    expect(plan.medicines[0].time_slots[1].icon)
      .toBe("assets/icons/time/moon.svg");
  });

  it("uses the correct food instruction enum", () => {
    expect(plan.medicines[0].food_visual).toBe("after_food");
  });

  it("does not guess dosage quantity or unit", () => {
    expect(plan.medicines[0].dosage_visual.quantity).toBeNull();
    expect(plan.medicines[0].dosage_visual.unit).toBeNull();
  });

  it("uses the unknown dosage icon", () => {
    expect(plan.medicines[0].dosage_visual.icon)
      .toBe("assets/icons/dosage/dosage-unknown.svg");
  });

  it("rejects pending prescriptions", () => {
    expect(() =>
      createVisualPlan({
        ...prescription,
        verification_status: "pending",
      })
    ).toThrow(/approved prescription/);
  });

  it("rejects a missing prescription ID", () => {
    expect(() =>
      createVisualPlan({
        ...prescription,
        prescription_id: "",
      })
    ).toThrow(/Prescription ID is missing/);
  });

  it("rejects a missing medicine ID", () => {
    expect(() =>
      createVisualPlan({
        ...prescription,
        medicines: [{ medicine_id: "" }],
      })
    ).toThrow(/Medicine ID is missing/);
  });

  it("uses a fallback icon for invalid time slots", () => {
    const result = createVisualPlan({
      ...prescription,
      medicines: [
        {
          medicine_id: "med_002",
          time_slots: ["unknown"],
          food_instruction: "after_food",
        },
      ],
    });

    expect(result.medicines[0].time_slots[0].icon)
      .toBe("assets/icons/time/clock.svg");
  });

  it("uses unclear for unknown food instructions", () => {
    const result = createVisualPlan({
      ...prescription,
      medicines: [
        {
          medicine_id: "med_003",
          time_slots: [],
          food_instruction: "unknown_food",
        },
      ],
    });

    expect(result.medicines[0].food_visual).toBe("unclear");
  });

  it("confirms that all referenced SVG assets exist", () => {
    const assetPaths = [
      "assets/icons/medicine/generic-medicine.svg",
      "assets/icons/dosage/dosage-unknown.svg",
      "assets/icons/time/sunrise.svg",
      "assets/icons/time/moon.svg",
      "assets/icons/food/after-food.svg",
      "assets/icons/time/clock.svg",
    ];

    for (const asset of assetPaths) {
      expect(
        fs.existsSync(
          path.join(projectRoot, "visual-voice", asset)
        ),
        `Missing asset: ${asset}`
      ).toBe(true);
    }
  });
});

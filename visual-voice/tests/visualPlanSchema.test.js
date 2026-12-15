
import { describe, it, expect } from "vitest";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import Ajv2020 from "ajv/dist/2020.js";
import addFormats from "ajv-formats";
import { createVisualPlan } from "../services/visualMapper.js";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const projectRoot = path.resolve(__dirname, "../..");

const schemaPath = path.join(
  projectRoot,
  "shared",
  "visual_plan_schema.json"
);

const schema = JSON.parse(
  fs.readFileSync(schemaPath, "utf-8")
);

const ajv = new Ajv2020({
  allErrors: true,
});

addFormats(ajv);

const validate = ajv.compile(schema);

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

const visualPlan = createVisualPlan(prescription);

describe("Visual Plan Schema", () => {
  it("generates a visual plan matching the shared JSON schema", () => {
    const isValid = validate(visualPlan);

    expect(
      isValid,
      JSON.stringify(validate.errors, null, 2)
    ).toBe(true);
  });

  it("does not expose internal audio text", () => {
    expect(
      visualPlan.medicines[0].audio_instruction.text
    ).toBeNull();
  });

  it("keeps dosage quantity unknown when not confirmed", () => {
    expect(
      visualPlan.medicines[0].dosage_visual.quantity
    ).toBeNull();
  });
});

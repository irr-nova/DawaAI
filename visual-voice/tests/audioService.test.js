
import { describe, it, expect } from "vitest";
import { generateAudio } from "../services/audioService.js";

describe("Audio Service", () => {
  it("rejects a missing prescription ID", async () => {
    await expect(
      generateAudio({
        medicineId: "med_001",
        text: "Take one tablet.",
      })
    ).rejects.toThrow("Prescription ID is required");
  });

  it("rejects a missing medicine ID", async () => {
    await expect(
      generateAudio({
        prescriptionId: "rx_001",
        text: "Take one tablet.",
      })
    ).rejects.toThrow("Medicine ID is required");
  });

  it("rejects an unsupported language", async () => {
    await expect(
      generateAudio({
        prescriptionId: "rx_001",
        medicineId: "med_001",
        language: "fr",
        text: "Take one tablet.",
      })
    ).rejects.toThrow("Unsupported audio language");
  });

  it("rejects an empty spoken instruction", async () => {
    await expect(
      generateAudio({
        prescriptionId: "rx_001",
        medicineId: "med_001",
        text: "   ",
      })
    ).rejects.toThrow("Reviewed spoken instruction is required");
  });
});

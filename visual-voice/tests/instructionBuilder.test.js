
import { describe, it, expect } from "vitest";
import { buildInstructionPayload } from "../utils/instructionBuilder.js";

const approvedPrescription = {
  prescription_id: "rx_test_001",
  verification_status: "approved",
  medicines: [
    {
      medicine_id: "med_001",
    },
  ],
};

describe("Instruction Builder", () => {
  it("prepares a valid reviewed instruction", () => {
    const result = buildInstructionPayload({
      prescription: approvedPrescription,
      medicineId: "med_001",
      language: "en",
      reviewedText: "Take the prescribed medicine.",
    });

    expect(result).toEqual({
      prescriptionId: "rx_test_001",
      medicineId: "med_001",
      language: "en",
      text: "Take the prescribed medicine.",
    });
  });

  it("rejects an unapproved prescription", () => {
    expect(() =>
      buildInstructionPayload({
        prescription: {
          ...approvedPrescription,
          verification_status: "pending",
        },
        medicineId: "med_001",
        reviewedText: "Take the medicine.",
      })
    ).toThrow("Only approved prescriptions are allowed");
  });

  it("rejects a medicine that does not belong to the prescription", () => {
    expect(() =>
      buildInstructionPayload({
        prescription: approvedPrescription,
        medicineId: "med_999",
        reviewedText: "Take the medicine.",
      })
    ).toThrow("Medicine does not belong");
  });

  it("rejects an unsupported language", () => {
    expect(() =>
      buildInstructionPayload({
        prescription: approvedPrescription,
        medicineId: "med_001",
        language: "fr",
        reviewedText: "Take the medicine.",
      })
    ).toThrow("Unsupported instruction language");
  });

  it("rejects an empty reviewed instruction", () => {
    expect(() =>
      buildInstructionPayload({
        prescription: approvedPrescription,
        medicineId: "med_001",
        reviewedText: "   ",
      })
    ).toThrow("Reviewed spoken instruction is required");
  });
});

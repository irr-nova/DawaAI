
const SUPPORTED_LANGUAGES = ["en", "hi", "ta", "mr"];

/**
 * Prepares an already-reviewed instruction for audio generation.
 * Does not create or infer medical instructions.
 */
export function buildInstructionPayload({
  prescription,
  medicineId,
  language = "en",
  reviewedText,
}) {
  if (!prescription) {
    throw new Error("Prescription data is required.");
  }

  if (prescription.verification_status !== "approved") {
    throw new Error("Only approved prescriptions are allowed.");
  }

  if (!prescription.prescription_id) {
    throw new Error("Prescription ID is required.");
  }

  if (!medicineId) {
    throw new Error("Medicine ID is required.");
  }

  if (!SUPPORTED_LANGUAGES.includes(language)) {
    throw new Error("Unsupported instruction language.");
  }

  if (!Array.isArray(prescription.medicines)) {
    throw new Error("Prescription medicines must be an array.");
  }

  const medicineExists = prescription.medicines.some(
    (medicine) => medicine.medicine_id === medicineId
  );

  if (!medicineExists) {
    throw new Error("Medicine does not belong to this prescription.");
  }

  if (typeof reviewedText !== "string" || !reviewedText.trim()) {
    throw new Error("Reviewed spoken instruction is required.");
  }

  return {
    prescriptionId: prescription.prescription_id,
    medicineId,
    language,
    text: reviewedText.trim(),
  };
}

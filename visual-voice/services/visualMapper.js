
const TIME_ICONS = {
  morning: "assets/icons/time/sunrise.svg",
  afternoon: "assets/icons/time/sun.svg",
  evening: "assets/icons/time/sunset.svg",
  night: "assets/icons/time/moon.svg",
  other: "assets/icons/time/clock.svg",
};

const GENERIC_MEDICINE_ICON =
  "assets/icons/medicine/generic-medicine.svg";

const DOSAGE_UNKNOWN_ICON =
  "assets/icons/dosage/dosage-unknown.svg";

const VALID_LANGUAGES = ["en", "hi", "ta", "mr"];

const VALID_FOOD_INSTRUCTIONS = [
  "before_food",
  "after_food",
  "with_food",
  "empty_stomach",
  "not_specified",
  "unclear",
];

/**
 * Converts an approved prescription into a text-free visual plan.
 * Only professionally approved prescription data is accepted.
 */
export function createVisualPlan(prescription, language = "en") {
  if (!prescription) {
    throw new Error("Prescription data is required.");
  }

  if (!prescription.prescription_id) {
    throw new Error("Prescription ID is missing.");
  }

  if (prescription.verification_status !== "approved") {
    throw new Error(
      "A professionally approved prescription is required."
    );
  }

  if (!VALID_LANGUAGES.includes(language)) {
    throw new Error("Unsupported language.");
  }

  if (!Array.isArray(prescription.medicines)) {
    throw new Error("Prescription medicines must be an array.");
  }

  const medicines = prescription.medicines.map((medicine) => {
    if (!medicine.medicine_id) {
      throw new Error("Medicine ID is missing.");
    }

    const timeSlots = Array.isArray(medicine.time_slots)
      ? medicine.time_slots
      : [];

    return {
      medicine_id: medicine.medicine_id,

      // Generic illustration only.
      medicine_image: GENERIC_MEDICINE_ICON,

      // No dosage quantity is guessed.
      dosage_visual: {
        icon: DOSAGE_UNKNOWN_ICON,
        quantity: null,
        unit: null,
      },

      time_slots: timeSlots.map((slot) => ({
        slot,
        icon: TIME_ICONS[slot] || TIME_ICONS.other,
      })),

      // Keep the schema enum, not the SVG file path.
      food_visual: VALID_FOOD_INSTRUCTIONS.includes(
        medicine.food_instruction
      )
        ? medicine.food_instruction
        : "unclear",

      audio_instruction: {
        language,
        audio_url: null,
        text: null,
      },
    };
  });

  return {
    plan_id: `plan_${prescription.prescription_id}`,
    prescription_id: prescription.prescription_id,
    verification_status: "approved",
    language,
    medicines,
  };
}

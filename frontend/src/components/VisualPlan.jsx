
import React, { useState } from "react";
import "./VisualPlan.css";

const FOOD_ICONS = {
  before_food: "assets/icons/food/before-food.svg",
  after_food: "assets/icons/food/after-food.svg",
  with_food: "assets/icons/food/with-food.svg",
  empty_stomach: "assets/icons/food/empty-stomach.svg",
  not_specified: "assets/icons/food/food-unknown.svg",
  unclear: "assets/icons/food/warning.svg",
};

const VALID_MODES = [
  "standard",
  "large-icons",
  "simplified",
];

export default function VisualPlan({
  plan,
  presentationMode = "standard",
}) {
  const [currentIndex, setCurrentIndex] = useState(0);

  if (!plan || !Array.isArray(plan.medicines)) {
    return null;
  }

  if (plan.medicines.length === 0) {
    return null;
  }

  const mode = VALID_MODES.includes(presentationMode)
    ? presentationMode
    : "standard";

  const isSimplified = mode === "simplified";

  const displayedMedicines = isSimplified
    ? [plan.medicines[currentIndex]]
    : plan.medicines;

  const previousMedicine = () => {
    setCurrentIndex((index) =>
      index === 0 ? plan.medicines.length - 1 : index - 1
    );
  };

  const nextMedicine = () => {
    setCurrentIndex((index) =>
      index === plan.medicines.length - 1 ? 0 : index + 1
    );
  };

  return (
    <div className={`visual-plan ${mode}`}>
      {displayedMedicines.map((medicine) => (
        <div
          className="medicine-card"
          key={medicine.medicine_id}
        >
          {/* Generic medicine illustration */}
          {medicine.medicine_image && (
            <img
              src={`/${medicine.medicine_image}`}
              alt=""
              className="medicine-image"
              aria-hidden="true"
            />
          )}

          {/* Dosage visual */}
          {medicine.dosage_visual?.icon && (
            <div className="dosage-section">
              <img
                src={`/${medicine.dosage_visual.icon}`}
                alt=""
                className="visual-icon"
                aria-hidden="true"
              />
            </div>
          )}

          {/* Prescribed time visuals */}
          <div className="time-section">
            {medicine.time_slots?.map((time, index) => (
              <img
                key={`${time.slot}-${index}`}
                src={`/${time.icon}`}
                alt=""
                className="visual-icon"
                aria-hidden="true"
              />
            ))}
          </div>

          {/* Food instruction visual */}
          {medicine.food_visual &&
            FOOD_ICONS[medicine.food_visual] && (
              <div className="food-section">
                <img
                  src={`/${FOOD_ICONS[medicine.food_visual]}`}
                  alt=""
                  className="visual-icon"
                  aria-hidden="true"
                />
              </div>
            )}

          {/* Spoken instruction audio */}
          {medicine.audio_instruction?.audio_url && (
            <audio
              controls
              preload="none"
              src={medicine.audio_instruction.audio_url}
            />
          )}
        </div>
      ))}

      {/* Navigation for simplified presentation */}
      {isSimplified && plan.medicines.length > 1 && (
        <div className="simplified-navigation">
          <button
            type="button"
            onClick={previousMedicine}
            aria-label="Previous medicine"
          >
            &#8592;
          </button>

          <button
            type="button"
            onClick={nextMedicine}
            aria-label="Next medicine"
          >
            &#8594;
          </button>
        </div>
      )}
    </div>
  );
}

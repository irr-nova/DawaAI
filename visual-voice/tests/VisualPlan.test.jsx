
import React from "react";
import { describe, it, expect } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import VisualPlan from "../components/VisualPlan.jsx";

const samplePlan = {
  plan_id: "plan_001",
  prescription_id: "rx_001",
  verification_status: "approved",
  language: "en",
  medicines: [
    {
      medicine_id: "med_001",
      medicine_image: "assets/icons/medicine/generic-medicine.svg",
      dosage_visual: {
        icon: "assets/icons/dosage/dosage-unknown.svg",
        quantity: null,
        unit: null,
      },
      time_slots: [
        {
          slot: "morning",
          icon: "assets/icons/time/sunrise.svg",
        },
      ],
      food_visual: "after_food",
      audio_instruction: {
        language: "en",
        audio_url: "audio/medicine-001.mp3",
        text: null,
      },
    },
    {
      medicine_id: "med_002",
      medicine_image: "assets/icons/medicine/generic-medicine.svg",
      dosage_visual: {
        icon: "assets/icons/dosage/dosage-unknown.svg",
        quantity: null,
        unit: null,
      },
      time_slots: [
        {
          slot: "night",
          icon: "assets/icons/time/moon.svg",
        },
      ],
      food_visual: "before_food",
      audio_instruction: {
        language: "en",
        audio_url: null,
        text: null,
      },
    },
  ],
};

describe("VisualPlan Component", () => {
  it("displays all medicines in standard mode", () => {
    const { container } = render(
      <VisualPlan plan={samplePlan} />
    );

    expect(
      container.querySelectorAll(".medicine-card")
    ).toHaveLength(2);
  });

  it("applies large-icons presentation mode", () => {
    const { container } = render(
      <VisualPlan
        plan={samplePlan}
        presentationMode="large-icons"
      />
    );

    const visualPlan = container.querySelector(".visual-plan");

    expect(
      visualPlan.classList.contains("large-icons")
    ).toBe(true);
  });

  it("displays only one medicine in simplified mode", () => {
    const { container } = render(
      <VisualPlan
        plan={samplePlan}
        presentationMode="simplified"
      />
    );

    expect(
      container.querySelectorAll(".medicine-card")
    ).toHaveLength(1);
  });

  it("navigates to the next medicine in simplified mode", () => {
    const { container } = render(
      <VisualPlan
        plan={samplePlan}
        presentationMode="simplified"
      />
    );

    const medicineCards = () =>
      container.querySelectorAll(".medicine-card");

    expect(medicineCards()).toHaveLength(1);

    fireEvent.click(
      screen.getByRole("button", {
        name: "Next medicine",
      })
    );

    expect(medicineCards()).toHaveLength(1);

    expect(
      container.querySelector(
        'img[src="/assets/icons/time/moon.svg"]'
      )
    ).not.toBeNull();
  });

  it("displays audio controls when an audio URL exists", () => {
    const { container } = render(
      <VisualPlan plan={samplePlan} />
    );

    expect(
      container.querySelectorAll("audio")
    ).toHaveLength(1);
  });
});

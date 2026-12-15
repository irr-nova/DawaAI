
const SUPPORTED_LANGUAGES = ["en", "hi", "ta", "mr"];

/**
 * Requests audio generation for a professionally reviewed
 * medicine instruction.
 *
 * The backend is responsible for verifying the prescription
 * and generating the audio.
 */
export async function generateAudio({
  prescriptionId,
  medicineId,
  language = "en",
  text,
  apiBaseUrl = "http://localhost:8000",
}) {
  if (!prescriptionId) {
    throw new Error("Prescription ID is required.");
  }

  if (!medicineId) {
    throw new Error("Medicine ID is required.");
  }

  if (!SUPPORTED_LANGUAGES.includes(language)) {
    throw new Error("Unsupported audio language.");
  }

  if (!text || !text.trim()) {
    throw new Error("Reviewed spoken instruction is required.");
  }

  const response = await fetch(
    `${apiBaseUrl}/audio/generate`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        prescription_id: prescriptionId,
        medicine_id: medicineId,
        language,
        text,
      }),
    }
  );

  if (!response.ok) {
    throw new Error(
      `Audio generation failed: ${response.status}`
    );
  }

  const data = await response.json();

  if (!data.audio_url) {
    throw new Error("Audio URL was not returned by the server.");
  }

  return {
    audio_url: data.audio_url,
    language,
  };
}


import VisualPlan from './components/VisualPlan'
import { createVisualPlan } from '../../visual-voice/services/visualMapper.js'
import { useEffect, useRef, useState } from 'react'
import './App.css'

// Synthetic prescription for testing Member 4's visual mapper.
// This is NOT a real prescription or actual professional approval.
const demoPrescription = {
  prescription_id: 'DEMO-RX-01',
  verification_status: 'approved',
  medicines: [
    {
      medicine_id: 'DEMO-MED-01',
      time_slots: ['other'],
      food_instruction: 'not_specified',
    },
    {
      medicine_id: 'DEMO-MED-02',
      time_slots: ['other'],
      food_instruction: 'not_specified',
    },
  ],
}

const demoVisualPlan = createVisualPlan(demoPrescription, 'en')

// Synthetic medicine data for reminder UI testing only.
const demoReminderMedicines = [
  {
    id: 'DEMO-MED-01',
    name: 'Demo Medicine 1',
    slots: ['other'],
  },
  {
    id: 'DEMO-MED-02',
    name: 'Demo Medicine 2',
    slots: ['other'],
  },
]

function App() {
  const [presentationMode, setPresentationMode] = useState('standard')

  const [selectedFile, setSelectedFile] = useState(null)
  const [error, setError] = useState('')
  const [previewUrl, setPreviewUrl] = useState(null)
  const [activePage, setActivePage] = useState('Dashboard')
  const [selectedPrescription, setSelectedPrescription] = useState(null)

  // Accessibility feedback state
  const [iconVisibility, setIconVisibility] = useState('')
  const [layoutDifficulty, setLayoutDifficulty] = useState('')
  const [modelRecommendedMode, setModelRecommendedMode] = useState('')
  const [finalSelectedMode, setFinalSelectedMode] = useState('')
  const [recommendationAccepted, setRecommendationAccepted] = useState(null)
  const [feedbackSubmitted, setFeedbackSubmitted] = useState(false)

  // Reminder configuration demo state
  const [reminderMedicineId, setReminderMedicineId] = useState('DEMO-MED-01')
  const [reminderSlot, setReminderSlot] = useState('other')
  const [notificationTime, setNotificationTime] = useState('')
  const [demoReminders, setDemoReminders] = useState([])

  const fileInputRef = useRef(null)

  // Synthetic demo prescription data
  const prescriptions = [
    {
      id: 'RX-001',
      patient: 'Demo Patient 01',
      date: '15 Dec 2026',
      extraction: 'Completed',
      verification: 'Pending',
    },
    {
      id: 'RX-002',
      patient: 'Demo Patient 02',
      date: '14 Dec 2026',
      extraction: 'Completed',
      verification: 'Approved',
    },
    {
      id: 'RX-003',
      patient: 'Demo Patient 03',
      date: '13 Dec 2026',
      extraction: 'Processing',
      verification: 'Pending',
    },
  ]

  // Create and clean up image preview URL
  useEffect(() => {
    if (!selectedFile || !selectedFile.type.startsWith('image/')) {
      setPreviewUrl(null)
      return
    }

    const objectUrl = URL.createObjectURL(selectedFile)
    setPreviewUrl(objectUrl)

    return () => URL.revokeObjectURL(objectUrl)
  }, [selectedFile])

  // Handle prescription file selection
  function handleFileChange(event) {
    const file = event.target.files[0]

    if (!file) return

    if (
      !file.type.startsWith('image/') &&
      file.type !== 'application/pdf'
    ) {
      setError('Please select an image or PDF.')
      setSelectedFile(null)
      return
    }

    setError('')
    setSelectedFile(file)
  }

  // Change page
  function handlePageChange(page) {
    setActivePage(page)
    setSelectedPrescription(null)
  }

  // Reset recommendation when feedback changes
  function resetRecommendation() {
    setModelRecommendedMode('')
    setFinalSelectedMode('')
    setRecommendationAccepted(null)
    setFeedbackSubmitted(false)
  }

  // Temporary demo recommendation logic
  // Member 5's trained adaptation model will replace this later
  function handleGetRecommendation() {
    let recommendation = 'standard'

    if (iconVisibility === 'too_small') {
      recommendation = 'large-icons'
    } else if (
      iconVisibility === 'unclear' ||
      layoutDifficulty === 'too_crowded' ||
      layoutDifficulty === 'difficult_to_follow'
    ) {
      recommendation = 'simplified'
    }

    setModelRecommendedMode(recommendation)
    setFinalSelectedMode('')
    setRecommendationAccepted(null)
    setFeedbackSubmitted(false)
  }

  // Confirm the presentation mode
  function handleConfirmPresentation() {
    setPresentationMode(finalSelectedMode)
    setFeedbackSubmitted(true)
  }

  // Find selected reminder medicine
  const selectedReminderMedicine = demoReminderMedicines.find(
    (medicine) => medicine.id === reminderMedicineId
  )

  // Add reminder to temporary frontend state
  function handleAddReminder(event) {
    event.preventDefault()

    if (!selectedReminderMedicine || !notificationTime) return

    setDemoReminders((current) => [
      ...current,
      {
        id: `${Date.now()}-${current.length}`,
        medicineId: reminderMedicineId,
        medicineName: selectedReminderMedicine.name,
        slot: reminderSlot,
        notificationTime,
        enabled: true,
      },
    ])

    setNotificationTime('')
  }

  // Enable or disable a reminder
  function handleToggleReminder(id) {
    setDemoReminders((current) =>
      current.map((reminder) =>
        reminder.id === id
          ? { ...reminder, enabled: !reminder.enabled }
          : reminder
      )
    )
  }

  // Remove a temporary demo reminder
  function handleDeleteReminder(id) {
    setDemoReminders((current) =>
      current.filter((reminder) => reminder.id !== id)
    )
  }

  return (
    <div className="app">

      {/* SIDEBAR */}
      <aside className="sidebar">

        <h2 className="logo">
          DawaAI<span>.</span>
        </h2>

        <p className="menu-label">WORKSPACE</p>

        <nav>
          {[
            'Dashboard',
            'Prescriptions',
            'Extraction Review',
            'Patient Plans',
            'Reminders',
            'Accessibility Feedback',
          ].map((page) => (
            <button
              key={page}
              className={activePage === page ? 'active' : ''}
              onClick={() => handlePageChange(page)}
            >
              {page}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <p>DAWAAI PROTOTYPE</p>
          <small>
            Making medicine instructions easier to understand.
          </small>
        </div>

      </aside>

      {/* MAIN CONTENT */}
      <main className="main-content">

        {/* TOP BAR */}
        <header className="topbar">

          <div>
            <p className="breadcrumb">
              Workspace / {selectedPrescription ? 'Prescription Details' : activePage}
            </p>

            <h1>
              {selectedPrescription ? 'Prescription Details' : activePage}
            </h1>
          </div>

          <div className="profile">
            <div className="avatar">D</div>
            <span>Demo workspace</span>
          </div>

        </header>

        {/* DASHBOARD */}
        {activePage === 'Dashboard' && (
          <>

            <section className="welcome">
              <div>
                <p className="eyebrow">YOUR MEDICATION WORKSPACE</p>

                <h2>
                  Making every prescription easier to follow.
                </h2>

                <p>
                  Turn complex medication instructions into simple
                  visual and audio guidance.
                </p>
              </div>

              <div className="welcome-icon">✚</div>
            </section>

            <section className="upload-section">

              <input
                type="file"
                accept="image/*,.pdf"
                hidden
                ref={fileInputRef}
                onChange={handleFileChange}
              />

              <div>
                <p className="eyebrow">GET STARTED</p>
                <h2>New prescription</h2>
                <p>
                  Upload a prescription to begin the review workflow.
                </p>
              </div>

              <button
                type="button"
                onClick={() => fileInputRef.current.click()}
              >
                + Upload prescription
              </button>

            </section>

            {error && (
              <p className="error-message">{error}</p>
            )}

            {selectedFile && (
              <section className="preview-card">

                <div className="preview-heading">
                  <div>
                    <p className="eyebrow">SELECTED FILE</p>
                    <h2>Prescription preview</h2>
                  </div>

                  <span className="file-status">Selected</span>
                </div>

                {previewUrl ? (
                  <img
                    src={previewUrl}
                    alt="Selected prescription preview"
                    className="prescription-preview"
                  />
                ) : (
                  <p className="pdf-message">
                    PDF selected. Preview will be available later.
                  </p>
                )}

                <p className="file-name">{selectedFile.name}</p>

              </section>
            )}

            <section className="stats">

              <article className="stat-card">
                <span>Prescriptions</span>
                <h2>08</h2>
                <small>Demo data</small>
              </article>

              <article className="stat-card">
                <span>Awaiting review</span>
                <h2>03</h2>
                <small>Demo data</small>
              </article>

              <article className="stat-card">
                <span>Approved plans</span>
                <h2>05</h2>
                <small>Demo data</small>
              </article>

            </section>

          </>
        )}

        {/* PRESCRIPTIONS PAGE */}
        {activePage === 'Prescriptions' && !selectedPrescription && (
          <section className="page-section">

            <div className="page-heading">
              <div>
                <p className="eyebrow">PRESCRIPTION MANAGEMENT</p>
                <h2>Prescriptions</h2>
                <p>Manage and track uploaded prescriptions.</p>
              </div>

              <span className="demo-label">DEMO DATA</span>
            </div>

            <div className="prescription-list">

              {prescriptions.map((prescription) => (
                <article
                  className="prescription-row"
                  key={prescription.id}
                >

                  <div className="prescription-info">
                    <h3>{prescription.id}</h3>
                    <p>{prescription.patient}</p>
                    <small>{prescription.date}</small>
                  </div>

                  <div className="prescription-status">

                    <div>
                      <span>Extraction</span>
                      <strong>{prescription.extraction}</strong>
                    </div>

                    <div>
                      <span>Verification</span>
                      <strong>{prescription.verification}</strong>
                    </div>

                  </div>

                  <button
                    className="view-button"
                    onClick={() => setSelectedPrescription(prescription)}
                  >
                    View details →
                  </button>

                </article>
              ))}

            </div>

          </section>
        )}

        {/* PRESCRIPTION DETAILS PAGE */}
        {activePage === 'Prescriptions' && selectedPrescription && (
          <section className="page-section">

            <button
              className="view-button back-button"
              onClick={() => setSelectedPrescription(null)}
            >
              ← Back to prescriptions
            </button>

            <div className="page-heading">
              <div>
                <p className="eyebrow">PRESCRIPTION DETAILS</p>
                <h2>{selectedPrescription.id}</h2>
                <p>{selectedPrescription.patient}</p>
              </div>

              <span className="demo-label">SYNTHETIC DATA</span>
            </div>

            <div className="detail-grid">

              <div className="detail-card">
                <span>Upload date</span>
                <h3>{selectedPrescription.date}</h3>
              </div>

              <div className="detail-card">
                <span>Extraction status</span>
                <h3>{selectedPrescription.extraction}</h3>
              </div>

              <div className="detail-card">
                <span>Verification status</span>
                <h3>{selectedPrescription.verification}</h3>
              </div>

            </div>

            <div className="review-notice">
              <h3>Professional verification required</h3>

              <p>
                An authorized physician or pharmacist must review
                the extracted prescription before a patient plan
                can be generated.
              </p>
            </div>

          </section>
        )}

        {/* EXTRACTION REVIEW PAGE */}
        {activePage === 'Extraction Review' && (
          <section className="page-section">

            <div className="page-heading">
              <div>
                <p className="eyebrow">OCR & DATA EXTRACTION</p>
                <h2>Extraction Review</h2>
                <p>Review information extracted from prescriptions.</p>
              </div>
              <span className="demo-label">SYNTHETIC DATA</span>
            </div>

            <div className="extraction-summary">
              <div className="detail-card">
                <span>Prescription ID</span>
                <h3>RX-DEMO-01</h3>
              </div>

              <div className="detail-card">
                <span>Extraction status</span>
                <h3>Needs review</h3>
              </div>

              <div className="detail-card">
                <span>Verification status</span>
                <h3>Pending</h3>
              </div>
            </div>

            <div className="extraction-card">
              <div className="extraction-card-heading">
                <div>
                  <p className="eyebrow">EXTRACTED MEDICINE</p>
                  <h3>Sample Medicine A</h3>
                </div>
                <span className="uncertain-badge">Needs review</span>
              </div>

              <div className="medicine-fields">

                <div>
                  <span>Strength</span>
                  <strong>Unclear</strong>
                </div>

                <div>
                  <span>Dosage</span>
                  <strong>Not extracted</strong>
                </div>

                <div>
                  <span>Frequency</span>
                  <strong>Not extracted</strong>
                </div>

                <div>
                  <span>Time slots</span>
                  <strong>Not specified</strong>
                </div>

                <div>
                  <span>Food instruction</span>
                  <strong>Unclear</strong>
                </div>

                <div>
                  <span>Duration</span>
                  <strong>Not specified</strong>
                </div>

                <div>
                  <span>Route</span>
                  <strong>Not specified</strong>
                </div>

              </div>

              <div className="confidence-section">
                <div className="confidence-heading">
                  <span>Extraction confidence</span>
                  <strong>62%</strong>
                </div>
                <div className="confidence-track">
                  <div className="confidence-fill"></div>
                </div>
                <small>Illustrative demo score — not an actual OCR result.</small>
              </div>

              <div className="uncertainty-section">
                <h4><span>!</span> Uncertainty flags</h4>
                <p>Medicine details are incomplete in this synthetic example.</p>
                <ul>
                  <li>Strength could not be identified.</li>
                  <li>Dosage and frequency are missing.</li>
                  <li>Time slot and food instruction are unclear.</li>
                </ul>
              </div>

              <div className="source-text">
                <h4>Original extracted text</h4>
                <p>
                  [Synthetic demo text — awaiting OCR integration]
                </p>
              </div>

            </div>

            <div className="review-notice">
              <h3>Professional verification required</h3>
              <p>
                This information is only a demonstration.
                An authorized physician or pharmacist must verify
                the prescription before a patient plan can be generated.
              </p>
            </div>

          </section>
        )}

        {/* PATIENT PLANS PAGE */}
        {activePage === 'Patient Plans' && (
          <section className="page-section">

            <div className="page-heading">
              <div>
                <p className="eyebrow">VISUAL MEDICATION GUIDANCE</p>
                <h2>Patient Plans</h2>
                <p>
                  Preview the visual presentation component.
                </p>
              </div>

              <span className="demo-label">UI PREVIEW ONLY</span>
            </div>

            <div className="review-notice">
              <h3>Demonstration preview</h3>
              <p>
                These are generic placeholder visuals generated
                from synthetic data for UI testing only.
                This is not an actual patient medication plan.
              </p>
            </div>

            <div className="detail-card">
              <span>Currently selected presentation mode</span>
              <h3>
                {presentationMode === 'standard' && 'Standard'}
                {presentationMode === 'large-icons' && 'Large Icons'}
                {presentationMode === 'simplified' && 'Simplified'}
              </h3>
            </div>

            <VisualPlan
              plan={demoVisualPlan}
              presentationMode={presentationMode}
            />

            <p className="demo-explanation">
              Select a presentation mode in Accessibility Feedback
              and confirm it to update this preview.
            </p>

          </section>
        )}

        {/* REMINDERS PAGE */}
        {activePage === 'Reminders' && (
          <section className="page-section reminder-page">

            <div className="page-heading">
              <div>
                <p className="eyebrow">MEDICATION SCHEDULE</p>
                <h2>Reminders</h2>
                <p>Configure your preferred medication notification times.</p>
              </div>

              <span className="demo-label">DEMO MODE</span>
            </div>

            <div className="reminder-demo-notice">
              <strong>Demonstration only</strong>
              <p>
                Reminder settings are temporary. They are not saved
                to a database or sent as actual notifications.
              </p>
            </div>

            <form className="reminder-form" onSubmit={handleAddReminder}>

              <h3>Set a medication reminder</h3>

              <label htmlFor="reminder-medicine">Medicine</label>
              <select
                id="reminder-medicine"
                value={reminderMedicineId}
                onChange={(event) => {
                  setReminderMedicineId(event.target.value)
                  setReminderSlot('other')
                }}
              >
                {demoReminderMedicines.map((medicine) => (
                  <option key={medicine.id} value={medicine.id}>
                    {medicine.name}
                  </option>
                ))}
              </select>

              <label htmlFor="reminder-slot">Prescribed period</label>
              <select
                id="reminder-slot"
                value={reminderSlot}
                onChange={(event) => setReminderSlot(event.target.value)}
              >
                {selectedReminderMedicine?.slots.map((slot) => (
                  <option key={slot} value={slot}>
                    {slot === 'other' ? 'Other / as specified' : slot}
                  </option>
                ))}
              </select>

              <label htmlFor="notification-time">
                Your preferred notification time
              </label>
              <input
                id="notification-time"
                type="time"
                value={notificationTime}
                onChange={(event) => setNotificationTime(event.target.value)}
                required
              />

              <button type="submit" className="reminder-submit">
                + Add reminder
              </button>

            </form>

            <div className="reminder-list">
              <h3>Your reminders</h3>

              {demoReminders.length === 0 ? (
                <p className="reminder-empty">
                  No reminders configured yet.
                </p>
              ) : (
                demoReminders.map((reminder) => (
                  <article className="reminder-card" key={reminder.id}>

                    <div className="reminder-card-info">
                      <h4>{reminder.medicineName}</h4>
                      <p>Prescribed period: {reminder.slot}</p>
                      <strong>{reminder.notificationTime}</strong>
                      <span className={reminder.enabled ? 'reminder-enabled' : 'reminder-disabled'}>
                        {reminder.enabled ? 'Enabled' : 'Disabled'}
                      </span>
                    </div>

                    <div className="reminder-actions">
                      <button
                        type="button"
                        className="reminder-toggle"
                        onClick={() => handleToggleReminder(reminder.id)}
                      >
                        {reminder.enabled ? 'Disable' : 'Enable'}
                      </button>

                      <button
                        type="button"
                        className="reminder-delete"
                        onClick={() => handleDeleteReminder(reminder.id)}
                      >
                        Remove
                      </button>
                    </div>

                  </article>
                ))
              )}
            </div>

            <div className="reminder-history">
              <h3>Reminder acknowledgements</h3>
              <p>
                Completed, skipped and pending reminder history
                will appear here after backend integration.
              </p>
            </div>

          </section>
        )}

        {/* ACCESSIBILITY FEEDBACK PAGE */}
        {activePage === 'Accessibility Feedback' && (
          <section className="page-section">

            <div className="page-heading">
              <div>
                <p className="eyebrow">PERSONALIZED ACCESSIBILITY</p>
                <h2>Accessibility Feedback</h2>
                <p>
                  Help us make your medication instructions easier to understand.
                </p>
              </div>

              <span className="demo-label">DEMO</span>
            </div>

            <div className="feedback-card">

              <div className="feedback-question">
                <h3>1. How clearly can you see the icons?</h3>
                <p>Select the option that describes your experience.</p>

                <div className="feedback-options">
                  {[
                    { value: 'clear', label: 'Clearly visible' },
                    { value: 'too_small', label: 'Too small' },
                    { value: 'unclear', label: 'Unclear' },
                  ].map((option) => (
                    <button
                      type="button"
                      key={option.value}
                      className={
                        iconVisibility === option.value
                          ? 'feedback-option selected-option'
                          : 'feedback-option'
                      }
                      onClick={() => {
                        setIconVisibility(option.value)
                        resetRecommendation()
                      }}
                    >
                      {option.label}
                    </button>
                  ))}
                </div>
              </div>

              <div className="feedback-question">
                <h3>2. How easy is the layout to follow?</h3>
                <p>Choose the option that best describes the layout.</p>

                <div className="feedback-options">
                  {[
                    { value: 'comfortable', label: 'Comfortable' },
                    { value: 'too_crowded', label: 'Too crowded' },
                    {
                      value: 'difficult_to_follow',
                      label: 'Difficult to follow',
                    },
                  ].map((option) => (
                    <button
                      type="button"
                      key={option.value}
                      className={
                        layoutDifficulty === option.value
                          ? 'feedback-option selected-option'
                          : 'feedback-option'
                      }
                      onClick={() => {
                        setLayoutDifficulty(option.value)
                        resetRecommendation()
                      }}
                    >
                      {option.label}
                    </button>
                  ))}
                </div>
              </div>

              <button
                type="button"
                className="submit-feedback"
                disabled={!iconVisibility || !layoutDifficulty}
                onClick={handleGetRecommendation}
              >
                Get presentation recommendation →
              </button>

            </div>

            {modelRecommendedMode && (
              <div className="feedback-card recommendation-card">

                <p className="eyebrow">PRESENTATION RECOMMENDATION</p>
                <h3>Recommended mode</h3>

                <div className="recommended-mode">
                  {modelRecommendedMode === 'standard' && 'Standard'}
                  {modelRecommendedMode === 'large-icons' && 'Large Icons'}
                  {modelRecommendedMode === 'simplified' && 'Simplified'}
                </div>

                <p className="demo-explanation">
                  This is a temporary demonstration recommendation.
                  The trained adaptation model will provide this result
                  after API integration.
                </p>

                <h3>Would you like to use this presentation?</h3>

                <div className="feedback-options">
                  <button
                    type="button"
                    className={
                      recommendationAccepted === true
                        ? 'feedback-option selected-option'
                        : 'feedback-option'
                    }
                    onClick={() => {
                      setFinalSelectedMode(modelRecommendedMode)
                      setRecommendationAccepted(true)
                      setFeedbackSubmitted(false)
                    }}
                  >
                    Accept recommendation
                  </button>

                  <button
                    type="button"
                    className={
                      recommendationAccepted === false
                        ? 'feedback-option selected-option'
                        : 'feedback-option'
                    }
                    onClick={() => {
                      setFinalSelectedMode('')
                      setRecommendationAccepted(false)
                      setFeedbackSubmitted(false)
                    }}
                  >
                    Choose another mode
                  </button>
                </div>

                {recommendationAccepted === false && (
                  <div className="mode-selection">
                    <h3>Select your preferred mode</h3>

                    <div className="feedback-options">
                      {[
                        { value: 'standard', label: 'Standard' },
                        { value: 'large-icons', label: 'Large Icons' },
                        { value: 'simplified', label: 'Simplified' },
                      ].map((mode) => (
                        <button
                          type="button"
                          key={mode.value}
                          className={
                            finalSelectedMode === mode.value
                              ? 'feedback-option selected-option'
                              : 'feedback-option'
                          }
                          onClick={() => {
                            setFinalSelectedMode(mode.value)
                            setFeedbackSubmitted(false)
                          }}
                        >
                          {mode.label}
                        </button>
                      ))}
                    </div>
                  </div>
                )}

                <button
                  type="button"
                  className="submit-feedback"
                  disabled={
                    recommendationAccepted === null ||
                    !finalSelectedMode
                  }
                  onClick={handleConfirmPresentation}
                >
                  Confirm presentation mode
                </button>

                {feedbackSubmitted && (
                  <div className="feedback-success">
                    <h3>Selection recorded in this demo!</h3>

                    <p>Icon visibility: {iconVisibility}</p>
                    <p>Layout difficulty: {layoutDifficulty}</p>
                    <p>Recommended mode: {modelRecommendedMode}</p>
                    <p>Final selected mode: {finalSelectedMode}</p>
                    <p>
                      Recommendation accepted: {recommendationAccepted ? 'Yes' : 'No'}
                    </p>
                    <p>
                      Patient Plans preview updated to: {presentationMode}
                    </p>

                    <small>
                      This information is currently stored only in
                      frontend state. Backend submission will be added
                      during API integration.
                    </small>
                  </div>
                )}

              </div>
            )}

          </section>
        )}

        {/* FOOTER */}
        <footer>
          DawaAI · Hackathon prototype · Synthetic demo data only
        </footer>

      </main>

    </div>
  )
}

export default App

{selectedEndpoint && (
  <section className="date-section">
    <button
      className="date-toggle"
      onClick={() => setShowDates(prev => !prev)}
      aria-expanded={showDates}
    >
      Dates {showDates ? "▲" : "▼"}
    </button>

    {showDates && (
      <div className="dates-list">
        {dates.map(date => (
          <p key={date}>
            {date}
          </p>
        ))}
      </div>
    )}
  </section>
)}
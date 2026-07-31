import Icon from './Icon.jsx'

function Metric({ label, value, suffix = '' }) {
  const number = Number(value ?? 0)

  const normalized = label === '색온도'
    ? (number + 100) / 2
    : number

  return (
    <div className="metric">
      <div className="metric-top">
        <span>{label}</span>
        <strong>{number}{suffix}</strong>
      </div>

      <div className="metric-track">
        <span
          style={{
            width: `${Math.max(4, Math.min(100, normalized))}%`,
          }}
        />
      </div>
    </div>
  )
}

export default function ResultView({
  analysis,
  preview,
  onReset,
}) {
  const result = analysis?.result

  if (!result) {
    return (
      <section className="empty-result panel">
        <h2>분석 결과가 없습니다.</h2>

        <button
          type="button"
          className="secondary-button"
          onClick={onReset}
        >
          다시 분석하기
        </button>
      </section>
    )
  }

  const keywords = Array.isArray(result.keywords)
    ? result.keywords
    : []

  const music = Array.isArray(result.music)
    ? result.music
    : []

  const metrics = result.metrics ?? {}
  const work = result.work ?? {}

  return (
    <section className="result-page">
      <div className="result-page-heading">
        <div>
          <span className="hero-kicker">CURATION COMPLETE</span>
          <h1>사진이 남긴 여운입니다.</h1>
        </div>

        <button
          type="button"
          className="secondary-button"
          onClick={onReset}
        >
          <Icon name="image" size={17} />
          다른 사진 분석
        </button>
      </div>

      <div className="result-hero-grid">
        <article className="result-image-card panel">
          {preview ? (
            <img src={preview} alt="분석한 이미지" />
          ) : (
            <div className="result-image-empty">
              <Icon name="image" size={38} />
            </div>
          )}

          <div className="result-image-caption">
            <span>ANALYZED SCENE</span>

            <strong>
              {keywords.slice(0, 3).join(' · ') || 'AI IMAGE ANALYSIS'}
            </strong>
          </div>
        </article>

        <article className="quote-card panel result-main-quote">
          <div className="quote-mark">“</div>

          <p>
            {result.curated_line || '이미지에서 문장을 찾지 못했습니다.'}
          </p>

          <div className="mode-badge">
            {analysis.analysis_mode ?? 'AI'}
          </div>
        </article>
      </div>

      <div className="result-grid">
        <article className="panel insight-card">
          <div className="card-icon">
            <Icon name="spark" />
          </div>

          <span className="eyebrow">VISUAL SIGNALS</span>
          <h3>이미지 키워드</h3>

          <div className="chips">
            {keywords.length > 0 ? (
              keywords.map((keyword, index) => (
                <span key={`${keyword}-${index}`}>
                  {keyword}
                </span>
              ))
            ) : (
              <span>키워드 없음</span>
            )}
          </div>

          <div className="metrics">
            <Metric
              label="밝기"
              value={metrics.brightness ?? 0}
              suffix="%"
            />

            <Metric
              label="채도"
              value={metrics.saturation ?? 0}
              suffix="%"
            />

            <Metric
              label="색온도"
              value={metrics.warmth ?? 0}
            />
          </div>

          <p className="spatiality">
            공간감 · {metrics.spatiality ?? '-'}
          </p>
        </article>

        <article className="panel work-card">
          <div className="card-icon">
            <Icon name="book" />
          </div>

          <span className="eyebrow">LITERARY MATCH</span>

          <h3>
            {work.title ?? '분석 결과 없음'}
          </h3>

          {work.category && (
            <span className="category">
              {work.category}
            </span>
          )}

          <p>
            {work.reason ?? ''}
          </p>

          <div className="source-note">
            {work.source_note ?? 'Gemini AI 분석 결과'}
          </div>
        </article>
      </div>

      <article className="panel music-card">
        <div className="music-heading">
          <div>
            <span className="eyebrow">LISTENING ROOM</span>
            <h3>이 장면에 이어질 세 곡</h3>
          </div>

          <Icon name="music" size={26} />
        </div>

        <div className="track-list">
          {music.length > 0 ? (
            music.map((track, index) => {
              const query =
                track.search_query ??
                `${track.artist ?? ''} ${track.title ?? ''}`.trim()

              return (
                <a
                  key={`${track.title}-${index}`}
                  href={`https://www.youtube.com/results?search_query=${encodeURIComponent(query)}`}
                  target="_blank"
                  rel="noreferrer"
                >
                  <span className="track-number">
                    {String(index + 1).padStart(2, '0')}
                  </span>

                  <span className="track-copy">
                    <strong>
                      {track.title ?? '-'}
                    </strong>

                    <small>
                      {track.artist ?? ''}

                      {track.reason
                        ? ` · ${track.reason}`
                        : ''}
                    </small>
                  </span>

                  <span className="play">↗</span>
                </a>
              )
            })
          ) : (
            <p className="muted">
              추천 음악이 없습니다.
            </p>
          )}
        </div>
      </article>

      <div className="result-bottom-action">
        <button
          type="button"
          className="primary-button"
          onClick={onReset}
        >
          <Icon name="image" size={18} />
          새로운 사진 분석하기
        </button>
      </div>
    </section>
  )
}
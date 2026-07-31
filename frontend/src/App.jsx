import { useEffect, useMemo, useState } from 'react'
import {
  analyzeImage,
  deleteAnalysis,
  getAnalysis,
  getHistory,
} from './api/client.js'
import HistoryDrawer from './components/HistoryDrawer.jsx'
import Icon from './components/Icon.jsx'
import ResultView from './components/ResultView.jsx'
import UploadPanel from './components/UploadPanel.jsx'

export default function App() {
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState('')
  const [analysis, setAnalysis] = useState(null)
  const [routeMode, setRouteMode] = useState('n8n')
  const [loading, setLoading] = useState(false)
  const [historyLoading, setHistoryLoading] = useState(false)
  const [history, setHistory] = useState([])
  const [drawerOpen, setDrawerOpen] = useState(false)
  const [error, setError] = useState('')

  const year = useMemo(() => new Date().getFullYear(), [])

  useEffect(() => {
    return () => {
      if (preview.startsWith('blob:')) {
        URL.revokeObjectURL(preview)
      }
    }
  }, [preview])

  const handleFile = (nextFile) => {
    if (!nextFile) return

    if (preview.startsWith('blob:')) {
      URL.revokeObjectURL(preview)
    }

    setFile(nextFile)
    setPreview(URL.createObjectURL(nextFile))
    setAnalysis(null)
    setError('')
  }

  const refreshHistory = async () => {
    setHistoryLoading(true)

    try {
      const items = await getHistory()
      setHistory(Array.isArray(items) ? items : [])
    } catch (caught) {
      setError(caught.message)
    } finally {
      setHistoryLoading(false)
    }
  }

  const openHistory = async () => {
    setDrawerOpen(true)
    await refreshHistory()
  }

  const handleAnalyze = async () => {
    if (!file || loading) return

    setLoading(true)
    setError('')

    try {
      const result = await analyzeImage(file, routeMode)

      setAnalysis(result)

      if (result?.image_url) {
        if (preview.startsWith('blob:')) {
          URL.revokeObjectURL(preview)
        }

        setPreview(result.image_url)
      }

      /*
       * n8n Gemini 경로는 현재 DB 저장 API를 거치지 않으므로
       * 기록 조회 실패가 분석 결과 화면을 막지 않도록 분리합니다.
       */
      try {
        await refreshHistory()
      } catch {
        // 분석 자체는 정상적으로 완료되었으므로 무시합니다.
      }
    } catch (caught) {
      setError(caught.message)
    } finally {
      setLoading(false)
    }
  }

  const resetAnalysis = () => {
    if (preview.startsWith('blob:')) {
      URL.revokeObjectURL(preview)
    }

    setFile(null)
    setPreview('')
    setAnalysis(null)
    setError('')
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  const selectHistory = async (id) => {
    setLoading(true)
    setError('')

    try {
      const result = await getAnalysis(id)

      setAnalysis(result)
      setPreview(result?.image_url ?? '')
      setFile(null)
      setDrawerOpen(false)

      window.scrollTo({ top: 0, behavior: 'smooth' })
    } catch (caught) {
      setError(caught.message)
    } finally {
      setLoading(false)
    }
  }

  const removeHistory = async (id) => {
    try {
      await deleteAnalysis(id)

      if (analysis?.id === id) {
        resetAnalysis()
      }

      await refreshHistory()
    } catch (caught) {
      setError(caught.message)
    }
  }

  const isResultPage = Boolean(analysis)

  return (
    <div className={`app-shell ${isResultPage ? 'result-page-active' : ''}`}>
      <header className="topbar">
        <button
          type="button"
          className="brand brand-button"
          aria-label="Night Shelf 홈"
          onClick={resetAnalysis}
        >
          <span className="brand-symbol">NS</span>

          <span>
            <strong>Night Shelf</strong>
            <small>Image · Literature · Jazz</small>
          </span>
        </button>

        <div className="topbar-actions">
          {isResultPage && (
            <button
              type="button"
              className="new-analysis-button"
              onClick={resetAnalysis}
            >
              <Icon name="image" size={17} />
              새 사진
            </button>
          )}

          <button
            type="button"
            className="history-button"
            onClick={openHistory}
          >
            <Icon name="history" size={18} />
            기록 보기
          </button>
        </div>
      </header>

      <main id="top">
        {error && (
          <div className="error-banner">
            <strong>처리 실패</strong>
            <span>{error}</span>

            <button
              type="button"
              aria-label="오류 닫기"
              onClick={() => setError('')}
            >
              ×
            </button>
          </div>
        )}

        {loading ? (
          <section className="analysis-loading">
            <div className="loading-orbit">
              <span />
              <Icon name="spark" size={34} />
            </div>

            <span className="hero-kicker">GEMINI IS READING</span>
            <h1>사진 속 공기와<br />빛의 온도를 읽고 있습니다.</h1>
            <p>
              이미지의 사물과 분위기를 분석하고 문학적 장면과 음악을 연결합니다.
            </p>

            {preview && (
              <div className="loading-preview">
                <img src={preview} alt="분석 중인 이미지" />
              </div>
            )}
          </section>
        ) : isResultPage ? (
          <ResultView
            analysis={analysis}
            preview={preview}
            onReset={resetAnalysis}
          />
        ) : (
          <>
            <section className="hero upload-hero">
              <span className="hero-kicker">AI IMAGE CURATION LAB</span>

              <h1>
                사진 한 장에서,
                <br />
                <em>한 권과 세 곡</em>을 발견합니다.
              </h1>

              <p>
                Gemini가 이미지의 색, 공간, 사물과 분위기를 분석해
                문학적 장면과 음악을 큐레이션합니다.
              </p>
            </section>

            <div className="upload-page-layout">
              <UploadPanel
                file={file}
                preview={preview}
                onFile={handleFile}
                onAnalyze={handleAnalyze}
                loading={loading}
                routeMode={routeMode}
                onRouteMode={setRouteMode}
              />

              <aside className="upload-side-copy">
                <span className="side-index">01</span>

                <div>
                  <span className="eyebrow">HOW IT WORKS</span>
                  <h2>이미지를 올리면<br />세 단계로 해석합니다.</h2>
                </div>

                <ol>
                  <li>
                    <strong>Visual</strong>
                    <span>빛, 채도, 사물과 공간감 분석</span>
                  </li>

                  <li>
                    <strong>Literature</strong>
                    <span>이미지와 어울리는 문학적 장면 연결</span>
                  </li>

                  <li>
                    <strong>Listening</strong>
                    <span>장면의 여운을 이어갈 세 곡 추천</span>
                  </li>
                </ol>
              </aside>
            </div>
          </>
        )}
      </main>

      <footer>
        <span>© {year} Night Shelf</span>
        <span>Gemini Vision · n8n Workflow · Copyright-aware</span>
      </footer>

      <HistoryDrawer
        open={drawerOpen}
        items={history}
        onClose={() => setDrawerOpen(false)}
        onSelect={selectHistory}
        onDelete={removeHistory}
        loading={historyLoading}
      />
    </div>
  )
}
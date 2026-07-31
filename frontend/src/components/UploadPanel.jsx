import { useRef, useState } from 'react'
import Icon from './Icon.jsx'

const ACCEPTED = [
  'image/jpeg',
  'image/png',
  'image/webp',
]

export default function UploadPanel({
  file,
  preview,
  onFile,
  onAnalyze,
  loading,
  routeMode,
  onRouteMode,
}) {
  const inputRef = useRef(null)
  const [dragging, setDragging] = useState(false)

  const selectFile = (candidate) => {
    if (!candidate) return

    if (!ACCEPTED.includes(candidate.type)) {
      alert('JPG, PNG, WEBP 이미지만 선택할 수 있습니다.')
      return
    }

    if (candidate.size > 10 * 1024 * 1024) {
      alert('파일은 10MB 이하여야 합니다.')
      return
    }

    onFile(candidate)
  }

  const openFilePicker = () => {
    if (!loading) {
      inputRef.current?.click()
    }
  }

  return (
    <section className="upload-panel panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">01 / IMAGE</span>
          <h2>사진 한 장을 올려주세요.</h2>
        </div>

        <div
          className="route-toggle"
          role="group"
          aria-label="처리 경로 선택"
        >
          <button
            type="button"
            className={routeMode === 'direct' ? 'active' : ''}
            disabled={loading}
            onClick={() => onRouteMode('direct')}
          >
            직접 API
          </button>

          <button
            type="button"
            className={routeMode === 'n8n' ? 'active' : ''}
            disabled={loading}
            onClick={() => onRouteMode('n8n')}
          >
            <Icon name="workflow" size={15} />
            n8n + Gemini
          </button>
        </div>
      </div>

      <button
        type="button"
        className={[
          'drop-zone',
          dragging ? 'dragging' : '',
          preview ? 'has-preview' : '',
        ].join(' ')}
        disabled={loading}
        onClick={openFilePicker}
        onDragOver={(event) => {
          event.preventDefault()
          if (!loading) setDragging(true)
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(event) => {
          event.preventDefault()
          setDragging(false)

          if (!loading) {
            selectFile(event.dataTransfer.files?.[0])
          }
        }}
      >
        {preview ? (
          <>
            <img src={preview} alt="업로드 미리보기" />

            <div className="preview-overlay">
              <Icon name="image" />
              다른 이미지 선택
            </div>
          </>
        ) : (
          <div className="drop-copy">
            <span className="upload-icon">
              <Icon name="upload" size={28} />
            </span>

            <strong>드래그하거나 눌러서 선택</strong>
            <span>JPG · PNG · WEBP / 최대 10MB</span>
          </div>
        )}
      </button>

      <input
        ref={inputRef}
        hidden
        type="file"
        accept="image/jpeg,image/png,image/webp"
        onChange={(event) => {
          selectFile(event.target.files?.[0])
          event.target.value = ''
        }}
      />

      <div className="upload-footer">
        <div className="file-meta">
          <span className="status-dot" />

          {file
            ? `${file.name} · ${(file.size / 1024 / 1024).toFixed(2)}MB`
            : '분석할 이미지를 기다리는 중'}
        </div>

        <button
          type="button"
          className="primary-button"
          disabled={!file || loading}
          onClick={onAnalyze}
        >
          {loading ? (
            <span className="spinner" />
          ) : (
            <Icon name="spark" size={18} />
          )}

          {loading ? '분석 중...' : '분위기 큐레이션'}
        </button>
      </div>
    </section>
  )
}
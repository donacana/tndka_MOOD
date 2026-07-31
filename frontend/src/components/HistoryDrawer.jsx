import Icon from './Icon.jsx'

export default function HistoryDrawer({ open, items, onClose, onSelect, onDelete, loading }) {
  return (
    <>
      <button className={`drawer-backdrop ${open ? 'open' : ''}`} onClick={onClose} aria-label="기록 닫기" />
      <aside className={`history-drawer ${open ? 'open' : ''}`}>
        <div className="drawer-header">
          <div><span className="eyebrow">ARCHIVE</span><h2>분석 기록</h2></div>
          <button className="icon-button" onClick={onClose}><Icon name="close"/></button>
        </div>
        <div className="history-list">
          {loading && <p className="muted">기록을 불러오는 중...</p>}
          {!loading && items.length === 0 && <p className="muted">아직 저장된 분석이 없습니다.</p>}
          {items.map((item) => (
            <article key={item.id} className="history-item">
              <button className="history-main" onClick={() => onSelect(item.id)}>
                <img src={item.image_url} alt="분석 이미지" />
                <span>
                  <strong>{item.matched_work_title}</strong>
                  <small>{item.original_filename}</small>
                  <em>{new Date(item.created_at).toLocaleString('ko-KR')}</em>
                </span>
              </button>
              <button className="delete-button" onClick={() => onDelete(item.id)} aria-label="기록 삭제"><Icon name="trash" size={17}/></button>
            </article>
          ))}
        </div>
      </aside>
    </>
  )
}

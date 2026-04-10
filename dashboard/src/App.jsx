import { useEffect, useState } from 'react'
import './App.css'

function App() {
  const [activeTab, setActiveTab] = useState('n8n')
  const [posts, setPosts] = useState({ n8n: [], automation: [] })
  const [isRefreshing, setIsRefreshing] = useState(false)

  const loadData = () => {
    fetch(`/data.json?t=${Date.now()}`)
      .then((res) => res.json())
      .then((data) => setPosts(data))
      .catch((err) => console.error('Error fetching data:', err))
  }

  useEffect(() => {
    loadData()
  }, [])

  const handleRefresh = async () => {
    setIsRefreshing(true)
    try {
      const res = await fetch('/api/refresh', { method: 'POST' })
      if (res.ok) {
        loadData()
      } else {
        alert('Failed to refresh local backend data.')
      }
    } catch (err) {
      console.error('Automatic refresh failed:', err)
    } finally {
      setIsRefreshing(false)
    }
  }

  const currentPosts = posts[activeTab] || []

  const formatDate = (timestamp) => {
    if (!timestamp) return { month: 'TOD', day: 'AY' }

    const d = new Date(timestamp * 1000)
    const months = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']
    return { month: months[d.getMonth()], day: d.getDate() }
  }

  return (
    <div className="dashboard-container">
      <aside className="sidebar">
        <div className="logo-area">
          <div className="logo-icon">R</div>
          <div className="logo-text">Reddit Tracker</div>
        </div>

        <div className="section-title">Your Topics</div>
        <div className={`menu-item ${activeTab === 'n8n' ? 'active' : ''}`} onClick={() => setActiveTab('n8n')}>
          🔮 N8N Community
        </div>
        <div className={`menu-item ${activeTab === 'automation' ? 'active' : ''}`} onClick={() => setActiveTab('automation')}>
          ⚙️ Automation
        </div>
      </aside>

      <main className="main-content">
        <div className="content-toolbar">
          <div className="top-nav">
            <div className={`nav-tab ${activeTab === 'n8n' ? 'active' : ''}`} onClick={() => setActiveTab('n8n')}>
              🔥 n8n Posts
            </div>
            <div className={`nav-tab ${activeTab === 'automation' ? 'active' : ''}`} onClick={() => setActiveTab('automation')}>
              ⚙️ Automation
            </div>
          </div>

          <button className="refresh-btn" onClick={handleRefresh} disabled={isRefreshing}>
            {isRefreshing ? 'Updating...' : 'Sync'}
          </button>
        </div>

        <div className="feed">
          {currentPosts.length === 0 && (
            <div className="empty-state">
              <h3 className="empty-state-icon">...</h3>
              <p className="empty-state-title">
                The post queue for <b>{activeTab}</b> is empty.
              </p>
              <p className="empty-state-copy">
                This can happen if the Reddit API temporarily blocks the automation traffic or there has not been
                enough recent activity in the community.
              </p>
            </div>
          )}

          {currentPosts.map((post, idx) => {
            const date = formatDate(post.created_utc)

            return (
              <a
                href={post.post_url || post.url}
                target="_blank"
                rel="noreferrer"
                className={`card ${post.image ? '' : 'card--text-only'}`.trim()}
                key={idx}
              >
                {post.image && <img src={post.image} alt="cover" className="card-img" />}

                <div className="card-content">
                  <div className="card-header">
                    <div className="date-box">
                      <span className="date-month">{date.month}</span>
                      <span className="date-day">{date.day}</span>
                    </div>
                    <div className="card-title-block">
                      <div className="card-title">{post.title}</div>
                      <div className="author-area">
                        {post.author_image ? (
                          <img
                            src={post.author_image}
                            alt="author"
                            className="author-avatar"
                          />
                        ) : (
                          <div className="author-pic"></div>
                        )}
                        <div className="author-name">u/{post.author || 'Unknown User'}</div>
                      </div>
                    </div>
                  </div>

                  <div className="card-desc">
                    {post.description}
                  </div>

                  <div className="card-footer">
                    <div className={`badge pos-${idx + 1}`}>
                      {idx === 0 ? '1st' : idx === 1 ? '2nd' : idx === 2 ? '3rd' : `${idx + 1}th`} Position
                    </div>
                    <div className="metrics">
                      <span>Score {post.score}</span>
                      <span>Comments {post.comments}</span>
                    </div>
                  </div>
                </div>
              </a>
            )
          })}
        </div>
      </main>
    </div>
  )
}

export default App

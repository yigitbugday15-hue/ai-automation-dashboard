import React, { useState } from 'react'
import { MessageCircle, Zap, FileText, Users, BarChart3 } from 'lucide-react'

const Dashboard = () => {
  const [activeTab, setActiveTab] = useState('chatbot')

  const tabs = [
    { id: 'chatbot', label: 'AI Chatbot', icon: MessageCircle },
    { id: 'workflow', label: 'Workflow', icon: Zap },
    { id: 'pdf', label: 'PDF AI', icon: FileText },
    { id: 'leads', label: 'Lead Gen', icon: Users },
    { id: 'analytics', label: 'Analytics', icon: BarChart3 }
  ]

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex space-x-8">
            {tabs.map(tab => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 py-4 px-2 border-b-2 transition ${
                  activeTab === tab.id 
                    ? 'border-blue-500 text-blue-600' 
                    : 'border-transparent text-gray-600 hover:text-gray-900'
                }`}
              >
                <tab.icon size={20} />
                {tab.label}
              </button>
            ))}
          </div>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto py-6 px-4">
        {activeTab === 'chatbot' && <ChatbotPanel />}
        {activeTab === 'workflow' && <WorkflowPanel />}
        {activeTab === 'pdf' && <PDFPanel />}
        {activeTab === 'leads' && <LeadPanel />}
        {activeTab === 'analytics' && <AnalyticsPanel />}
      </main>
    </div>
  )
}

const ChatbotPanel = () => (
  <div className="space-y-4">
    <h2 className="text-2xl font-bold">AI Chatbot</h2>
    <div className="bg-white p-6 rounded-lg shadow">
      <p>WhatsApp, Web, Instagram entegrasyonu</p>
      {/* Chat widget will go here */}
    </div>
  </div>
)

const WorkflowPanel = () => (
  <div className="space-y-4">
    <h2 className="text-2xl font-bold">Workflow Automation</h2>
    <div className="bg-white p-6 rounded-lg shadow">
      <p>Gmail → AI Summary → Notion → Slack</p>
    </div>
  </div>
)

const PDFPanel = () => (
  <div className="space-y-4">
    <h2 className="text-2xl font-bold">PDF Intelligence</h2>
    <div className="bg-white p-6 rounded-lg shadow">
      <input type="file" accept=".pdf" className="border p-2" />
    </div>
  </div>
)

const LeadPanel = () => (
  <div className="space-y-4">
    <h2 className="text-2xl font-bold">Lead Generation</h2>
    <div className="bg-white p-6 rounded-lg shadow">
      <p>Şirket scrape, email bulma, kişiselleştirilmiş outreach</p>
    </div>
  </div>
)

const AnalyticsPanel = () => (
  <div className="space-y-4">
    <h2 className="text-2xl font-bold">Analytics</h2>
    <div className="bg-white p-6 rounded-lg shadow">
      <p>İşlem takibi ve metrikler</p>
    </div>
  </div>
)

export default Dashboard